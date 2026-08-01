"""
Credential Poisoning Router - Phase 5 Enhanced
================================================
API endpoints for credential poisoning, phantom password management,
and IP blacklisting for fraud defense.
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
import logging

import database
import models
import auth
from credential_poisoning import get_poisoner
from phantom_passwords import get_phantom_manager

logger = logging.getLogger("rage.routers.poisoning")

router = APIRouter(prefix="/security", tags=["Security - Poisoning"])


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class GenerateCredentialRequest(BaseModel):
    credential_type: str  # upi, phone, email, bank_account, credit_card
    count: int = 1
    
class PoisonedCredentialResponse(BaseModel):
    poison_id: str
    credential_type: str
    credential_value: dict | str
    watermarks: List[str]
    created_at: str

class CredentialUsageAlert(BaseModel):
    poison_id: str
    credential_type: str
    usage_count: int
    source_ip: Optional[str]
    detected_at: str

class PhantomPasswordRequest(BaseModel):
    phantom_password: str
    
class PhantomPasswordResponse(BaseModel):
    phantom_id: str
    message: str

class PhantomCheckRequest(BaseModel):
    password: str
    
class PhantomCheckResponse(BaseModel):
    is_phantom: bool
    breach_detected: bool
    phantom_id: Optional[str] = None
    message: str

class PhantomTrigger(BaseModel):
    phantom_id: str
    source_ip: Optional[str]
    trigger_count: int
    triggered_at: str

class IPBlacklistRequest(BaseModel):
    ip_address: str
    reason: str
    duration_hours: int = 24

class BatchHoneytokenRequest(BaseModel):
    """Batch generate honeytokens for deployment"""
    upi_count: int = 5
    email_count: int = 3
    phone_count: int = 3
    deploy_to_databases: bool = False


# ═══════════════════════════════════════════════════════════════════════════════
# CREDENTIAL POISONING ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/poison/generate", response_model=List[PoisonedCredentialResponse])
def generate_poisoned_credentials(
    request: GenerateCredentialRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Generate poisoned (honeypot) credentials.
    
    Supported types: upi, phone, email, bank_account, credit_card
    """
    poisoner = get_poisoner()
    
    if request.credential_type not in ['upi', 'phone', 'email', 'bank_account', 'credit_card']:
        raise HTTPException(status_code=400, detail=f"Invalid credential type: {request.credential_type}")
    
    if request.count < 1 or request.count > 10:
        raise HTTPException(status_code=400, detail="Count must be between 1 and 10")
    
    results = []
    for _ in range(request.count):
        cred = poisoner.generate_credential(request.credential_type)
        
        # Store in database
        db_record = models.PoisonedCredential(
            poison_id=cred.poison_id,
            credential_type=cred.credential_type,
            credential_value=str(cred.credential_value),
            watermarks=cred.watermarks
        )
        db.add(db_record)
        
        results.append(PoisonedCredentialResponse(
            poison_id=cred.poison_id,
            credential_type=cred.credential_type,
            credential_value=cred.credential_value,
            watermarks=cred.watermarks,
            created_at=cred.created_at.isoformat()
        ))
    
    db.commit()
    logger.info(f"Generated {request.count} poisoned {request.credential_type} credentials")
    
    return results


