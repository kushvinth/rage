from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════════
# TOKEN SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# ═══════════════════════════════════════════════════════════════════════════════
# USER SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class UserBase(BaseModel):
    email: EmailStr
    phone: str = Field(..., pattern=r"^\+?[1-9]\d{1,14}$")
    full_name: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    pin: str = Field(..., min_length=4, max_length=6)  # UPI PIN

class User(UserBase):
    id: str
    is_active: bool
    shadow_protection_enabled: bool = True  # Phase 2: Consent toggle
    
    class Config:
        from_attributes = True

class UserSettings(BaseModel):
    """User settings update schema"""
    shadow_protection_enabled: Optional[bool] = None

# ═══════════════════════════════════════════════════════════════════════════════
# WALLET SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class WalletBase(BaseModel):
    currency: str = "INR"

class Wallet(WalletBase):
    id: str
    balance: float
    upi_id: str
    
    class Config:
        from_attributes = True

class UserWithWallet(User):
    wallet: Optional[Wallet] = None

# ═══════════════════════════════════════════════════════════════════════════════
# CONTACT SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class ContactBase(BaseModel):
    name: str
    phone: Optional[str] = None
    upi_id: str
    is_favorite: bool = False

class ContactCreate(ContactBase):
    pass

class Contact(ContactBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ═══════════════════════════════════════════════════════════════════════════════
# UPI 2.0 DEVICE & PAYLOAD SCHEMAS (Phase 1: Realism)
# ═══════════════════════════════════════════════════════════════════════════════
class DeviceInfo(BaseModel):
    """Device fingerprint for UPI 2.0 compliance"""
    device_id: str = Field(..., description="Unique device fingerprint (SHA256 of IMEI/Android ID)")
    sim_id: Optional[str] = Field(None, description="ICCID of SIM card")
    device_model: Optional[str] = Field(None, description="Device model e.g., 'Pixel 7 Pro'")
    app_version: str = Field(default="1.0.0", description="App version string")
    os_version: Optional[str] = Field(None, description="OS version e.g., 'Android 14'")

class GeoLocation(BaseModel):
    """Geographic location for transaction"""
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    accuracy: Optional[float] = Field(None, description="Location accuracy in meters")

class PayerDetails(BaseModel):
    """UPI 2.0 Payer information"""
    upi_id: str
    name: Optional[str] = None
    account_type: str = Field(default="SAVINGS", description="SAVINGS, CURRENT, etc.")

class PayeeDetails(BaseModel):
    """UPI 2.0 Payee information"""
    upi_id: str
    name: Optional[str] = None
    merchant_code: Optional[str] = Field(None, description="MCC for merchants")

# ═══════════════════════════════════════════════════════════════════════════════
# TRANSACTION SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class TransactionCreate(BaseModel):
    """UPI 2.0 Compliant Transaction Request"""
    amount: float = Field(..., gt=0)
    receiver_upi_id: str
    note: Optional[str] = None
    
    # Phase 1: UPI 2.0 Realistic Fields
    device_info: Optional[DeviceInfo] = None
    geo_location: Optional[GeoLocation] = None
    payer_details: Optional[PayerDetails] = None
    ip_address: Optional[str] = None

class Transaction(BaseModel):
    id: str
    sender_wallet_id: str
    receiver_wallet_id: str
    amount: float
    status: str
    timestamp: datetime
    reference_id: str
    note: Optional[str] = None
    
    class Config:
        from_attributes = True

class TransactionWithDetails(Transaction):
    """Transaction with sender/receiver info for history"""
    sender_upi: Optional[str] = None
    receiver_upi: Optional[str] = None


class TimelockInfo(BaseModel):
    """Time-lock details for a transaction"""
    lock_id: str
    lock_until: str
    otp_code: Optional[str] = None
    message: str


class TransactionResponse(BaseModel):
    """Enhanced transaction response with fraud detection info"""
    id: str
    reference_id: str
    amount: float
    status: str
    timestamp: str
    sender_upi: str
    receiver_upi: str
    note: Optional[str] = None
    fraud_score: float
    fraud_category: str
    shadow_id: str
    timelock: Optional[TimelockInfo] = None

# ═══════════════════════════════════════════════════════════════════════════════
# PIN SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════
class PINVerify(BaseModel):
    pin: str = Field(..., min_length=4, max_length=6)

class PINSet(BaseModel):
    new_pin: str = Field(..., min_length=4, max_length=6)

class PINVerifyResponse(BaseModel):
    valid: bool
    message: str

# ═══════════════════════════════════════════════════════════════════════════════
# PHANTOM TRANSACTION SCHEMAS (MITM Detection)
# ═══════════════════════════════════════════════════════════════════════════════
class PhantomCreate(BaseModel):
    """Request to create a phantom for protected transfer"""
    intended_recipient_upi: str
    intended_amount: float = Field(..., gt=0)

class PhantomResponse(BaseModel):
    """Phantom creation response"""
    phantom_id: str
    message: str

class PhantomVerify(BaseModel):
    """Phantom verification request"""
    phantom_id: str
    received_recipient_upi: str

class ProtectedTransferRequest(BaseModel):
    """Protected transfer that uses phantom verification"""
    phantom_id: str
    amount: float = Field(..., gt=0)
    receiver_upi_id: str
    note: Optional[str] = None
    session_data: Optional[dict] = None  # ML features from frontend

class ProtectedTransferResponse(BaseModel):
    """Response for protected transfer"""
    success: bool
    transaction: Optional[Transaction] = None
    mitm_detected: bool = False
    attacker_upi: Optional[str] = None
    fraud_analysis: Optional[Dict[str, Any]] = None
    message: str

class MITMAlert(BaseModel):
    """MITM attack detection alert"""
    phantom_id: str
    expected_recipient: str
    attacker_upi: str
    blocked_amount: float
    detected_at: datetime
    message: str = "MITM Attack Detected! Transaction blocked."
