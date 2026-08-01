"""
rage Shadow Transaction Layer
================================
Mirrors high-risk transactions, performs live behavioral profiling, 
and integrates with phantom transaction detection.

Copied from FortiFi with adaptations for rage's SQLAlchemy models.
"""

import uuid
import random
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger("rage.shadow")


@dataclass
class ShadowResult:
    """Result of shadow transaction verification"""
    shadow_id: str
    is_clean: bool  # True if no tampering detected
    original_recipient: str
    received_recipient: Optional[str] = None
    attacker_data: Optional[Dict] = None
    detection_time: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "shadow_id": self.shadow_id,
            "is_clean": self.is_clean,
            "original_recipient": self.original_recipient,
            "received_recipient": self.received_recipient,
            "attacker_data": self.attacker_data,
            "detection_time": self.detection_time.isoformat() if self.detection_time else None
        }


class ShadowTransactionManager:
    """
    Manages shadow (decoy) transactions for fraud detection.
    
    Shadow transactions mirror real high-value transactions:
    - If intercepted by fraudster, reveals attack without losing real funds
    - Captures attacker behavior and tactics
    - Integrates with phantom detection for enhanced protection
    """
    
    def __init__(self, db_session=None):
        """
        Initialize manager.
        
        Args:
            db_session: SQLAlchemy session (optional, for persistence)
        """
        self.db = db_session
        self._pending_shadows: Dict[str, Dict] = {}  # In-memory for demo
        self._triggered_shadows: List[Dict] = []
        
    def create_shadow(
        self,
        user_id: str,
        intended_recipient: str,
        amount: float,
        session_data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create a shadow transaction that mirrors a real one.
        
        Args:
            user_id: Sender's user ID
            intended_recipient: Original intended recipient
            amount: Transaction amount
            session_data: Optional session/device info
            
        Returns:
            Shadow transaction payload
        """
        shadow_id = f"SHADOW-{uuid.uuid4().hex[:12].upper()}"
        
        # Generate behavioral profile for the shadow
        session_fingerprint = session_data.get('device_fingerprint', uuid.uuid4().hex[:8]) if session_data else uuid.uuid4().hex[:8]
        
        shadow_data = {
            "shadow_tx_id": shadow_id,
            "user_id": user_id,
            "amount": round(amount * 0.001, 2),  # Shadow uses tiny amount (0.1%)
            "receiver_upi": intended_recipient,
            "original_amount": amount,
            "session_fingerprint": session_fingerprint,
            "created_at": datetime.utcnow(),
            "is_shadow": True,
            "note": f"SHADOW:{shadow_id}"
        }
        
        # Store pending shadow
        self._pending_shadows[shadow_id] = shadow_data
        
        logger.info("=" * 70)
        logger.info(f"🔮 SHADOW CREATED: {shadow_id}")
        logger.info(f"   Target: {intended_recipient} | Shadow Amount: ₹{shadow_data['amount']}")
        logger.info("=" * 70)
        
        return {
            "shadow_id": shadow_id,
            "amount": shadow_data['amount'],
            "receiver_upi": intended_recipient,
            "note": shadow_data['note'],
            "is_shadow": True
        }
    
    def verify_shadow(
        self,
        shadow_id: str,
        received_recipient: str
    ) -> ShadowResult:
        """
        Verify if shadow transaction was tampered with.
        
        Args:
            shadow_id: Shadow transaction ID
            received_recipient: Recipient seen in the request
            
        Returns:
            ShadowResult with detection details
        """
        if shadow_id not in self._pending_shadows:
            logger.warning(f"⚠️ Unknown shadow ID: {shadow_id}")
            return ShadowResult(
                shadow_id=shadow_id,
                is_clean=False,
                original_recipient="UNKNOWN"
            )
        
        shadow_data = self._pending_shadows.pop(shadow_id)
        expected = shadow_data["receiver_upi"]
        
        # TAMPERING DETECTION
        if received_recipient != expected:
            # 🚨 Shadow was intercepted!
            detection_time = datetime.utcnow()
            
            attacker_data = {
                "attacker_upi": received_recipient,
                "original_recipient": expected,
                "intercepted_amount": shadow_data["original_amount"],
                "shadow_amount": shadow_data["amount"],
                "detected_at": detection_time.isoformat(),
                "session_fingerprint": shadow_data["session_fingerprint"]
            }
            
            trigger_record = {
                **shadow_data,
                "attacker_data": attacker_data,
                "triggered_at": detection_time,
                "is_triggered": True
            }
            self._triggered_shadows.append(trigger_record)
            
            logger.error("\n" + "!" * 80)
            logger.error("🚨🚨🚨 SHADOW INTERCEPTED - ATTACK DETECTED! 🚨🚨🚨")
            logger.error("!" * 80)
            logger.error(f"│ Shadow ID:      {shadow_id}")
            logger.error(f"│ Expected:       {expected} (Original)")
            logger.error(f"│ Attacker UPI:   {received_recipient} 💀")
            logger.error(f"│ Protected:      ₹{shadow_data['original_amount']}")
            logger.error(f"│ Action:         ⛔ REAL TRANSACTION WILL BE BLOCKED")
            logger.error("!" * 80 + "\n")
            
            return ShadowResult(
                shadow_id=shadow_id,
                is_clean=False,
                original_recipient=expected,
                received_recipient=received_recipient,
                attacker_data=attacker_data,
                detection_time=detection_time
            )
        
        # Shadow is clean
        logger.info(f"✅ Shadow {shadow_id} verified clean - no tampering")
        return ShadowResult(
            shadow_id=shadow_id,
            is_clean=True,
            original_recipient=expected,
            received_recipient=received_recipient
        )
    
    def get_triggered_shadows(self) -> List[Dict]:
        """Get all triggered shadow records"""
        return self._triggered_shadows.copy()
    
    def get_pending_count(self) -> int:
        """Get count of pending shadow verifications"""
        return len(self._pending_shadows)
    
    def clear_expired(self, max_age_seconds: int = 120):
        """Clear shadows that weren't verified in time"""
        now = datetime.utcnow()
        expired = []
        
        for shadow_id, data in self._pending_shadows.items():
            age = (now - data["created_at"]).total_seconds()
            if age > max_age_seconds:
                expired.append(shadow_id)
        
        for shadow_id in expired:
            del self._pending_shadows[shadow_id]
            logger.warning(f"⏰ Expired shadow: {shadow_id}")
        
        return len(expired)


# Singleton instance for easy import
_shadow_manager: Optional[ShadowTransactionManager] = None


def get_shadow_manager() -> ShadowTransactionManager:
    """Get singleton shadow manager instance"""
    global _shadow_manager
    if _shadow_manager is None:
        _shadow_manager = ShadowTransactionManager()
    return _shadow_manager


# Convenience functions
def create_shadow(user_id: str, recipient: str, amount: float, session: Dict = None) -> Dict:
    """Create a shadow transaction"""
    return get_shadow_manager().create_shadow(user_id, recipient, amount, session)


def verify_shadow(shadow_id: str, recipient: str) -> ShadowResult:
    """Verify a shadow transaction"""
    return get_shadow_manager().verify_shadow(shadow_id, recipient)


if __name__ == "__main__":
    # Demo
    manager = ShadowTransactionManager()
    
    # Create shadow
    shadow = manager.create_shadow(
        user_id="user123",
        intended_recipient="bob@upi",
        amount=5000,
        session_data={"device_fingerprint": "device_abc"}
    )
    print(f"Created shadow: {shadow}")
    
    # Verify clean (no tampering)
    result = manager.verify_shadow(shadow["shadow_id"], "bob@upi")
    print(f"Clean verification: {result.to_dict()}")
    
    # Create another and simulate attack
    shadow2 = manager.create_shadow(
        user_id="user123",
        intended_recipient="alice@upi",
        amount=10000
    )
    
    # Attacker intercepts and changes recipient
    result2 = manager.verify_shadow(shadow2["shadow_id"], "attacker@evil")
    print(f"Attack detected: {result2.to_dict()}")
    
    print(f"\nTriggered alerts: {len(manager.get_triggered_shadows())}")
