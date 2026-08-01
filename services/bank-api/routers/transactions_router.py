from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from slowapi import Limiter
from slowapi.util import get_remote_address
import models, schemas, auth, database
import uuid
import logging
from datetime import datetime

# Import fraud detection modules
from ai.fraud_scorer import FraudScorer
from ai.feedback_trainer import get_feedback_trainer
from spend_control import get_spend_manager
from time_lock import get_timelock_manager
from shadow_layer import get_shadow_manager

logger = logging.getLogger("rage")
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Singleton fraud scorer
_fraud_scorer = None
def get_fraud_scorer():
    global _fraud_scorer
    if _fraud_scorer is None:
        _fraud_scorer = FraudScorer()
    return _fraud_scorer
    return _fraud_scorer


def _get_user_history(user: models.User, db: Session) -> dict:
    """Fetch user's historical stats for fraud scoring context."""
    from sqlalchemy import func
    
    # 1. Transaction Stats
    if not user.wallet:
        return {}
        
    stats = db.query(
        func.avg(models.Transaction.amount).label('avg'),
        func.max(models.Transaction.amount).label('max')
    ).filter(
        models.Transaction.sender_wallet_id == user.wallet.id
    ).first()
    
    avg_amt = float(stats.avg or 500.0)
    max_amt = float(stats.max or 5000.0)
    
    # 2. Known Recipients
    # Get distinct receivers from past successful transactions
    subquery = db.query(models.Transaction.receiver_wallet_id).filter(
        models.Transaction.sender_wallet_id == user.wallet.id
    ).distinct()
    
    wallets = db.query(models.Wallet).filter(models.Wallet.id.in_(subquery)).all()
    known_recipients = [w.upi_id for w in wallets if w.upi_id]
    
    # Add contacts
    contacts = [c.upi_id for c in user.contacts]
    known_recipients.extend(contacts)
    
    # 3. Known Devices
    known_devices = []
    if user.registered_devices:
        try:
             import json
             devices = user.registered_devices
             if isinstance(devices, str):
                 devices = json.loads(devices)
             if isinstance(devices, list):
                 known_devices = [d.get('device_id') for d in devices if isinstance(d, dict)]
        except Exception:
             pass # Ignore parsing errors
    if user.primary_device_id:
        known_devices.append(user.primary_device_id)

    return {
        'avg_transaction': avg_amt,
        'max_transaction': max_amt,
        'known_recipients': list(set(known_recipients)),
        'known_devices': list(set(known_devices)),
        'usual_locations': ['India'] 
    }


def _extract_ml_features(tx_data: dict, session_data: dict) -> dict:
    """Extract ML features from transaction and session data for feedback."""
    import numpy as np
    hour = datetime.now().hour
    
    return {
        'amount_log': float(np.log1p(tx_data.get('amount', 0))),
        'amount_ratio_avg': tx_data.get('amount', 0) / 500,  # Default avg
        'hour_sin': float(np.sin(2 * np.pi * hour / 24)),
        'hour_cos': float(np.cos(2 * np.pi * hour / 24)),
        'day_of_week': datetime.now().weekday(),
        'tx_last_hour': session_data.get('transactions_last_hour', 0),
        'tx_today': session_data.get('transactions_today', 1),
        'is_new_device': int(session_data.get('is_new_device', False)),
        'is_emulator': int(session_data.get('is_emulator', False)),
        'is_rooted': int(session_data.get('is_rooted', False)),
        'is_vpn': int(session_data.get('is_vpn', False)),
        'is_tor': int(session_data.get('is_tor', False)),
        'typing_speed': session_data.get('typing_speed', 1.0),
        'session_duration': session_data.get('session_duration_minutes', 5.0),
        'is_new_recipient': int(session_data.get('is_new_recipient', True))
    }


