"""
Shadow Transaction Router
=========================
API endpoints for shadow transaction management.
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
from shadow_layer import get_shadow_manager, ShadowResult

logger = logging.getLogger("rage.routers.shadow")

router = APIRouter(prefix="/shadow", tags=["Shadow Transactions"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class ShadowCreateRequest(BaseModel):
    intended_recipient_upi: str
    intended_amount: float
    
class ShadowCreateResponse(BaseModel):
    shadow_id: str
    amount: float
    receiver_upi: str
    message: str

class ShadowVerifyRequest(BaseModel):
    shadow_id: str
    receiver_upi_id: str
    amount: float
    note: Optional[str] = None

class ShadowVerifyResponse(BaseModel):
    success: bool
    is_clean: bool
    shadow_id: str
    attacker_upi: Optional[str] = None
    message: str
    transaction: Optional[dict] = None

class TriggeredShadow(BaseModel):
    shadow_id: str
    user_id: str
    original_recipient: str
    attacker_upi: str
    protected_amount: float
    detected_at: str


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/create", response_model=ShadowCreateResponse)
def create_shadow(
    request: ShadowCreateRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Create a shadow transaction for a high-risk transfer.
    
    Call this BEFORE the actual transfer to set up the shadow decoy.
    The shadow will be verified when the transfer is attempted.
    """
    manager = get_shadow_manager()
    
    shadow_payload = manager.create_shadow(
        user_id=current_user.id,
        intended_recipient=request.intended_recipient_upi,
        amount=request.intended_amount
    )
    
    # Store in database
    shadow_record = models.ShadowTransaction(
        shadow_tx_id=shadow_payload["shadow_id"],
        user_id=current_user.id,
        amount=shadow_payload["amount"],
        receiver_upi=request.intended_recipient_upi
    )
    db.add(shadow_record)
    db.commit()
    
    return ShadowCreateResponse(
        shadow_id=shadow_payload["shadow_id"],
        amount=shadow_payload["amount"],
        receiver_upi=request.intended_recipient_upi,
        message="Shadow created. Send this through your transfer channel for verification."
    )


@router.post("/verify", response_model=ShadowVerifyResponse)
def verify_shadow(
    request: ShadowVerifyRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Verify shadow integrity and detect interception.
    
    If shadow was tampered with, the real transfer will be blocked.
    Returns attack details if interception is detected.
    """
    manager = get_shadow_manager()
    
    result = manager.verify_shadow(
        shadow_id=request.shadow_id,
        received_recipient=request.receiver_upi_id
    )
    
    # Update database record
    shadow_record = db.query(models.ShadowTransaction).filter(
        models.ShadowTransaction.shadow_tx_id == request.shadow_id
    ).first()
    
    if shadow_record and not result.is_clean:
        shadow_record.is_triggered = True
        shadow_record.triggered_at = datetime.utcnow()
        shadow_record.attacker_data = result.attacker_data
        db.commit()
    
    if not result.is_clean:
        # Attack detected!
        logger.error(f"🚨 Shadow interception detected for user {current_user.email}")
        
        return ShadowVerifyResponse(
            success=False,
            is_clean=False,
            shadow_id=request.shadow_id,
            attacker_upi=result.attacker_data.get("attacker_upi") if result.attacker_data else None,
            message=f"🚨 ATTACK DETECTED! Shadow was intercepted. Attacker tried to redirect to: {result.received_recipient}. Real transfer blocked.",
            transaction=None
        )
    
    # Shadow is clean
    return ShadowVerifyResponse(
        success=True,
        is_clean=True,
        shadow_id=request.shadow_id,
        message="Shadow verified clean. Safe to proceed with real transfer."
    )


@router.get("/triggered", response_model=List[TriggeredShadow])
def get_triggered_shadows(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get list of triggered shadow transactions (attacks detected)"""
    
    shadows = db.query(models.ShadowTransaction).filter(
        models.ShadowTransaction.user_id == current_user.id,
        models.ShadowTransaction.is_triggered == True
    ).order_by(models.ShadowTransaction.triggered_at.desc()).limit(50).all()
    
    result = []
    for s in shadows:
        attacker_data = s.attacker_data or {}
        result.append(TriggeredShadow(
            shadow_id=s.shadow_tx_id,
            user_id=s.user_id,
            original_recipient=s.receiver_upi,
            attacker_upi=attacker_data.get("attacker_upi", "Unknown"),
            protected_amount=attacker_data.get("intercepted_amount", s.amount),
            detected_at=s.triggered_at.isoformat() if s.triggered_at else ""
        ))
    
    return result


@router.get("/stats")
def get_shadow_stats(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get shadow transaction statistics"""
    manager = get_shadow_manager()
    
    total_shadows = db.query(models.ShadowTransaction).filter(
        models.ShadowTransaction.user_id == current_user.id
    ).count()
    
    triggered_count = db.query(models.ShadowTransaction).filter(
        models.ShadowTransaction.user_id == current_user.id,
        models.ShadowTransaction.is_triggered == True
    ).count()
    
    return {
        "total_shadows_created": total_shadows,
        "attacks_detected": triggered_count,
        "pending_verifications": manager.get_pending_count(),
        "protection_rate": f"{100 - (triggered_count/max(total_shadows,1)*100):.1f}%"
    }
