from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, DateTime, Enum, Text, JSON
from sqlalchemy.orm import relationship
from database import Base
import uuid
import datetime
import enum

def generate_uuid():
    return str(uuid.uuid4())

class TransactionStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    TIMELOCKED = "TIMELOCKED"

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    full_name = Column(String)
    hashed_password = Column(String)
    pin_hash = Column(String, nullable=True)  # UPI PIN (hashed)
    is_active = Column(Boolean, default=True)
    
    # Phase 2: Shadow Protection Toggle (Consent)
    shadow_protection_enabled = Column(Boolean, default=True)  # User consent for phantom protection
    
    # Phase 1: Device Registration for UPI Realism
    registered_devices = Column(JSON, nullable=True)  # List of {device_id, sim_id, app_version, registered_at}
    primary_device_id = Column(String, nullable=True)  # Current primary device

    wallet = relationship("Wallet", back_populates="owner", uselist=False)
    contacts = relationship("Contact", back_populates="owner")
    spend_limit = relationship("SpendLimit", back_populates="user", uselist=False)
    phantom_passwords = relationship("PhantomPassword", back_populates="user")

class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    balance = Column(Float, default=0.0)
    currency = Column(String, default="INR")
    upi_id = Column(String, unique=True, index=True)

    owner = relationship("User", back_populates="wallet")
    sent_transactions = relationship("Transaction", foreign_keys="[Transaction.sender_wallet_id]", back_populates="sender")
    received_transactions = relationship("Transaction", foreign_keys="[Transaction.receiver_wallet_id]", back_populates="receiver")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, default=generate_uuid)
    sender_wallet_id = Column(String, ForeignKey("wallets.id"))
    receiver_wallet_id = Column(String, ForeignKey("wallets.id"))
    amount = Column(Float)
    status = Column(String, default=TransactionStatus.PENDING)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    reference_id = Column(String, unique=True, index=True)
    note = Column(String, nullable=True)  # Transaction note/description
    
    # Phase 1: UPI 2.0 Realistic Payload Fields
    sim_id = Column(String, nullable=True)  # ICCID of SIM card
    device_id = Column(String, nullable=True)  # Device fingerprint/IMEI hash
    device_model = Column(String, nullable=True)  # e.g., "Pixel 7 Pro"
    app_version = Column(String, nullable=True)  # e.g., "23.42.1"
    geo_lat = Column(Float, nullable=True)  # Latitude
    geo_long = Column(Float, nullable=True)  # Longitude
    ip_address = Column(String, nullable=True)  # Source IP
    
    # Fraud Detection Fields (now enabled)
    fraud_score = Column(Float, nullable=True)
    fraud_category = Column(String, nullable=True)  # LOW, MEDIUM, HIGH
    is_shadow_protected = Column(Boolean, default=False)  # Was phantom verification used
    mitm_detected = Column(Boolean, default=False)  # Was MITM attack detected

    sender = relationship("Wallet", foreign_keys=[sender_wallet_id], back_populates="sent_transactions")
    receiver = relationship("Wallet", foreign_keys=[receiver_wallet_id], back_populates="received_transactions")
    time_lock = relationship("TimeLock", back_populates="transaction", uselist=False)
    fraud_score_log = relationship("FraudScoreLog", back_populates="transaction", uselist=False)

class Contact(Base):
    """User's saved contacts for quick payments"""
    __tablename__ = "contacts"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    name = Column(String)
    phone = Column(String, nullable=True)
    upi_id = Column(String)
    is_favorite = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    owner = relationship("User", back_populates="contacts")


# ═══════════════════════════════════════════════════════════════════════════════
# FRAUD DETECTION MODELS
# ═══════════════════════════════════════════════════════════════════════════════

