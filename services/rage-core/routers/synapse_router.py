"""
SynapseSync Router
===================
API endpoints for federated fraud pattern sharing.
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
from synapse_sync import get_synapse_manager

logger = logging.getLogger("rage.routers.synapse")

router = APIRouter(prefix="/synapse", tags=["Federated Learning"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class PropagatePatternRequest(BaseModel):
    pattern_type: str  # phantom_trigger, ring_detected, synthetic_id, etc.
    pattern_data: dict
    severity: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL

class PatternResponse(BaseModel):
    pattern_id: str
    pattern_type: str
    pattern_hash: str
    institution_hash: str
    severity: str
    created_at: str

class NetworkStats(BaseModel):
    institution_id: str
    local_patterns: int
    received_patterns: int
    propagations: int
    connected_institutions: int
    network_status: str

class PropagationLogItem(BaseModel):
    pattern_id: str
    pattern_type: str
    severity: str
    propagated_at: str
    recipients: List[str]


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/propagate", response_model=PatternResponse)
def propagate_pattern(
    request: PropagatePatternRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Propagate a fraud pattern to the federated network.
    
    Other institutions will receive this pattern to update their models.
    """
    try:
        manager = get_synapse_manager()
        
        if request.severity not in ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']:
            raise HTTPException(status_code=400, detail="Invalid severity")
        
        pattern = manager.propagate_pattern(
            pattern_type=request.pattern_type,
            pattern_data=request.pattern_data,
            severity=request.severity
        )
        
        # Store in database - handle duplicates gracefully
        existing = db.query(models.FraudPattern).filter(
            models.FraudPattern.pattern_hash == pattern.pattern_hash
        ).first()
        
        if existing:
            # Update occurrence count
            existing.occurrence_count += 1
            existing.updated_at = datetime.utcnow()
            db.commit()
        else:
            db_pattern = models.FraudPattern(
                pattern_type=pattern.pattern_type,
                pattern_hash=pattern.pattern_hash,
                embedding=pattern.embedding,
                institution_hash=pattern.institution_hash,
                severity=pattern.severity
            )
            db.add(db_pattern)
            db.commit()
        
        return PatternResponse(
            pattern_id=pattern.pattern_id,
            pattern_type=pattern.pattern_type,
            pattern_hash=pattern.pattern_hash,
            institution_hash=pattern.institution_hash,
            severity=pattern.severity,
            created_at=pattern.created_at.isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Propagation failed: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Propagation failed: {str(e)}")


@router.get("/patterns", response_model=List[PatternResponse])
def get_patterns(
    pattern_type: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get patterns from the federated network"""
    manager = get_synapse_manager()
    
    patterns = manager.receive_patterns(pattern_type=pattern_type)
    
    return [
        PatternResponse(
            pattern_id=p.pattern_id,
            pattern_type=p.pattern_type,
            pattern_hash=p.pattern_hash,
            institution_hash=p.institution_hash,
            severity=p.severity,
            created_at=p.created_at.isoformat()
        )
        for p in patterns
    ]


@router.post("/sync")
def sync_patterns(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Sync with the federated network.
    
    Receives patterns from other institutions and updates local model.
    """
    manager = get_synapse_manager()
    
    # Receive patterns
    patterns = manager.receive_patterns()
    
    # Update local model
    update = manager.update_local_model(patterns)
    
    # Store new patterns in database
    for pattern in patterns:
        existing = db.query(models.FraudPattern).filter(
            models.FraudPattern.pattern_hash == pattern.pattern_hash
        ).first()
        
        if not existing:
            db_pattern = models.FraudPattern(
                pattern_type=pattern.pattern_type,
                pattern_hash=pattern.pattern_hash,
                embedding=pattern.embedding,
                institution_hash=pattern.institution_hash,
                severity=pattern.severity
            )
            db.add(db_pattern)
    
    db.commit()
    
    return {
        "success": True,
        "patterns_synced": len(patterns),
        "update_summary": update
    }


@router.get("/stats", response_model=NetworkStats)
def get_network_stats(
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get federated network statistics"""
    manager = get_synapse_manager()
    stats = manager.get_network_stats()
    
    return NetworkStats(**stats)


@router.get("/propagation-log", response_model=List[PropagationLogItem])
def get_propagation_log(
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get history of pattern propagations"""
    manager = get_synapse_manager()
    
    return [
        PropagationLogItem(**item)
        for item in manager.get_propagation_log()
    ]


@router.post("/inject")
def inject_pattern(
    pattern_data: dict,
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Inject a pattern from an external source (Real Peer).
    
    This replaces the simulated generator, allowing real multi-node federation.
    """
    manager = get_synapse_manager()
    success = manager.inject_external_pattern(pattern_data)
    
    if not success:
        raise HTTPException(status_code=400, detail="Invalid pattern data")
    
    return {"status": "injected", "pattern_id": pattern_data.get("pattern_id")}
