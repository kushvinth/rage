"""
Fraud Scoring Router
======================
API endpoints for fraud scoring and risk analysis.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import logging

import database
import models
import auth
from ai.fraud_scorer import FraudScorer, FraudScore

logger = logging.getLogger("rage.routers.scoring")

router = APIRouter(prefix="/scoring", tags=["Fraud Scoring"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class TransactionToScore(BaseModel):
    amount: float
    receiver_upi_id: str
    note: Optional[str] = None
    timestamp: Optional[str] = None

class SessionData(BaseModel):
    device_fingerprint: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    is_vpn: Optional[bool] = False
    is_emulator: Optional[bool] = False
    transactions_last_hour: Optional[int] = 0
    typing_speed: Optional[float] = 1.0

class RiskFactor(BaseModel):
    name: str
    score: float
    weight: float
    reason: str
    severity: str

class ScoreResponse(BaseModel):
    transaction_id: str
    total_score: float
    category: str
    factors: List[RiskFactor]
    recommendation: str
    should_block: bool
    should_timelock: bool
    timestamp: str

class ScoreHistoryItem(BaseModel):
    transaction_id: str
    total_score: float
    category: str
    recommendation: str
    should_block: bool
    created_at: str


# Cache for scorer per user
_user_scorers = {}


def get_user_scorer(user_id: str, db: Session) -> FraudScorer:
    """Get or create a fraud scorer with user history"""
    if user_id not in _user_scorers:
        # Build user history from database
        user_wallet = db.query(models.Wallet).filter(
            models.Wallet.user_id == user_id
        ).first()
        
        history = {
            'avg_transaction': 500,  # Default
            'max_transaction': 5000,  # Default
            'known_recipients': [],
            'known_devices': [],
            'usual_locations': ['India'],
            'flagged_recipients': []
        }
        
        if user_wallet:
            # Get transaction stats
            sent_txs = db.query(models.Transaction).filter(
                models.Transaction.sender_wallet_id == user_wallet.id
            ).all()
            
            if sent_txs:
                amounts = [tx.amount for tx in sent_txs]
                history['avg_transaction'] = sum(amounts) / len(amounts)
                history['max_transaction'] = max(amounts)
                
                # Get known recipients
                history['known_recipients'] = [
                    tx.receiver.upi_id for tx in sent_txs 
                    if tx.receiver and hasattr(tx.receiver, 'upi_id')
                ]
        
        _user_scorers[user_id] = FraudScorer(user_history=history)
    
    return _user_scorers[user_id]


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/score", response_model=ScoreResponse)
def score_transaction(
    transaction: TransactionToScore,
    session: Optional[SessionData] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Score a transaction for fraud risk.
    
    Returns detailed breakdown of risk factors and recommendation.
    """
    try:
        scorer = get_user_scorer(current_user.id, db)
        
        # Prepare transaction data
        tx_data = {
            'reference_id': f"SCORE-{datetime.utcnow().timestamp()}",
            'amount': transaction.amount,
            'receiver_upi_id': transaction.receiver_upi_id,
            'note': transaction.note,
            'timestamp': transaction.timestamp or datetime.utcnow().isoformat()
        }
        
        # Prepare session data
        session_data = {}
        if session:
            session_data = session.dict()
        
        # Score the transaction
        result = scorer.score_transaction(tx_data, session_data)
        
        # Log to database - use None for transaction_id since the actual 
        # transaction record doesn't exist yet during pre-scoring
        try:
            fraud_log = models.FraudScoreLog(
                transaction_id=None,  # Avoid FK constraint error
                total_score=result.total_score,
                category=result.category,
                factors=[f.__dict__ for f in result.factors],
                recommendation=result.recommendation,
                should_block=result.should_block,
                should_timelock=result.should_timelock
            )
            db.add(fraud_log)
            db.commit()
        except Exception as log_err:
            logger.warning(f"Could not log score to DB: {log_err}")
            db.rollback()
        
        return ScoreResponse(
            transaction_id=result.transaction_id,
            total_score=result.total_score,
            category=result.category,
            factors=[
                RiskFactor(
                    name=f.name,
                    score=f.score,
                    weight=f.weight,
                    reason=f.reason,
                    severity=f.severity
                )
                for f in result.factors
            ],
            recommendation=result.recommendation,
            should_block=result.should_block,
            should_timelock=result.should_timelock,
            timestamp=result.timestamp.isoformat()
        )
    except Exception as e:
        logger.error(f"Error scoring transaction: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Scoring failed: {str(e)}")


@router.get("/history", response_model=List[ScoreHistoryItem])
def get_score_history(
    limit: int = 50,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get fraud scoring history for the current user"""
    
    logs = db.query(models.FraudScoreLog).order_by(
        models.FraudScoreLog.created_at.desc()
    ).limit(limit).all()
    
    return [
        ScoreHistoryItem(
            transaction_id=log.transaction_id,
            total_score=log.total_score,
            category=log.category,
            recommendation=log.recommendation,
            should_block=log.should_block,
            created_at=log.created_at.isoformat()
        )
        for log in logs
    ]


@router.get("/thresholds")
def get_thresholds(
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get current fraud scoring thresholds"""
    return {
        "categories": {
            "LOW": {"min": 0, "max": 30, "action": "auto-approve"},
            "MEDIUM": {"min": 31, "max": 70, "action": "review"},
            "HIGH": {"min": 71, "max": 100, "action": "block/timelock"}
        },
        "timelock_threshold": 50,
        "block_threshold": 75,
        "feature_weights": FraudScorer.FEATURE_WEIGHTS
    }


@router.get("/explain/{transaction_id}")
def explain_score(
    transaction_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get detailed explanation for a scored transaction"""
    
    log = db.query(models.FraudScoreLog).filter(
        models.FraudScoreLog.transaction_id == transaction_id
    ).first()
    
    if not log:
        raise HTTPException(status_code=404, detail="Score log not found")
    
    # Generate human-readable explanation
    factors = log.factors or []
    high_risk_factors = [f for f in factors if f.get('severity') in ('HIGH', 'CRITICAL')]
    medium_risk_factors = [f for f in factors if f.get('severity') == 'MEDIUM']
    
    explanation = f"""
## Fraud Score Analysis

**Transaction ID:** {transaction_id}
**Total Score:** {log.total_score:.1f}/100
**Category:** {log.category}
**Recommendation:** {log.recommendation}

### Risk Factors Breakdown

"""
    
    if high_risk_factors:
        explanation += "#### High Risk Factors:\n"
        for f in high_risk_factors:
            explanation += f"- **{f['name'].upper()}** ({f['score']:.1f}): {f['reason']}\n"
    
    if medium_risk_factors:
        explanation += "\n#### Medium Risk Factors:\n"
        for f in medium_risk_factors:
            explanation += f"- **{f['name'].upper()}** ({f['score']:.1f}): {f['reason']}\n"
    
    return {
        "transaction_id": transaction_id,
        "total_score": log.total_score,
        "category": log.category,
        "explanation": explanation,
        "factors": log.factors,
        "should_block": log.should_block,
        "should_timelock": log.should_timelock
    }