class ShadowTransaction(Base):
    """Mirrored decoy transactions for fraud detection"""
    __tablename__ = "shadow_transactions"

    id = Column(String, primary_key=True, default=generate_uuid)
    original_tx_id = Column(String, nullable=True)  # If shadowing a real tx
    shadow_tx_id = Column(String, unique=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    amount = Column(Float)
    receiver_upi = Column(String)
    is_triggered = Column(Boolean, default=False)  # Was fraudster interaction detected
    attacker_data = Column(JSON, nullable=True)  # Captured attacker info
    session_fingerprint = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    triggered_at = Column(DateTime, nullable=True)


class TimeLock(Base):
    """Temporary holds on risky transactions"""
    __tablename__ = "time_locks"

    id = Column(String, primary_key=True, default=generate_uuid)
    transaction_id = Column(String, ForeignKey("transactions.id"))
    lock_until = Column(DateTime)
    lock_duration_minutes = Column(Integer, default=5)
    verification_type = Column(String, default="OTP")  # OTP, BIOMETRIC, PIN
    verification_code = Column(String, nullable=True)  # Hashed OTP
    is_verified = Column(Boolean, default=False)
    is_released = Column(Boolean, default=False)
    is_blocked = Column(Boolean, default=False)
    reason = Column(String, nullable=True)  # Why it was locked
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)

    transaction = relationship("Transaction", back_populates="time_lock")


class FraudScoreLog(Base):
    """Detailed fraud scoring logs with factor breakdown"""
    __tablename__ = "fraud_score_logs"

    id = Column(String, primary_key=True, default=generate_uuid)
    transaction_id = Column(String, ForeignKey("transactions.id"))
    total_score = Column(Float)
    category = Column(String)  # LOW, MEDIUM, HIGH
    factors = Column(JSON)  # Detailed breakdown of scoring factors
    recommendation = Column(Text)
    should_block = Column(Boolean, default=False)
    should_timelock = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    transaction = relationship("Transaction", back_populates="fraud_score_log")


class PoisonedCredential(Base):
    """Honeypot credentials to trap attackers"""
    __tablename__ = "poisoned_credentials"

    id = Column(String, primary_key=True, default=generate_uuid)
    poison_id = Column(String, unique=True, index=True)  # Tracking ID
    credential_type = Column(String)  # email, mobile, upi, bank_account
    credential_value = Column(String)  # The fake credential
    watermarks = Column(JSON)  # Tracking markers
    is_used = Column(Boolean, default=False)  # Was it accessed by attacker
    usage_count = Column(Integer, default=0)
    attacker_info = Column(JSON, nullable=True)  # Captured on use
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)


class PhantomPassword(Base):
    """Decoy passwords for breach detection"""
    __tablename__ = "phantom_passwords"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    phantom_hash = Column(String)  # Hashed phantom password
    is_triggered = Column(Boolean, default=False)  # Was phantom used
    trigger_count = Column(Integer, default=0)
    last_trigger_ip = Column(String, nullable=True)
    last_trigger_device = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_trigger_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="phantom_passwords")


class SpendLimit(Base):
    """Dynamic spending limits per user"""
    __tablename__ = "spend_limits"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), unique=True)
    base_limit = Column(Float, default=50000.0)  # Default daily limit
    current_limit = Column(Float, default=50000.0)  # Risk-adjusted limit
    risk_multiplier = Column(Float, default=1.0)  # Adjustment factor
    spent_today = Column(Float, default=0.0)
    last_adjustment_reason = Column(String, nullable=True)
    last_reset = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="spend_limit")


class FraudPattern(Base):
    """Stored fraud patterns for federated learning"""
    __tablename__ = "fraud_patterns"

    id = Column(String, primary_key=True, default=generate_uuid)
    pattern_type = Column(String)  # phantom_trigger, ring_detected, synthetic_id
    pattern_hash = Column(String, unique=True)
    embedding = Column(JSON)  # Pattern vector/features
    institution_hash = Column(String, nullable=True)  # Anonymized source
    severity = Column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    occurrence_count = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)


class IPBlacklist(Base):
    """Persistent blacklist for malicious IPs"""
    __tablename__ = "ip_blacklists"

    id = Column(String, primary_key=True, default=generate_uuid)
    ip_address = Column(String, unique=True, index=True)
    reason = Column(String)
    added_by = Column(String, nullable=True)  # User ID or 'SYSTEM'
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