@router.post("/poison/batch-generate")
def batch_generate_honeytokens(
    request: BatchHoneytokenRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Batch generate honeytokens of multiple types for deployment.
    
    This creates a comprehensive set of fake credentials that can be
    planted in databases, config files, and other locations to detect
    unauthorized access.
    """
    poisoner = get_poisoner()
    results = {
        "upi_tokens": [],
        "email_tokens": [],
        "phone_tokens": [],
        "deployment_script": None
    }
    
    # Generate UPI honeytokens
    for _ in range(request.upi_count):
        cred = poisoner.generate_credential('upi')
        db.add(models.PoisonedCredential(
            poison_id=cred.poison_id,
            credential_type='upi',
            credential_value=str(cred.credential_value),
            watermarks=cred.watermarks
        ))
        results["upi_tokens"].append({
            "credential": cred.credential_value,
            "poison_id": cred.poison_id
        })
    
    # Generate email honeytokens
    for _ in range(request.email_count):
        cred = poisoner.generate_credential('email')
        db.add(models.PoisonedCredential(
            poison_id=cred.poison_id,
            credential_type='email',
            credential_value=str(cred.credential_value),
            watermarks=cred.watermarks
        ))
        results["email_tokens"].append({
            "credential": cred.credential_value,
            "poison_id": cred.poison_id
        })
    
    # Generate phone honeytokens
    for _ in range(request.phone_count):
        cred = poisoner.generate_credential('phone')
        db.add(models.PoisonedCredential(
            poison_id=cred.poison_id,
            credential_type='phone',
            credential_value=str(cred.credential_value),
            watermarks=cred.watermarks
        ))
        results["phone_tokens"].append({
            "credential": cred.credential_value,
            "poison_id": cred.poison_id
        })
    
    db.commit()
    
    # Generate deployment instructions
    results["deployment_script"] = f"""
# Honeytoken Deployment Script
# Generated: {datetime.utcnow().isoformat()}
# Total tokens: {request.upi_count + request.email_count + request.phone_count}

# Plant these credentials in strategic locations:
# 1. Database tables that are frequently targeted
# 2. Config files with "backup" or "old" prefixes  
# 3. Environment variable files (with clear naming)
# 4. Internal documentation and wikis

# Monitor endpoint: GET /security/poison/alerts
"""
    
    logger.info(f"Batch generated {request.upi_count + request.email_count + request.phone_count} honeytokens")
    
    return {
        "success": True,
        "total_generated": request.upi_count + request.email_count + request.phone_count,
        **results
    }


@router.post("/poison/report-usage")
def report_credential_usage(
    poison_id: str,
    request: Request,
    db: Session = Depends(database.get_db)
):
    """
    Report usage of a poisoned credential (called when honeypot is accessed).
    
    This endpoint can be called anonymously to record attacker activity.
    """
    poisoner = get_poisoner()
    
    # Get request info
    source_ip = request.client.host if request.client else None
    user_agent = request.headers.get('user-agent')
    
    alert = poisoner.record_usage(
        poison_id=poison_id,
        source_ip=source_ip,
        user_agent=user_agent
    )
    
    # Update database
    db_record = db.query(models.PoisonedCredential).filter(
        models.PoisonedCredential.poison_id == poison_id
    ).first()
    
    if db_record:
        db_record.is_used = True
        db_record.usage_count += 1
        db_record.last_used_at = datetime.utcnow()
        db_record.attacker_info = {
            'source_ip': source_ip,
            'user_agent': user_agent,
            'last_access': datetime.utcnow().isoformat()
        }
        db.commit()
        
        # Auto-blacklist IP if multiple honeytokens accessed
        if source_ip and db_record.usage_count >= 3:
            logger.warning(f"Auto-blacklisting IP {source_ip} for repeated honeytoken access")
            # Could add to blacklist table here
    
    return {"status": "recorded", "alert": alert}


@router.get("/poison/alerts", response_model=List[CredentialUsageAlert])
def get_poisoning_alerts(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get alerts for accessed poisoned credentials"""
    poisoner = get_poisoner()
    
    alerts = []
    for alert in poisoner.get_alerts():
        alerts.append(CredentialUsageAlert(
            poison_id=alert['poison_id'],
            credential_type=alert['credential_type'],
            usage_count=alert['usage_count'],
            source_ip=alert.get('source_ip'),
            detected_at=alert['detected_at']
        ))
    
    return alerts


@router.get("/poison/stats")
def get_poisoning_stats(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get comprehensive poisoning statistics"""
    
    total_honeytokens = db.query(models.PoisonedCredential).count()
    triggered_honeytokens = db.query(models.PoisonedCredential).filter(
        models.PoisonedCredential.is_used == True
    ).count()
    
    # Group by type
    by_type = db.query(
        models.PoisonedCredential.credential_type,
        func.count(models.PoisonedCredential.id)
    ).group_by(models.PoisonedCredential.credential_type).all()
    
    # Recent accesses (last 24 hours)
    recent_time = datetime.utcnow() - timedelta(hours=24)
    recent_accesses = db.query(models.PoisonedCredential).filter(
        models.PoisonedCredential.last_used_at >= recent_time
    ).count()
    
    return {
        "total_honeytokens": total_honeytokens,
        "triggered_honeytokens": triggered_honeytokens,
        "detection_rate": round((triggered_honeytokens / total_honeytokens * 100) if total_honeytokens > 0 else 0, 1),
        "by_type": {t: c for t, c in by_type},
        "recent_accesses_24h": recent_accesses
    }


# ═══════════════════════════════════════════════════════════════════════════════
# PHANTOM PASSWORD ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/phantom-password/set", response_model=PhantomPasswordResponse)
def set_phantom_password(
    request: PhantomPasswordRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Set a phantom (decoy) password for breach detection.
    
    If this password is ever used in a login attempt, it indicates
    credential theft and triggers an alert.
    """
    manager = get_phantom_manager()
    
    result = manager.create_phantom_password(
        user_id=current_user.id,
        phantom_password=request.phantom_password
    )
    
    # Store in database
    import hashlib
    phantom_hash = hashlib.sha256(request.phantom_password.encode()).hexdigest()
    
    db_record = models.PhantomPassword(
        user_id=current_user.id,
        phantom_hash=phantom_hash
    )
    db.add(db_record)
    db.commit()
    
    return PhantomPasswordResponse(
        phantom_id=result['phantom_id'],
        message=result['message']
    )


@router.post("/phantom-password/check", response_model=PhantomCheckResponse)
def check_phantom_password(
    request: PhantomCheckRequest,
    req: Request,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Check if a password is a phantom password.
    
    This is called during authentication to detect breach attempts.
    """
    manager = get_phantom_manager()
    
    source_ip = req.client.host if req.client else None
    device_info = req.headers.get('user-agent')
    
    is_phantom, trigger_data = manager.check_password(
        user_id=current_user.id,
        password=request.password,
        source_ip=source_ip,
        device_info=device_info
    )
    
    if is_phantom:
        # Update database
        phantom_record = db.query(models.PhantomPassword).filter(
            models.PhantomPassword.user_id == current_user.id
        ).first()
        
        if phantom_record:
            phantom_record.is_triggered = True
            phantom_record.trigger_count += 1
            phantom_record.last_trigger_at = datetime.utcnow()
            phantom_record.last_trigger_ip = source_ip
            phantom_record.last_trigger_device = device_info
            db.commit()
        
        return PhantomCheckResponse(
            is_phantom=True,
            breach_detected=True,
            phantom_id=trigger_data['phantom_id'],
            message="🚨 BREACH DETECTED! This phantom password was used, indicating credential theft."
        )
    
    return PhantomCheckResponse(
        is_phantom=False,
        breach_detected=False,
        message="Password is not a phantom password."
    )


@router.get("/phantom-password/triggers", response_model=List[PhantomTrigger])
def get_phantom_triggers(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get history of phantom password triggers (breach attempts)"""
    manager = get_phantom_manager()
    
    triggers = manager.get_triggers(user_id=current_user.id)
    
    return [
        PhantomTrigger(
            phantom_id=t['phantom_id'],
            source_ip=t.get('source_ip'),
            trigger_count=t['trigger_count'],
            triggered_at=t['triggered_at']
        )
        for t in triggers
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# IP BLACKLISTING (Phase 5 Enhancement)
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/blacklist/add")
def add_to_blacklist(
    request: IPBlacklistRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Add an IP address to the blacklist (Persistent).
    
    Blacklisted IPs will have their transactions automatically blocked.
    """
    expiry = datetime.utcnow() + timedelta(hours=request.duration_hours)
    
    # Check if already exists
    existing = db.query(models.IPBlacklist).filter(
        models.IPBlacklist.ip_address == request.ip_address
    ).first()
    
    if existing:
        existing.reason = request.reason
        existing.expires_at = expiry
        existing.added_by = current_user.id
        existing.updated_at = datetime.utcnow()
    else:
        new_entry = models.IPBlacklist(
            ip_address=request.ip_address,
            reason=request.reason,
            expires_at=expiry,
            added_by=current_user.id
        )
        db.add(new_entry)
    
    db.commit()
    logger.warning(f"IP {request.ip_address} added to blacklist (DB): {request.reason}")
    
    return {
        "success": True,
        "ip_address": request.ip_address,
        "expires_at": expiry.isoformat()
    }


@router.get("/blacklist/check/{ip_address}")
def check_blacklist(
    ip_address: str,
    db: Session = Depends(database.get_db)
):
    """Check if an IP is blacklisted"""
    entry = db.query(models.IPBlacklist).filter(
        models.IPBlacklist.ip_address == ip_address
    ).first()
    
    if entry:
        if entry.expires_at > datetime.utcnow():
            return {
                "blacklisted": True,
                "reason": entry.reason,
                "expires_at": entry.expires_at.isoformat()
            }
        else:
            # Auto-remove expired
            db.delete(entry)
            db.commit()
    
    return {"blacklisted": False}


@router.get("/blacklist/list")
def list_blacklist(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Get all active blacklisted IPs"""
    now = datetime.utcnow()
    
    # Clean expired
    expired = db.query(models.IPBlacklist).filter(models.IPBlacklist.expires_at <= now).all()
    for e in expired:
        db.delete(e)
    if expired:
        db.commit()
        
    active = db.query(models.IPBlacklist).all()
    
    return {
        "blacklisted_ips": [
            {
                "ip": entry.ip_address,
                "reason": entry.reason,
                "expires_at": entry.expires_at.isoformat(),
                "added_by": entry.added_by
            }
            for entry in active
        ],
        "total": len(active)
    }


@router.delete("/blacklist/remove/{ip_address}")
def remove_from_blacklist(
    ip_address: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Remove an IP from the blacklist"""
    entry = db.query(models.IPBlacklist).filter(
        models.IPBlacklist.ip_address == ip_address
    ).first()
    
    if entry:
        db.delete(entry)
        db.commit()
        logger.info(f"IP {ip_address} removed from blacklist")
        return {"success": True, "message": f"IP {ip_address} removed"}
    
    return {"success": False, "message": "IP not in blacklist"}

