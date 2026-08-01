"""
Time-Lock Router
=================
API endpoints for transaction time-lock management.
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
from time_lock import get_timelock_manager, TimeLockResult

logger = logging.getLogger("rage.routers.timelock")

router = APIRouter(prefix="/timelock", tags=["Time-Lock"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class CreateLockRequest(BaseModel):
    transaction_id: str
    risk_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    reason: str
    verification_type: str = "OTP"  # OTP, PIN

class CreateLockResponse(BaseModel):
    lock_id: str
    transaction_id: str
    lock_until: str
    verification_type: str
    reason: str
    otp_code: Optional[str] = None  # Only returned for OTP type
    message: str

class VerifyLockRequest(BaseModel):
    lock_id: str
    verification_code: str

class VerifyLockResponse(BaseModel):
    success: bool
    is_released: bool
    is_blocked: bool
    message: str

class LockStatus(BaseModel):
    lock_id: str
    transaction_id: str
    lock_until: str
    minutes_remaining: float
    verification_type: str
    reason: str
    is_verified: bool
    is_released: bool
    is_blocked: bool


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/create", response_model=CreateLockResponse)
def create_time_lock(
    request: CreateLockRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Create a time-lock on a risky transaction.
    
    The transaction will be held for 3-10 minutes depending on risk level.
    User must verify with OTP/PIN to release or transaction will be blocked.
    """
    manager = get_timelock_manager()
    
    if request.risk_level not in ['LOW', 'MEDIUM', 'HIGH']:
        raise HTTPException(status_code=400, detail="Invalid risk level")
    
    result, otp_code = manager.create_lock(
        transaction_id=request.transaction_id,
        risk_level=request.risk_level,
        reason=request.reason,
        verification_type=request.verification_type
    )
    
    # Store in database - skip if transaction doesn't exist (FK constraint)
    try:
        # Check if transaction exists first
        tx_exists = db.query(models.Transaction).filter(
            models.Transaction.id == request.transaction_id
        ).first()
        
        if tx_exists:
            db_lock = models.TimeLock(
                transaction_id=request.transaction_id,
                lock_until=result.lock_until,
                lock_duration_minutes=manager.LOCK_DURATIONS.get(request.risk_level, 5),
                verification_type=request.verification_type,
                reason=request.reason
            )
            db.add(db_lock)
            db.commit()
    except Exception as db_err:
        logger.warning(f"Could not persist timelock: {db_err}")
        db.rollback()
    
    return CreateLockResponse(
        lock_id=result.lock_id,
        transaction_id=result.transaction_id,
        lock_until=result.lock_until.isoformat(),
        verification_type=result.verification_type,
        reason=result.reason,
        otp_code=otp_code,  # In production, send via SMS, not API response
        message=f"Transaction locked for {manager.LOCK_DURATIONS.get(request.risk_level, 5)} minutes. Verify to release."
    )


@router.post("/verify", response_model=VerifyLockResponse)
def verify_time_lock(
    request: VerifyLockRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Verify a time-lock to release the transaction.
    
    Provide the OTP/PIN to release. 3 failed attempts = blocked.
    """
    manager = get_timelock_manager()
    
    success, message = manager.verify_lock(
        lock_id=request.lock_id,
        verification_code=request.verification_code
    )
    
    lock = manager.get_lock(request.lock_id)
    
    return VerifyLockResponse(
        success=success,
        is_released=lock.is_released if lock else False,
        is_blocked=lock.is_blocked if lock else False,
        message=message
    )


@router.post("/block/{lock_id}")
def block_transaction(
    lock_id: str,
    reason: str = "User requested block",
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Manually block a locked transaction"""
    manager = get_timelock_manager()
    
    success = manager.block_lock(lock_id, reason)
    if not success:
        raise HTTPException(status_code=404, detail="Lock not found")
    
    return {"success": True, "message": "Transaction blocked", "lock_id": lock_id}


@router.get("/status/{lock_id}", response_model=LockStatus)
def get_lock_status(
    lock_id: str,
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get status of a time-lock"""
    manager = get_timelock_manager()
    
    lock = manager.get_lock(lock_id)
    if not lock:
        raise HTTPException(status_code=404, detail="Lock not found")
    
    lock_dict = lock.to_dict()
    return LockStatus(
        lock_id=lock.lock_id,
        transaction_id=lock.transaction_id,
        lock_until=lock.lock_until.isoformat(),
        minutes_remaining=lock_dict['minutes_remaining'],
        verification_type=lock.verification_type,
        reason=lock.reason,
        is_verified=lock.is_verified,
        is_released=lock.is_released,
        is_blocked=lock.is_blocked
    )


@router.get("/pending", response_model=List[LockStatus])
def get_pending_locks(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get all pending time-locks for the current user"""
    manager = get_timelock_manager()
    
    # Clean up expired locks first
    manager.cleanup_expired()
    
    pending = manager.get_pending_locks()
    
    result = []
    for lock in pending:
        lock_dict = lock.to_dict()
        result.append(LockStatus(
            lock_id=lock.lock_id,
            transaction_id=lock.transaction_id,
            lock_until=lock.lock_until.isoformat(),
            minutes_remaining=lock_dict['minutes_remaining'],
            verification_type=lock.verification_type,
            reason=lock.reason,
            is_verified=lock.is_verified,
            is_released=lock.is_released,
            is_blocked=lock.is_blocked
        ))
    
    return result
