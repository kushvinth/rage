"""
rage Phantom Transaction Detector
====================================
Proactive MITM detection using phantom (decoy) transactions.

How it works:
1. Before real transfer, send a phantom transaction through the same channel
2. Phantom contains a known recipient and a verification token
3. If MITM modifies the phantom, the recipient will be different
4. Compare sent vs received recipient to detect tampering
5. Block real transaction if tampering detected
"""

import uuid
import hashlib
import time
import logging
from datetime import datetime
from typing import Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger("rage")

# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class PhantomResult:
    """Result of phantom transaction verification"""
    is_safe: bool
    phantom_id: str
    expected_recipient: str
    received_recipient: Optional[str] = None
    attacker_upi: Optional[str] = None
    detection_time: Optional[datetime] = None
    
    def to_dict(self):
        return {
            "is_safe": self.is_safe,
            "phantom_id": self.phantom_id,
            "expected_recipient": self.expected_recipient,
            "received_recipient": self.received_recipient,
            "attacker_upi": self.attacker_upi,
            "detection_time": self.detection_time.isoformat() if self.detection_time else None
        }

# ═══════════════════════════════════════════════════════════════════════════════
# PHANTOM STORAGE (In-memory for demo, use Redis/DB in production)
# ═══════════════════════════════════════════════════════════════════════════════

# Stores pending phantoms: {phantom_id: expected_recipient}
_pending_phantoms: dict = {}

# Stores MITM alerts for logging
_mitm_alerts: list = []

# ═══════════════════════════════════════════════════════════════════════════════
# CORE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def generate_phantom_id() -> str:
    """Generate unique phantom transaction ID"""
    return f"PHANTOM-{uuid.uuid4().hex[:12].upper()}"


def create_phantom_payload(
    sender_id: int,
    intended_recipient_upi: str,
    real_amount: float
) -> dict:
    """
    Create a phantom transaction payload.
    
    The phantom mirrors the real transaction but with:
    - Tiny amount (₹0.01) 
    - Special phantom marker
    - Verification token
    """
    phantom_id = generate_phantom_id()
    
    # Store expected recipient for later verification
    _pending_phantoms[phantom_id] = {
        "expected_recipient": intended_recipient_upi,
        "sender_id": sender_id,
        "real_amount": real_amount,
        "created_at": datetime.now()
    }
    
    logger.info("=" * 70)
    logger.info(f"🔮 PHANTOM CREATED: {phantom_id}")
    logger.info(f"   Target: {intended_recipient_upi} | Amount: ₹0.01")
    logger.info("=" * 70)
    
    return {
        "phantom_id": phantom_id,
        "amount": 0.01,  # Tiny amount
        "receiver_upi_id": intended_recipient_upi,
        "note": f"PHANTOM:{phantom_id}",  # Marker for identification
        "is_phantom": True
    }


def verify_phantom(
    phantom_id: str,
    received_recipient: str
) -> PhantomResult:
    """
    Verify if phantom was tampered with during transit.
    
    Returns PhantomResult with detection details.
    """
    if phantom_id not in _pending_phantoms:
        logger.warning(f"⚠️ Unknown phantom ID: {phantom_id}")
        return PhantomResult(
            is_safe=False,
            phantom_id=phantom_id,
            expected_recipient="UNKNOWN"
        )
    
    phantom_data = _pending_phantoms.pop(phantom_id)
    expected = phantom_data["expected_recipient"]

    logger.info(f"🔍 [PHANTOM] Verifying Integrity for {phantom_id}")
    logger.info(f"   Expected: {expected}")
    logger.info(f"   Received: {received_recipient}")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MITM DETECTION LOGIC
    # ═══════════════════════════════════════════════════════════════════════════
    if received_recipient != expected:
        # 🚨 MITM DETECTED!
        detection_time = datetime.now()
        
        alert = {
            "phantom_id": phantom_id,
            "expected_recipient": expected,
            "attacker_upi": received_recipient,
            "sender_id": phantom_data["sender_id"],
            "blocked_amount": phantom_data["real_amount"],
            "detected_at": detection_time
        }
        _mitm_alerts.append(alert)
        
        logger.error("\n" + "!" * 80)
        logger.error("🚨🚨🚨 MITM ATTACK DETECTED! 🚨🚨🚨")
        logger.error("!" * 80)
        logger.error(f"│ Phantom ID:     {phantom_id}")
        logger.error(f"│ Expected:       {expected} (Original Recipient)")
        logger.error(f"│ Got (Attacker): {received_recipient} 💀")
        logger.error(f"│ Blocked Amount: ₹{phantom_data['real_amount']}")
        logger.error(f"│ Action:         ⛔ REAL TRANSACTION BLOCKED")
        logger.error("!" * 80 + "\n")
        
        return PhantomResult(
            is_safe=False,
            phantom_id=phantom_id,
            expected_recipient=expected,
            received_recipient=received_recipient,
            attacker_upi=received_recipient,
            detection_time=detection_time
        )
    
    # ✅ No tampering detected
    logger.info(f"✅ Phantom {phantom_id} verified clean")
    return PhantomResult(
        is_safe=True,
        phantom_id=phantom_id,
        expected_recipient=expected,
        received_recipient=received_recipient
    )


def get_mitm_alerts() -> list:
    """Get all recorded MITM alerts"""
    return _mitm_alerts.copy()


def clear_expired_phantoms(max_age_seconds: int = 60):
    """Clean up phantoms that weren't verified in time"""
    now = datetime.now()
    expired = []
    
    for phantom_id, data in _pending_phantoms.items():
        age = (now - data["created_at"]).total_seconds()
        if age > max_age_seconds:
            expired.append(phantom_id)
    
    for phantom_id in expired:
        del _pending_phantoms[phantom_id]
        logger.warning(f"⏰ Expired phantom: {phantom_id}")


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_pending_phantom_count() -> int:
    """Get count of pending phantom verifications"""
    return len(_pending_phantoms)


def is_phantom_request(note: str) -> Tuple[bool, Optional[str]]:
    """
    Check if a transaction is a phantom based on note.
    Returns (is_phantom, phantom_id)
    """
    if note and note.startswith("PHANTOM:"):
        phantom_id = note.replace("PHANTOM:", "")
        return True, phantom_id
    return False, None
