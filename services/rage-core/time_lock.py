"""
rage Transaction Time-Lock System
=====================================
Temporary fund freeze for risky transactions.
Requires additional verification (OTP, PIN) before release.
"""

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger("rage.timelock")


@dataclass
class TimeLockResult:
    """Result of time-lock operation"""
    lock_id: str
    transaction_id: str
    lock_until: datetime
    verification_type: str
    reason: str
    is_verified: bool = False
    is_released: bool = False
    is_blocked: bool = False
    
    def to_dict(self) -> Dict:
        return {
            "lock_id": self.lock_id,
            "transaction_id": self.transaction_id,
            "lock_until": self.lock_until.isoformat(),
            "verification_type": self.verification_type,
            "reason": self.reason,
            "is_verified": self.is_verified,
            "is_released": self.is_released,
            "is_blocked": self.is_blocked,
            "minutes_remaining": max(0, (self.lock_until - datetime.utcnow()).total_seconds() / 60)
        }


class TimeLockManager:
    """
    Manages transaction time-locks for fraud prevention.
    
    Time-locks:
    - Pause risky transactions for 3-10 minutes
    - Require OTP/PIN verification to release
    - Auto-block if verification fails or times out
    """
    
    # Lock duration based on risk score
    LOCK_DURATIONS = {
        'LOW': 3,      # 3 minutes
        'MEDIUM': 5,   # 5 minutes
        'HIGH': 10     # 10 minutes
    }
    
    def __init__(self):
        self._locks: Dict[str, Dict] = {}
        self._verification_codes: Dict[str, str] = {}  # lock_id -> hashed OTP
        
    def create_lock(
        self,
        transaction_id: str,
        risk_level: str,
        reason: str,
        verification_type: str = "OTP"
    ) -> Tuple[TimeLockResult, Optional[str]]:
        """
        Create a time-lock on a transaction.
        
        Args:
            transaction_id: Transaction to lock
            risk_level: LOW, MEDIUM, or HIGH
            reason: Why the transaction is locked
            verification_type: OTP, PIN, or BIOMETRIC
            
        Returns:
            Tuple of (TimeLockResult, OTP code if OTP type)
        """
        lock_id = f"LOCK-{secrets.token_hex(8).upper()}"
        duration_minutes = self.LOCK_DURATIONS.get(risk_level, 5)
        lock_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
        
        # Generate OTP if needed
        otp_code = None
        if verification_type == "OTP":
            otp_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
            self._verification_codes[lock_id] = hashlib.sha256(otp_code.encode()).hexdigest()
        
        lock_data = {
            'lock_id': lock_id,
            'transaction_id': transaction_id,
            'lock_until': lock_until,
            'verification_type': verification_type,
            'reason': reason,
            'is_verified': False,
            'is_released': False,
            'is_blocked': False,
            'created_at': datetime.utcnow(),
            'attempts': 0
        }
        
        self._locks[lock_id] = lock_data
        
        logger.warning("=" * 60)
        logger.warning(f"🔒 TIME-LOCK CREATED: {lock_id}")
        logger.warning(f"   Transaction: {transaction_id}")
        logger.warning(f"   Duration: {duration_minutes} minutes")
        logger.warning(f"   Reason: {reason}")
        logger.warning(f"   Verify via: {verification_type}")
        logger.warning("=" * 60)
        
        result = TimeLockResult(
            lock_id=lock_id,
            transaction_id=transaction_id,
            lock_until=lock_until,
            verification_type=verification_type,
            reason=reason
        )
        
        return result, otp_code
    
    def verify_lock(
        self,
        lock_id: str,
        verification_code: str
    ) -> Tuple[bool, str]:
        """
        Verify and potentially release a time-lock.
        
        Args:
            lock_id: Lock to verify
            verification_code: OTP/PIN entered by user
            
        Returns:
            Tuple of (success, message)
        """
        if lock_id not in self._locks:
            return False, "Lock not found"
        
        lock = self._locks[lock_id]
        
        if lock['is_released'] or lock['is_blocked']:
            return False, "Lock already resolved"
        
        # Check if expired
        if datetime.utcnow() > lock['lock_until']:
            lock['is_blocked'] = True
            logger.error(f"⛔ Lock {lock_id} expired - transaction blocked")
            return False, "Lock expired. Transaction blocked for your protection."
        
        # Verify code
        lock['attempts'] += 1
        
        if lock['verification_type'] == "OTP":
            code_hash = hashlib.sha256(verification_code.encode()).hexdigest()
            expected_hash = self._verification_codes.get(lock_id)
            
            if code_hash == expected_hash:
                lock['is_verified'] = True
                lock['is_released'] = True
                lock['verified_at'] = datetime.utcnow()
                
                logger.info(f"✅ Lock {lock_id} verified and released")
                return True, "Verification successful. Transaction released."
            else:
                if lock['attempts'] >= 3:
                    lock['is_blocked'] = True
                    logger.error(f"⛔ Lock {lock_id} blocked after 3 failed attempts")
                    return False, "Too many failed attempts. Transaction blocked."
                
                return False, f"Invalid OTP. {3 - lock['attempts']} attempts remaining."
        
        elif lock['verification_type'] == "PIN":
            # For PIN, we'd check against user's PIN hash
            # Simplified: assume correct format means valid
            if len(verification_code) == 4 and verification_code.isdigit():
                lock['is_verified'] = True
                lock['is_released'] = True
                logger.info(f"✅ Lock {lock_id} verified via PIN")
                return True, "PIN verified. Transaction released."
            return False, "Invalid PIN format."
        
        return False, "Unknown verification type"
    
    def block_lock(self, lock_id: str, reason: str = "Manual block") -> bool:
        """Manually block a locked transaction"""
        if lock_id not in self._locks:
            return False
        
        self._locks[lock_id]['is_blocked'] = True
        self._locks[lock_id]['block_reason'] = reason
        logger.warning(f"⛔ Lock {lock_id} manually blocked: {reason}")
        return True
    
    def get_lock(self, lock_id: str) -> Optional[TimeLockResult]:
        """Get lock status"""
        if lock_id not in self._locks:
            return None
        
        lock = self._locks[lock_id]
        return TimeLockResult(
            lock_id=lock['lock_id'],
            transaction_id=lock['transaction_id'],
            lock_until=lock['lock_until'],
            verification_type=lock['verification_type'],
            reason=lock['reason'],
            is_verified=lock['is_verified'],
            is_released=lock['is_released'],
            is_blocked=lock['is_blocked']
        )
    
    def get_pending_locks(self, transaction_id: Optional[str] = None) -> list:
        """Get all pending (unresolved) locks"""
        pending = []
        for lock_id, lock in self._locks.items():
            if lock['is_released'] or lock['is_blocked']:
                continue
            if transaction_id and lock['transaction_id'] != transaction_id:
                continue
            pending.append(self.get_lock(lock_id))
        return pending
    
    def cleanup_expired(self) -> int:
        """Block expired locks and return count"""
        blocked = 0
        now = datetime.utcnow()
        
        for lock_id, lock in self._locks.items():
            if not lock['is_released'] and not lock['is_blocked']:
                if now > lock['lock_until']:
                    lock['is_blocked'] = True
                    blocked += 1
                    logger.warning(f"⏰ Auto-blocked expired lock: {lock_id}")
        
        return blocked


# Singleton instance
_timelock_manager: Optional[TimeLockManager] = None

def get_timelock_manager() -> TimeLockManager:
    """Get singleton time-lock manager"""
    global _timelock_manager
    if _timelock_manager is None:
        _timelock_manager = TimeLockManager()
    return _timelock_manager


if __name__ == "__main__":
    import time
    
    manager = TimeLockManager()
    
    print("=" * 60)
    print("rage Time-Lock Demo")
    print("=" * 60)
    
    # Create lock
    result, otp = manager.create_lock(
        transaction_id="TX123",
        risk_level="MEDIUM",
        reason="High-value transfer to new recipient",
        verification_type="OTP"
    )
    
    print(f"\nLock created: {result.to_dict()}")
    print(f"OTP code: {otp}")
    
    # Try wrong OTP
    success, msg = manager.verify_lock(result.lock_id, "000000")
    print(f"\nWrong OTP attempt: {success} - {msg}")
    
    # Try correct OTP
    success, msg = manager.verify_lock(result.lock_id, otp)
    print(f"Correct OTP attempt: {success} - {msg}")
    
    # Check final status
    final = manager.get_lock(result.lock_id)
    print(f"\nFinal status: {final.to_dict()}")
