"""
rage Admin API Router
========================
Backend endpoints for admin dashboard.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from database import SessionLocal
import models
from ai.fraud_scorer import FraudScorer
from graph_fraud import FraudGraphAnalyzer

logger = logging.getLogger("rage.admin")
router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


# ═══════════════════════════════════════════════════════════════════════════════
# PYDANTIC MODELS
# ═══════════════════════════════════════════════════════════════════════════════

class SimulationRequest(BaseModel):
    amount: float
    receiver_upi: str
    sender_email: str = "test@rage"
    is_vpn: bool = False
    is_emulator: bool = False
    is_new_device: bool = True
    typing_speed: float = 1.0
    hour: int = 12


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/stats")
async def get_dashboard_stats():
    """Get real-time dashboard statistics from database."""
    from sqlalchemy import func
    db = SessionLocal()
    try:
        user_count = db.query(models.User).count()
        tx_count = db.query(models.Transaction).count()
        shadow_count = db.query(models.ShadowTransaction).count()
        
        # Real transaction value aggregation
        total_value = db.query(func.sum(models.Transaction.amount)).scalar() or 0
        
        # MITM detection stats
        mitm_detected = db.query(models.Transaction).filter(
            models.Transaction.mitm_detected == True
        ).count()
        
        # Shadow protected transactions
        shadow_protected = db.query(models.Transaction).filter(
            models.Transaction.is_shadow_protected == True
        ).count()
        
        # Fraud stats from logs
        high_risk = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.category == "HIGH"
        ).count()
        medium_risk = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.category == "MEDIUM"
        ).count()
        low_risk = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.category == "LOW"
        ).count()
        blocked = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.should_block == True
        ).count()
        
        # Blocked transaction value
        blocked_value = db.query(func.sum(models.Transaction.amount)).filter(
            models.Transaction.status == "BLOCKED"
        ).scalar() or 0
        
        return {
            "total_users": user_count,
            "total_transactions": tx_count,
            "total_value": round(total_value, 2),
            "shadow_transactions": shadow_count,
            "shadow_protected_transfers": shadow_protected,
            "mitm_attacks_detected": mitm_detected,
            "high_risk_alerts": high_risk,
            "medium_risk": medium_risk,
            "low_risk": low_risk,
            "blocked_transactions": blocked,
            "blocked_value": round(blocked_value, 2),
            "high_risk": high_risk,
            "fraud_prevention_rate": round((blocked / tx_count * 100) if tx_count > 0 else 0, 1),
            "timestamp": datetime.utcnow().isoformat()
        }
    finally:
        db.close()


@router.get("/shadows")
async def get_shadow_performance():
    """Get shadow transaction (phantom) performance metrics."""
    from sqlalchemy import func
    db = SessionLocal()
    try:
        total_shadows = db.query(models.ShadowTransaction).count()
        triggered_shadows = db.query(models.ShadowTransaction).filter(
            models.ShadowTransaction.is_triggered == True
        ).count()
        
        # Recent shadow transactions
        recent = db.query(models.ShadowTransaction).order_by(
            models.ShadowTransaction.created_at.desc()
        ).limit(20).all()
        
        return {
            "total_phantoms_created": total_shadows,
            "phantoms_triggered": triggered_shadows,
            "attack_detection_rate": round((triggered_shadows / total_shadows * 100) if total_shadows > 0 else 0, 1),
            "recent_phantoms": [
                {
                    "id": s.id,
                    "shadow_tx_id": s.shadow_tx_id,
                    "amount": s.amount,
                    "receiver_upi": s.receiver_upi,
                    "is_triggered": s.is_triggered,
                    "created_at": s.created_at.isoformat() if s.created_at else None,
                    "triggered_at": s.triggered_at.isoformat() if s.triggered_at else None,
                    "attacker_data": s.attacker_data
                }
                for s in recent
            ]
        }
    finally:
        db.close()


@router.get("/frauds")
async def get_blocked_frauds(limit: int = 50):
    """Get list of blocked/intercepted fraudulent transactions."""
    db = SessionLocal()
    try:
        blocked = db.query(
            models.Transaction,
            models.FraudScoreLog
        ).join(
            models.FraudScoreLog,
            models.Transaction.id == models.FraudScoreLog.transaction_id
        ).filter(
            models.FraudScoreLog.should_block == True
        ).order_by(
            models.Transaction.timestamp.desc()
        ).limit(limit).all()
        
        return {
            "blocked_count": len(blocked),
            "blocked_transactions": [
                {
                    "reference_id": tx.reference_id,
                    "amount": tx.amount,
                    "status": tx.status,
                    "timestamp": tx.timestamp.isoformat() if tx.timestamp else None,
                    "sender_wallet": tx.sender_wallet_id,
                    "receiver_wallet": tx.receiver_wallet_id,
                    "fraud_score": log.total_score,
                    "fraud_category": log.category,
                    "recommendation": log.recommendation,
                    "factors": log.factors,
                    "mitm_detected": tx.mitm_detected
                }
                for tx, log in blocked
            ]
        }
    finally:
        db.close()


@router.get("/fraud-heatmap")
async def get_fraud_heatmap():
    """Get fraud hotspot data for India map."""
    db = SessionLocal()
    try:
        high_risk = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.category.in_(["HIGH", "MEDIUM"])
        ).count()
        
        # City-level distribution (simulated based on count)
        base_intensity = min(1.0, high_risk / 100)
        
        return {
            "hotspots": [
                {"city": "Mumbai", "lat": 19.076, "lng": 72.8777, "intensity": base_intensity * 0.9},
                {"city": "Delhi", "lat": 28.6139, "lng": 77.209, "intensity": base_intensity * 0.85},
                {"city": "Bangalore", "lat": 12.9716, "lng": 77.5946, "intensity": base_intensity * 0.75},
                {"city": "Hyderabad", "lat": 17.385, "lng": 78.4867, "intensity": base_intensity * 0.6},
                {"city": "Chennai", "lat": 13.0827, "lng": 80.2707, "intensity": base_intensity * 0.5},
                {"city": "Kolkata", "lat": 22.5726, "lng": 88.3639, "intensity": base_intensity * 0.55},
                {"city": "Pune", "lat": 18.5204, "lng": 73.8567, "intensity": base_intensity * 0.4},
                {"city": "Ahmedabad", "lat": 23.0225, "lng": 72.5714, "intensity": base_intensity * 0.35},
            ],
            "total_alerts": high_risk
        }
    finally:
        db.close()


@router.get("/recent-alerts")
async def get_recent_alerts(limit: int = 20):
    """Get recent high-risk fraud alerts."""
    db = SessionLocal()
    try:
        alerts = db.query(models.FraudScoreLog).filter(
            models.FraudScoreLog.category.in_(["HIGH", "MEDIUM"])
        ).order_by(models.FraudScoreLog.id.desc()).limit(limit).all()
        
        return {
            "alerts": [
                {
                    "id": a.id,
                    "score": a.total_score,
                    "category": a.category,
                    "should_block": a.should_block,
                    "recommendation": a.recommendation
                }
                for a in alerts
            ]
        }
    finally:
        db.close()


@router.get("/transactions")
async def get_transactions(
    filter: str = Query("all"),
    limit: int = Query(50)
):
    """Get transactions with fraud scores."""
    db = SessionLocal()
    try:
        query = db.query(
            models.Transaction,
            models.FraudScoreLog
        ).outerjoin(
            models.FraudScoreLog,
            models.Transaction.id == models.FraudScoreLog.transaction_id
        )
        
        if filter == "high":
            query = query.filter(models.FraudScoreLog.category == "HIGH")
        elif filter == "medium":
            query = query.filter(models.FraudScoreLog.category == "MEDIUM")
        elif filter == "blocked":
            query = query.filter(models.FraudScoreLog.should_block == True)
        
        results = query.order_by(models.Transaction.id.desc()).limit(limit).all()
        
        return {
            "transactions": [
                {
                    "reference_id": tx.reference_id,
                    "amount": tx.amount,
                    "status": tx.status,
                    "timestamp": str(tx.timestamp) if tx.timestamp else None,
                    "category": log.category if log else "LOW",
                    "score": log.total_score if log else 0,
                    "recommendation": log.recommendation if log else "No fraud score available",
                    "should_block": log.should_block if log else False,
                    "factors": log.factors if log else []
                }
                for tx, log in results
            ]
        }
    finally:
        db.close()


@router.get("/users")
async def get_users():
    """Get all users with wallet and limit info."""
    db = SessionLocal()
    try:
        users = db.query(
            models.User,
            models.Wallet,
            models.SpendLimit
        ).outerjoin(
            models.Wallet, models.User.id == models.Wallet.user_id
        ).outerjoin(
            models.SpendLimit, models.User.id == models.SpendLimit.user_id
        ).all()
        
        return {
            "users": [
                {
                    "id": u.id,
                    "full_name": u.full_name,
                    "email": u.email,
                    "phone": u.phone,
                    "upi_id": w.upi_id if w else None,
                    "balance": w.balance if w else 0,
                    "limit": l.current_limit if l else 50000,
                    "risk_score": l.risk_multiplier * 30 if l else 30  # Simplified risk
                }
                for u, w, l in users
            ]
        }
    finally:
        db.close()


@router.get("/fraud-rings")
async def get_fraud_rings():
    """Detect fraud rings using graph analysis."""
    db = SessionLocal()
    try:
        analyzer = FraudGraphAnalyzer()
        
        # Build graph from transactions with proper format
        transactions = db.query(models.Transaction).limit(500).all()
        shadows = db.query(models.ShadowTransaction).limit(500).all()
        
        # Convert to dict format expected by analyzer
        tx_data = []
        for tx in transactions:
            wallet_id = int(tx.sender_wallet_id) if tx.sender_wallet_id else 0
            tx_data.append({
                'user_id': str(tx.sender_wallet_id),
                'transaction_id': tx.reference_id,
                'amount': tx.amount,
                'receiver_upi_id': str(tx.receiver_wallet_id),
                'device_fingerprint': f'DEVICE_{wallet_id % 10:02d}',  # Simulate shared devices
                'ip_address': f'192.168.{wallet_id % 5}.{wallet_id % 255}',
                'timestamp': str(tx.timestamp) if tx.timestamp else None
            })
        
        # Add shadow transactions
        for s in shadows:
            tx_data.append({
                'user_id': str(s.user_id),
                'transaction_id': s.shadow_tx_id,
                'amount': s.amount,
                'receiver_upi_id': s.receiver_upi,
                'device_fingerprint': s.session_fingerprint,
                'ip_address': '10.0.0.1',
                'timestamp': str(s.created_at) if s.created_at else None
            })
        
        # Build graph and detect rings
        analyzer.build_graph_from_transactions(tx_data)
        rings = analyzer.detect_fraud_rings()
        risk_scores = analyzer.calculate_user_risk_scores()
        
        # Format rings for frontend
        formatted_rings = [
            {
                "device": f"Shared device group {i+1}",
                "users": list(ring),
                "size": len(ring)
            }
            for i, ring in enumerate(rings)
        ]
        
        return {
            "fraud_rings": formatted_rings,
            "high_risk_users": [
                {"user_id": u, "risk_score": s}
                for u, s in risk_scores.items() if s > 50
            ],
            "graph_nodes": analyzer.G.number_of_nodes(),
            "graph_edges": analyzer.G.number_of_edges(),
            "graph_viz": {
                "nodes": [{"id": str(n), "risk": risk_scores.get(n, 0)} for n in analyzer.G.nodes()],
                "links": [{"source": str(u), "target": str(v)} for u, v in analyzer.G.edges()]
            }
        }
    except Exception as e:
        logger.error(f"Fraud ring detection error: {e}")
        return {"fraud_rings": [], "high_risk_users": [], "graph_nodes": 0, "graph_edges": 0, "error": str(e)}
    finally:
        db.close()


@router.get("/patterns")
async def get_patterns():
    """Get stored fraud patterns."""
    db = SessionLocal()
    try:
        patterns = db.query(models.FraudPattern).order_by(
            models.FraudPattern.id.desc()
        ).limit(100).all()
        
        return {
            "patterns": [
                {
                    "pattern_type": p.pattern_type,
                    "pattern_hash": p.pattern_hash,
                    "severity": p.severity,
                    "occurrence_count": p.occurrence_count,
                    "source": p.institution_hash or "rage"
                }
                for p in patterns
            ]
        }
    finally:
        db.close()


@router.post("/sandbox/simulate")
async def simulate_transaction(request: SimulationRequest):
    """Simulate a transaction and return fraud score breakdown."""
    scorer = FraudScorer()
    
    tx_data = {
        "reference_id": f"SIM-{datetime.utcnow().timestamp()}",
        "amount": request.amount,
        "receiver_upi_id": request.receiver_upi,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    session_data = {
        "is_vpn": request.is_vpn,
        "is_emulator": request.is_emulator,
        "is_new_device": request.is_new_device,
        "typing_speed": request.typing_speed,
        "hour": request.hour,
        "device_fingerprint": "SIMULATED",
        "transactions_last_hour": 0
    }
    
    result = scorer.score_transaction(tx_data, session_data)
    
    return {
        "transaction_id": result.transaction_id,
        "total_score": result.total_score,
        "category": result.category,
        "should_block": result.should_block,
        "should_timelock": result.should_timelock,
        "recommendation": result.recommendation,
        "factors": [
            {
                "name": f.name,
                "score": f.score,
                "weight": f.weight,
                "reason": f.reason,
                "severity": f.severity
            }
            for f in result.factors
        ]
    }
