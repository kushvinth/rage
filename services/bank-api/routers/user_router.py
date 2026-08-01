from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, auth, database

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=schemas.UserWithWallet)
def get_current_user_profile(current_user: models.User = Depends(auth.get_current_user)):
    """Get current user's profile and wallet"""
    return current_user

@router.get("/lookup/{phone}", response_model=schemas.Wallet)
def lookup_user_by_phone(
    phone: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Find a user's wallet by phone number (for sending money)"""
    user = db.query(models.User).filter(models.User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.wallet

@router.get("/lookup-upi/{upi_id}", response_model=schemas.Wallet)
def lookup_user_by_upi(
    upi_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Find a user's wallet by UPI ID"""
    wallet = db.query(models.Wallet).filter(models.Wallet.upi_id == upi_id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="UPI ID not found")
    return wallet

@router.put("/me/pin", response_model=schemas.PINVerifyResponse)
def update_pin(
    pin_data: schemas.PINSet,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Set or update UPI PIN"""
    current_user.pin_hash = auth.get_password_hash(pin_data.new_pin)
    db.commit()
    return {"valid": True, "message": "PIN updated successfully"}


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2: USER SETTINGS (Shadow Protection Toggle)
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/me/settings")
def get_user_settings(current_user: models.User = Depends(auth.get_current_user)):
    """Get user's security settings including shadow protection status"""
    return {
        "shadow_protection_enabled": current_user.shadow_protection_enabled,
        "registered_devices": current_user.registered_devices or [],
        "primary_device_id": current_user.primary_device_id
    }

@router.put("/me/settings")
def update_user_settings(
    settings: schemas.UserSettings,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Update user's security settings.
    
    Shadow Protection Toggle:
    - ON (default): Phantom transactions verify integrity before real transfer
    - OFF: Direct transfers, user accepts MITM risk
    """
    if settings.shadow_protection_enabled is not None:
        current_user.shadow_protection_enabled = settings.shadow_protection_enabled
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": f"Shadow protection {'enabled' if current_user.shadow_protection_enabled else 'disabled'}",
        "shadow_protection_enabled": current_user.shadow_protection_enabled
    }

@router.post("/me/devices/register")
def register_device(
    device: schemas.DeviceInfo,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Register a new device for UPI transactions.
    
    This stores device fingerprint for fraud detection and UPI compliance.
    """
    import datetime
    
    devices = current_user.registered_devices or []
    
    # Check if device already registered
    existing = next((d for d in devices if d.get("device_id") == device.device_id), None)
    if existing:
        # Update existing device info
        existing["sim_id"] = device.sim_id
        existing["app_version"] = device.app_version
        existing["last_seen"] = datetime.datetime.utcnow().isoformat()
    else:
        # Add new device
        devices.append({
            "device_id": device.device_id,
            "sim_id": device.sim_id,
            "device_model": device.device_model,
            "app_version": device.app_version,
            "os_version": device.os_version,
            "registered_at": datetime.datetime.utcnow().isoformat(),
            "last_seen": datetime.datetime.utcnow().isoformat()
        })
    
    current_user.registered_devices = devices
    if not current_user.primary_device_id:
        current_user.primary_device_id = device.device_id
    
    db.commit()
    
    return {
        "success": True,
        "message": "Device registered successfully",
        "device_id": device.device_id,
        "is_primary": current_user.primary_device_id == device.device_id
    }