@router.post("/transfer", response_model=schemas.TransactionResponse)
@limiter.limit("10/minute")
def transfer_money(
    request: Request,
    transfer_req: schemas.TransactionCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Atomic P2P Money Transfer with Integrated Fraud Detection
    
    Flow:
    1. Check spend limits
    2. Score transaction for fraud
    3. If HIGH risk -> Block
    4. If MEDIUM risk -> Create but flag for time-lock
    5. If LOW risk -> Proceed normally
    6. Create shadow transaction for MITM protection
    7. Execute transfer
    8. Log everything
    """
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 1: SPEND LIMIT CHECK
    # ═══════════════════════════════════════════════════════════════════════════════
    spend_manager = get_spend_manager()
    
    # Get or create spend limit for user
    spend_limit = db.query(models.SpendLimit).filter(
        models.SpendLimit.user_id == current_user.id
    ).first()
    
    if not spend_limit:
        spend_limit = models.SpendLimit(user_id=current_user.id)
        db.add(spend_limit)
        db.commit()
        db.refresh(spend_limit)
    
    # Check if within daily limit
    remaining = spend_limit.current_limit - spend_limit.spent_today
    if transfer_req.amount > remaining:
        logger.warning(f"🚫 BLOCKED: Spend limit exceeded for {current_user.email}")
        raise HTTPException(
            status_code=400, 
            detail=f"Daily spend limit exceeded. Remaining: ₹{remaining:.2f}"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 2: FRAUD SCORING
    # ═══════════════════════════════════════════════════════════════════════════════
    scorer = get_fraud_scorer()
    
    # Prepare transaction data for scoring
    tx_data = {
        'reference_id': str(uuid.uuid4()),
        'amount': transfer_req.amount,
        'receiver_upi_id': transfer_req.receiver_upi_id,
        'note': transfer_req.note,
        'timestamp': datetime.utcnow().isoformat()
    }
    
    # Extract session data from request
    session_data = {
        'ip_address': request.client.host if request.client else None,
        'user_agent': request.headers.get('user-agent', ''),
    }
    
    # Score the transaction
    user_history = _get_user_history(current_user, db)
    fraud_result = scorer.score_transaction(tx_data, session_data, user_history=user_history)
    
    logger.info(f"🤖 Fraud Score: {fraud_result.total_score:.1f} ({fraud_result.category}) for {current_user.email}")
    
    # Log fraud score to database
    try:
        fraud_log = models.FraudScoreLog(
            transaction_id=None,  # Will update after transaction created
            total_score=fraud_result.total_score,
            category=fraud_result.category,
            factors=[f.__dict__ for f in fraud_result.factors],
            recommendation=fraud_result.recommendation,
            should_block=fraud_result.should_block,
            should_timelock=fraud_result.should_timelock
        )
        db.add(fraud_log)
        db.commit()
    except Exception as e:
        logger.warning(f"Could not log fraud score: {e}")
        db.rollback()
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 3: BLOCK HIGH-RISK TRANSACTIONS
    # ═══════════════════════════════════════════════════════════════════════════════
    if fraud_result.should_block:
        logger.error(f"🚨 BLOCKED: High-risk transaction for {current_user.email}")
        
        # Adjust spend limit due to suspicious activity
        spend_limit.risk_multiplier = 0.2
        spend_limit.current_limit = spend_limit.base_limit * 0.2
        spend_limit.last_adjustment_reason = f"Blocked transaction: {fraud_result.recommendation}"
        db.commit()
        
        raise HTTPException(
            status_code=403,
            detail={
                "blocked": True,
                "fraud_score": fraud_result.total_score,
                "category": fraud_result.category,
                "reason": fraud_result.recommendation,
                "high_risk_factors": [
                    {"name": f.name, "reason": f.reason, "severity": f.severity}
                    for f in fraud_result.factors if f.severity in ['HIGH', 'CRITICAL']
                ]
            }
        )
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 4: GET WALLETS
    # ═══════════════════════════════════════════════════════════════════════════════
    sender_wallet = current_user.wallet
    if sender_wallet.balance < transfer_req.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    
    receiver_wallet = db.query(models.Wallet).filter(
        models.Wallet.upi_id == transfer_req.receiver_upi_id
    ).first()
    
    if not receiver_wallet:
        raise HTTPException(status_code=404, detail="Receiver UPI ID not found")
    
    if sender_wallet.id == receiver_wallet.id:
        raise HTTPException(status_code=400, detail="Cannot send money to yourself")
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 5: CREATE SHADOW TRANSACTION (MITM Protection)
    # ═══════════════════════════════════════════════════════════════════════════════
    shadow_manager = get_shadow_manager()
    shadow_payload = shadow_manager.create_shadow(
        user_id=current_user.id,
        intended_recipient=transfer_req.receiver_upi_id,
        amount=transfer_req.amount
    )
    
    # Store shadow in database
    try:
        shadow_record = models.ShadowTransaction(
            shadow_tx_id=shadow_payload["shadow_id"],
            user_id=current_user.id,
            amount=transfer_req.amount,
            receiver_upi=transfer_req.receiver_upi_id
        )
        db.add(shadow_record)
        db.commit()
    except Exception as e:
        logger.warning(f"Could not log shadow transaction: {e}")
        db.rollback()
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # STEP 6: EXECUTE TRANSFER
    # ═══════════════════════════════════════════════════════════════════════════════
    try:
        sender_wallet.balance -= transfer_req.amount
        receiver_wallet.balance += transfer_req.amount
        
        # Update spent today
        spend_limit.spent_today += transfer_req.amount
        
        # Determine status based on fraud score
        tx_status = models.TransactionStatus.COMPLETED
        if fraud_result.should_timelock:
            tx_status = models.TransactionStatus.TIMELOCKED
        
        transaction = models.Transaction(
            sender_wallet_id=sender_wallet.id,
            receiver_wallet_id=receiver_wallet.id,
            amount=transfer_req.amount,
            status=tx_status,
            reference_id=tx_data['reference_id'],
            note=transfer_req.note
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 7: CREATE TIME-LOCK IF NEEDED
        # ═══════════════════════════════════════════════════════════════════════════════
        timelock_info = None
        if fraud_result.should_timelock:
            timelock_manager = get_timelock_manager()
            lock_result, otp_code = timelock_manager.create_lock(
                transaction_id=transaction.id,
                risk_level=fraud_result.category,
                reason=fraud_result.recommendation,
                verification_type="OTP"
            )
            
            # Store time-lock in database
            try:
                db_lock = models.TimeLock(
                    transaction_id=transaction.id,
                    lock_until=lock_result.lock_until,
                    lock_duration_minutes=5,
                    verification_type="OTP",
                    reason=fraud_result.recommendation
                )
                db.add(db_lock)
                db.commit()
            except Exception as e:
                logger.warning(f"Could not persist timelock: {e}")
                db.rollback()
            
            timelock_info = {
                "lock_id": lock_result.lock_id,
                "lock_until": lock_result.lock_until.isoformat(),
                "otp_code": otp_code,  # In production, send via SMS
                "message": "Transaction requires verification. OTP sent to your phone."
            }
            logger.warning(f"🔒 TIME-LOCKED: {transaction.reference_id} for {current_user.email}")
        
        logger.info(f"✅ Transfer: {transaction.reference_id} | ₹{transfer_req.amount} | {sender_wallet.upi_id} → {receiver_wallet.upi_id} | Score: {fraud_result.total_score:.1f}")
        
        return {
            "id": transaction.id,
            "reference_id": transaction.reference_id,
            "amount": transaction.amount,
            "status": transaction.status,
            "timestamp": transaction.timestamp.isoformat(),
            "sender_upi": sender_wallet.upi_id,
            "receiver_upi": receiver_wallet.upi_id,
            "note": transaction.note,
            "fraud_score": fraud_result.total_score,
            "fraud_category": fraud_result.category,
            "shadow_id": shadow_payload["shadow_id"],
            "timelock": timelock_info
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Transfer failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Transaction failed")

@router.get("/history", response_model=List[schemas.TransactionWithDetails])
def get_transaction_history(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get transaction history for the current user"""
    wallet_id = current_user.wallet.id
    
    transactions = db.query(models.Transaction).filter(
        (models.Transaction.sender_wallet_id == wallet_id) | 
        (models.Transaction.receiver_wallet_id == wallet_id)
    ).order_by(models.Transaction.timestamp.desc()).limit(50).all()
    
    # Enrich with UPI IDs
    result = []
    for tx in transactions:
        tx_dict = {
            "id": tx.id,
            "sender_wallet_id": tx.sender_wallet_id,
            "receiver_wallet_id": tx.receiver_wallet_id,
            "amount": tx.amount,
            "status": tx.status,
            "timestamp": tx.timestamp,
            "reference_id": tx.reference_id,
            "note": tx.note,
            "sender_upi": tx.sender.upi_id if tx.sender else None,
            "receiver_upi": tx.receiver.upi_id if tx.receiver else None
        }
        result.append(tx_dict)
    
    return result

# ═══════════════════════════════════════════════════════════════════════════════
# PHANTOM TRANSACTION ENDPOINTS (MITM Detection)
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/phantom/create", response_model=schemas.PhantomResponse)
def create_phantom(
    phantom_req: schemas.PhantomCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Create a phantom transaction for MITM detection.
    Call this BEFORE the actual transfer.
    """
    import phantom_detector
    
    phantom_payload = phantom_detector.create_phantom_payload(
        sender_id=current_user.id,
        intended_recipient_upi=phantom_req.intended_recipient_upi,
        real_amount=phantom_req.intended_amount
    )
    
    return schemas.PhantomResponse(
        phantom_id=phantom_payload["phantom_id"],
        message="Phantom created. Send this through your transfer channel for verification."
    )


import phantom_detector

@router.post("/protected-transfer", response_model=schemas.ProtectedTransferResponse)
@router.post("/phantom/verify", response_model=schemas.ProtectedTransferResponse)
def verify_phantom_and_transfer(
    request: Request,
    transfer_req: schemas.ProtectedTransferRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Verify phantom integrity and execute protected transfer with FULL fraud detection.
    """
    try:
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 1: VERIFY PHANTOM INTEGRITY (MITM Detection)
        # ═══════════════════════════════════════════════════════════════════════════════
        result = phantom_detector.verify_phantom(
            phantom_id=transfer_req.phantom_id,
            received_recipient=transfer_req.receiver_upi_id
        )
        
        if not result.is_safe:
            # 🚨 MITM DETECTED - Block the transfer!
            logger.error(f"🚨 BLOCKED TRANSFER: MITM detected for user {current_user.email}")
            logger.error(f"   Intended: {result.expected_recipient} → Received: {transfer_req.receiver_upi_id}")
            
            return schemas.ProtectedTransferResponse(
                success=False,
                transaction=None,
                mitm_detected=True,
                attacker_upi=result.attacker_upi,
                message=f"🚨 FRAUD DETECTED! Your transfer was intercepted. Attacker tried to redirect funds to: {result.attacker_upi}"
            )
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 2: SPEND LIMIT CHECK
        # ═══════════════════════════════════════════════════════════════════════════════
        spend_limit = db.query(models.SpendLimit).filter(
            models.SpendLimit.user_id == current_user.id
        ).first()
        
        if not spend_limit:
            spend_limit = models.SpendLimit(user_id=current_user.id)
            db.add(spend_limit)
            db.commit()
            db.refresh(spend_limit)
        
        remaining = spend_limit.current_limit - spend_limit.spent_today
        if transfer_req.amount > remaining:
            logger.warning(f"🚫 BLOCKED: Spend limit exceeded for {current_user.email}")
            raise HTTPException(
                status_code=400, 
                detail=f"Daily spend limit exceeded. Remaining: ₹{remaining:.2f}"
            )
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 3: FRAUD SCORING
        # ═══════════════════════════════════════════════════════════════════════════════
        logger.info(f"[TransactionFlow] 🕵️ Step 3: Initiating Fraud Scoring for ₹{transfer_req.amount} to {transfer_req.receiver_upi_id}")
        scorer = get_fraud_scorer()
        
        tx_data = {
            'reference_id': str(uuid.uuid4()),
            'amount': transfer_req.amount,
            'receiver_upi_id': transfer_req.receiver_upi_id,
            'note': transfer_req.note,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        session_data = {
            'ip_address': request.client.host if request.client else None,
            'user_agent': request.headers.get('user-agent', ''),
        }
        
        # Merge frontend session data (ML features) with backend data
        if transfer_req.session_data:
            session_data.update(transfer_req.session_data)
            logger.info(f"[TransactionFlow] 📥 Received Frontend Session Data: {len(transfer_req.session_data)} keys")
        
        user_history = _get_user_history(current_user, db)
        fraud_result = scorer.score_transaction(tx_data, session_data, user_history=user_history)
        
        logger.info(f"[TransactionFlow] 🤖 Fraud Result: Score={fraud_result.total_score:.1f} | Category={fraud_result.category} | Action={'BLOCK' if fraud_result.should_block else 'APPROVE'}")
        
        # Log fraud score to database
        try:
            fraud_log = models.FraudScoreLog(
                transaction_id=None,
                total_score=fraud_result.total_score,
                category=fraud_result.category,
                factors=[f.__dict__ for f in fraud_result.factors],
                recommendation=fraud_result.recommendation,
                should_block=fraud_result.should_block,
                should_timelock=fraud_result.should_timelock
            )
            db.add(fraud_log)
            db.commit()
        except Exception as e:
            logger.warning(f"Could not log fraud score: {e}")
            db.rollback()
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 4: GET WALLETS (Needed for all paths)
        # ═══════════════════════════════════════════════════════════════════════════════
        sender_wallet = current_user.wallet
        if sender_wallet.balance < transfer_req.amount:
            raise HTTPException(status_code=400, detail="Insufficient funds")
        
        receiver_wallet = db.query(models.Wallet).filter(
            models.Wallet.upi_id == transfer_req.receiver_upi_id
        ).first()
        
        if not receiver_wallet:
            raise HTTPException(status_code=404, detail="Receiver UPI ID not found")
        
        if sender_wallet.id == receiver_wallet.id:
            raise HTTPException(status_code=400, detail="Cannot send money to yourself")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 5: LOG SHADOW TRANSACTION (Always happens)
        # ═══════════════════════════════════════════════════════════════════════════════
        shadow_manager = get_shadow_manager()
        shadow_payload = shadow_manager.create_shadow(
            user_id=current_user.id,
            intended_recipient=transfer_req.receiver_upi_id,
            amount=transfer_req.amount
        )
        
        try:
            shadow_record = models.ShadowTransaction(
                shadow_tx_id=shadow_payload["shadow_id"],
                user_id=current_user.id,
                amount=transfer_req.amount,
                receiver_upi=transfer_req.receiver_upi_id,
                session_fingerprint=session_data.get('device_fingerprint', None)
            )
            db.add(shadow_record)
            db.commit()
            logger.info(f"👻 Shadow logged: {shadow_payload['shadow_id']}")
        except Exception as e:
            logger.warning(f"Could not log shadow transaction: {e}")
            db.rollback()
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 6: HANDLE HIGH-RISK (BLOCKED) TRANSACTIONS
        # ═══════════════════════════════════════════════════════════════════════════════
        if fraud_result.should_block:
            logger.error(f"🚨 BLOCKED: High-risk transaction for {current_user.email}")
            
            # 6a: Create BLOCKED transaction record (no money moves)
            blocked_tx = models.Transaction(
                sender_wallet_id=sender_wallet.id,
                receiver_wallet_id=receiver_wallet.id,
                amount=transfer_req.amount,
                status=models.TransactionStatus.BLOCKED,
                reference_id=tx_data['reference_id'],
                note=f"[BLOCKED] {transfer_req.note or ''}"
            )
            db.add(blocked_tx)
            db.commit()
            db.refresh(blocked_tx)
            logger.info(f"📝 Blocked transaction logged: {blocked_tx.reference_id}")
            
            # 6b: Create TIME-LOCK for blocked transaction
            timelock_manager = get_timelock_manager()
            lock_result, otp_code = timelock_manager.create_lock(
                transaction_id=blocked_tx.id,
                risk_level=fraud_result.category,
                reason=fraud_result.recommendation,
                verification_type="BLOCKED"
            )
            
            try:
                db_lock = models.TimeLock(
                    transaction_id=blocked_tx.id,
                    lock_until=lock_result.lock_until,
                    lock_duration_minutes=60,  # 1 hour for blocked
                    verification_type="BLOCKED",
                    reason=fraud_result.recommendation,
                    is_blocked=True
                )
                db.add(db_lock)
                db.commit()
                logger.info(f"🔒 Time lock created for blocked tx: {blocked_tx.id}")
            except Exception as e:
                logger.warning(f"Could not persist timelock: {e}")
                db.rollback()
            
            # 6c: Reduce spend limit (punish high-risk behavior)
            spend_limit.risk_multiplier = max(0.1, spend_limit.risk_multiplier - 0.2)
            db.commit()
            logger.warning(f"📉 Reduced risk_multiplier to {spend_limit.risk_multiplier} for {current_user.email}")
            
            # 6d: Propagate fraud pattern to Synapse network
            try:
                from synapse_sync import get_synapse_manager
                synapse = get_synapse_manager()
                
                synapse.propagate_pattern(
                    pattern_type="suspicious_account",
                    pattern_data={
                        "upi_id": transfer_req.receiver_upi_id,
                        "reason": fraud_result.recommendation,
                        "score": fraud_result.total_score,
                        "source": "rage_fraud_scorer"
                    },
                    severity="HIGH"
                )
                logger.info(f"🌐 Synapse: Propagated suspicious account {transfer_req.receiver_upi_id}")
            except Exception as e:
                logger.warning(f"Failed to propagate pattern: {e}")
            
            # ═══════════════════════════════════════════════════════════════════════════════
            # FEEDBACK: Submit blocked transaction for ML learning (is_fraud=True)
            # ═══════════════════════════════════════════════════════════════════════════════
            try:
                feedback_trainer = get_feedback_trainer()
                feedback_trainer.submit_feedback(
                    transaction_id=tx_data['reference_id'],
                    features=_extract_ml_features(tx_data, session_data),
                    is_fraud=True,
                    fraud_type="high_risk_blocked",
                    metadata={"fraud_score": fraud_result.total_score, "category": fraud_result.category}
                )
            except Exception as e:
                logger.warning(f"Failed to submit feedback: {e}")
            
            # Return 403 with full details
            raise HTTPException(
                status_code=403,
                detail={
                    "blocked": True,
                    "transaction_id": blocked_tx.id,
                    "reference_id": blocked_tx.reference_id,
                    "fraud_analysis": {
                        "score": fraud_result.total_score,
                        "category": fraud_result.category,
                        "recommendation": fraud_result.recommendation,
                        "factors": [f.__dict__ for f in fraud_result.factors]
                    },
                    "message": f"🚨 Transaction BLOCKED! Fraud score: {fraud_result.total_score:.0f}/100. Reason: {fraud_result.recommendation}"
                }
            )
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 7: EXECUTE TRANSFER (Only for LOW/MEDIUM risk)
        # ═══════════════════════════════════════════════════════════════════════════════
        sender_wallet.balance -= transfer_req.amount
        receiver_wallet.balance += transfer_req.amount
        spend_limit.spent_today += transfer_req.amount
        
        tx_status = models.TransactionStatus.COMPLETED
        if fraud_result.should_timelock:
            tx_status = models.TransactionStatus.TIMELOCKED
        
        transaction = models.Transaction(
            sender_wallet_id=sender_wallet.id,
            receiver_wallet_id=receiver_wallet.id,
            amount=transfer_req.amount,
            status=tx_status,
            reference_id=tx_data['reference_id'],
            note=transfer_req.note
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # STEP 8: CREATE TIME-LOCK IF NEEDED (MEDIUM risk)
        # ═══════════════════════════════════════════════════════════════════════════════
        if fraud_result.should_timelock:
            timelock_manager = get_timelock_manager()
            lock_result, otp_code = timelock_manager.create_lock(
                transaction_id=transaction.id,
                risk_level=fraud_result.category,
                reason=fraud_result.recommendation,
                verification_type="OTP"
            )
            
            try:
                db_lock = models.TimeLock(
                    transaction_id=transaction.id,
                    lock_until=lock_result.lock_until,
                    lock_duration_minutes=5,
                    verification_type="OTP",
                    reason=fraud_result.recommendation
                )
                db.add(db_lock)
                db.commit()
            except Exception as e:
                logger.warning(f"Could not persist timelock: {e}")
                db.rollback()
            
            logger.warning(f"🔒 TIME-LOCKED: {transaction.reference_id} for {current_user.email}")
        
        logger.info(f"✅ Protected Transfer: {transaction.reference_id} | ₹{transfer_req.amount} | {sender_wallet.upi_id} → {receiver_wallet.upi_id} | Score: {fraud_result.total_score:.1f}")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # FEEDBACK: Submit successful transaction for ML learning (is_fraud=False)
        # ═══════════════════════════════════════════════════════════════════════════════
        try:
            feedback_trainer = get_feedback_trainer()
            feedback_trainer.submit_feedback(
                transaction_id=tx_data['reference_id'],
                features=_extract_ml_features(tx_data, session_data),
                is_fraud=False,
                fraud_type="approved",
                metadata={"fraud_score": fraud_result.total_score, "category": fraud_result.category}
            )
        except Exception as e:
            logger.warning(f"Failed to submit feedback: {e}")
        
        return schemas.ProtectedTransferResponse(
            success=True,
            transaction=transaction,
            mitm_detected=False,
            fraud_analysis={
                "score": fraud_result.total_score,
                "category": fraud_result.category,
                "recommendation": fraud_result.recommendation,
                "factors": [f.__dict__ for f in fraud_result.factors]
            },
            message=f"Transfer completed. Fraud score: {fraud_result.total_score:.1f} ({fraud_result.category})"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Transfer failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Transaction failed: {str(e)}")


@router.get("/mitm-alerts")
def get_mitm_alerts(
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get list of detected MITM attacks (admin/debug)"""
    import phantom_detector
    return {"alerts": phantom_detector.get_mitm_alerts()}
