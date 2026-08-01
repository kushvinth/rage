"""
Spend Control Router
=====================
API endpoints for dynamic spending limit management.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
import logging

import database
import models
import auth
from spend_control import get_spend_manager, SpendLimitStatus

logger = logging.getLogger("rage.routers.spend")

router = APIRouter(prefix="/spend", tags=["Spend Control"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class SpendStatusResponse(BaseModel):
    user_id: str
    base_limit: float
    current_limit: float
    risk_multiplier: float
    spent_today: float
    remaining: float
    adjustment_reason: Optional[str]

class CanSpendRequest(BaseModel):
    amount: float

class CanSpendResponse(BaseModel):
    allowed: bool
    amount: float
    remaining_after: Optional[float]
    reason: str

class AdjustLimitRequest(BaseModel):
    risk_level: str  # SAFE, LOW, MEDIUM, HIGH, CRITICAL
    reason: str

class TemporaryIncreaseRequest(BaseModel):
    new_limit: float
    reason: str


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/limit", response_model=SpendStatusResponse)
def get_spend_limit(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get current spending limit and usage"""
    manager = get_spend_manager()
    status = manager.get_status(current_user.id)
    
    return SpendStatusResponse(
        user_id=status.user_id,
        base_limit=status.base_limit,
        current_limit=status.current_limit,
        risk_multiplier=status.risk_multiplier,
        spent_today=status.spent_today,
        remaining=status.remaining,
        adjustment_reason=status.adjustment_reason
    )


@router.post("/check", response_model=CanSpendResponse)
def check_can_spend(
    request: CanSpendRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Check if a spend amount is allowed"""
    manager = get_spend_manager()
    
    allowed, reason = manager.can_spend(current_user.id, request.amount)
    status = manager.get_status(current_user.id)
    
    return CanSpendResponse(
        allowed=allowed,
        amount=request.amount,
        remaining_after=status.remaining - request.amount if allowed else None,
        reason=reason
    )


@router.post("/record")
def record_spend(
    amount: float,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Record a successful spend (called after transaction completes)"""
    manager = get_spend_manager()
    
    status = manager.record_spend(current_user.id, amount)
    
    # Update database
    db_limit = db.query(models.SpendLimit).filter(
        models.SpendLimit.user_id == current_user.id
    ).first()
    
    if db_limit:
        db_limit.spent_today = status.spent_today
        db_limit.updated_at = database.datetime.utcnow()
        db.commit()
    
    return {
        "success": True,
        "amount_recorded": amount,
        "remaining": status.remaining
    }


@router.post("/adjust", response_model=SpendStatusResponse)
def adjust_for_risk(
    request: AdjustLimitRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Adjust spending limit based on risk level.
    
    This is typically called automatically by the fraud detection system.
    """
    manager = get_spend_manager()
    
    if request.risk_level not in ['SAFE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']:
        raise HTTPException(status_code=400, detail="Invalid risk level")
    
    status = manager.adjust_for_risk(
        user_id=current_user.id,
        risk_level=request.risk_level,
        reason=request.reason
    )
    
    # Update database
    db_limit = db.query(models.SpendLimit).filter(
        models.SpendLimit.user_id == current_user.id
    ).first()
    
    if db_limit:
        db_limit.current_limit = status.current_limit
        db_limit.risk_multiplier = status.risk_multiplier
        db_limit.last_adjustment_reason = request.reason
        db_limit.updated_at = database.datetime.utcnow()
        db.commit()
    
    return SpendStatusResponse(
        user_id=status.user_id,
        base_limit=status.base_limit,
        current_limit=status.current_limit,
        risk_multiplier=status.risk_multiplier,
        spent_today=status.spent_today,
        remaining=status.remaining,
        adjustment_reason=status.adjustment_reason
    )


@router.post("/reset", response_model=SpendStatusResponse)
def reset_limit(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Reset spending limit to default (remove risk adjustments)"""
    manager = get_spend_manager()
    status = manager.reset_to_default(current_user.id)
    
    return SpendStatusResponse(
        user_id=status.user_id,
        base_limit=status.base_limit,
        current_limit=status.current_limit,
        risk_multiplier=status.risk_multiplier,
        spent_today=status.spent_today,
        remaining=status.remaining,
        adjustment_reason=status.adjustment_reason
    )


@router.post("/temporary-increase", response_model=SpendStatusResponse)
def temporary_increase(
    request: TemporaryIncreaseRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Temporarily increase limit for verified legitimate needs.
    
    Requires additional verification in production.
    """
    manager = get_spend_manager()
    
    if request.new_limit > 500000:  # ₹5 lakh max
        raise HTTPException(status_code=400, detail="Maximum temporary limit is ₹500,000")
    
    status = manager.temporary_increase(
        user_id=current_user.id,
        new_limit=request.new_limit,
        reason=request.reason
    )
    
    return SpendStatusResponse(
        user_id=status.user_id,
        base_limit=status.base_limit,
        current_limit=status.current_limit,
        risk_multiplier=status.risk_multiplier,
        spent_today=status.spent_today,
        remaining=status.remaining,
        adjustment_reason=status.adjustment_reason
    )
