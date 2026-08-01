"""
rage Dynamic Spend Control
==============================
Adaptive spending limits based on real-time risk assessment.
Automatically adjusts thresholds when fraud is detected.
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger("rage.spend_control")


@dataclass
class SpendLimitStatus:
    """Current spend limit status for a user"""
    user_id: str
    base_limit: float
    current_limit: float
    risk_multiplier: float
    spent_today: float
    remaining: float
    adjustment_reason: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "base_limit": self.base_limit,
            "current_limit": self.current_limit,
            "risk_multiplier": self.risk_multiplier,
            "spent_today": self.spent_today,
            "remaining": self.remaining,
            "adjustment_reason": self.adjustment_reason
        }


class SpendControlManager:
    """
    Manages dynamic spending limits per user.
    
    Features:
    - Base daily limits
    - Risk-based adjustments (reduce limits when risk detected)
    - Automatic daily reset
    - Manual overrides for legitimate high-value needs
    """
    
    DEFAULT_LIMIT = 50000.0  # ₹50,000 default daily limit
    
    # Risk score to multiplier mapping
    RISK_MULTIPLIERS = {
        'SAFE': 1.0,      # Full limit
        'LOW': 0.8,       # 80% of limit
        'MEDIUM': 0.5,    # 50% of limit
        'HIGH': 0.2,      # 20% of limit
        'CRITICAL': 0.05  # 5% of limit (₹2,500 on default)
    }
    
    def __init__(self):
        self._limits: Dict[str, Dict] = {}
        
    def initialize_user(
        self,
        user_id: str,
        base_limit: float = DEFAULT_LIMIT
    ) -> SpendLimitStatus:
        """Initialize spend control for a user"""
        if user_id in self._limits:
            return self.get_status(user_id)
        
        self._limits[user_id] = {
            'base_limit': base_limit,
            'current_limit': base_limit,
            'risk_multiplier': 1.0,
            'spent_today': 0.0,
            'last_reset': datetime.utcnow().date(),
            'adjustment_reason': None
        }
        
        logger.info(f"💰 Initialized spend control for {user_id}: ₹{base_limit}")
        return self.get_status(user_id)
    
    def get_status(self, user_id: str) -> SpendLimitStatus:
        """Get current spend limit status"""
        if user_id not in self._limits:
            self.initialize_user(user_id)
        
        self._check_daily_reset(user_id)
        limit = self._limits[user_id]
        
        return SpendLimitStatus(
            user_id=user_id,
            base_limit=limit['base_limit'],
            current_limit=limit['current_limit'],
            risk_multiplier=limit['risk_multiplier'],
            spent_today=limit['spent_today'],
            remaining=max(0, limit['current_limit'] - limit['spent_today']),
            adjustment_reason=limit['adjustment_reason']
        )
    
    def can_spend(self, user_id: str, amount: float) -> tuple[bool, str]:
        """
        Check if a spend is allowed.
        
        Returns:
            Tuple of (allowed, reason)
        """
        status = self.get_status(user_id)
        
        if amount <= 0:
            return False, "Invalid amount"
        
        if amount > status.base_limit:
            return False, f"Amount ₹{amount} exceeds maximum single transaction limit of ₹{status.base_limit}"
        
        if amount > status.remaining:
            return False, f"Insufficient daily limit. Remaining: ₹{status.remaining:.2f}, Requested: ₹{amount}"
        
        return True, "Transaction allowed"
    
    def record_spend(self, user_id: str, amount: float) -> SpendLimitStatus:
        """Record a successful spend"""
        if user_id not in self._limits:
            self.initialize_user(user_id)
        
        self._check_daily_reset(user_id)
        self._limits[user_id]['spent_today'] += amount
        
        logger.info(f"📊 Recorded spend for {user_id}: ₹{amount} (Total today: ₹{self._limits[user_id]['spent_today']})")
        return self.get_status(user_id)
    
    def adjust_for_risk(
        self,
        user_id: str,
        risk_level: str,
        reason: str
    ) -> SpendLimitStatus:
        """
        Adjust spending limit based on detected risk.
        
        Args:
            user_id: User to adjust
            risk_level: SAFE, LOW, MEDIUM, HIGH, or CRITICAL
            reason: Why the adjustment is made
        """
        if user_id not in self._limits:
            self.initialize_user(user_id)
        
        multiplier = self.RISK_MULTIPLIERS.get(risk_level, 1.0)
        limit = self._limits[user_id]
        
        old_limit = limit['current_limit']
        limit['risk_multiplier'] = multiplier
        limit['current_limit'] = limit['base_limit'] * multiplier
        limit['adjustment_reason'] = reason
        
        if multiplier < 1.0:
            logger.warning(f"⚠️ Reduced limit for {user_id}: ₹{old_limit:.0f} → ₹{limit['current_limit']:.0f} ({reason})")
        else:
            logger.info(f"✅ Restored full limit for {user_id}: ₹{limit['current_limit']:.0f}")
        
        return self.get_status(user_id)
    
    def reset_to_default(self, user_id: str) -> SpendLimitStatus:
        """Reset user's limit to default (remove risk adjustments)"""
        return self.adjust_for_risk(user_id, 'SAFE', 'Manual reset to default')
    
    def temporary_increase(
        self,
        user_id: str,
        new_limit: float,
        reason: str
    ) -> SpendLimitStatus:
        """Temporarily increase limit (for verified legitimate needs)"""
        if user_id not in self._limits:
            self.initialize_user(user_id)
        
        limit = self._limits[user_id]
        old_limit = limit['current_limit']
        limit['current_limit'] = new_limit
        limit['adjustment_reason'] = f"Temporary increase: {reason}"
        
        logger.info(f"📈 Temporary limit increase for {user_id}: ₹{old_limit:.0f} → ₹{new_limit:.0f}")
        return self.get_status(user_id)
    
    def _check_daily_reset(self, user_id: str):
        """Reset daily spending if new day"""
        if user_id not in self._limits:
            return
        
        limit = self._limits[user_id]
        today = datetime.utcnow().date()
        
        if limit['last_reset'] < today:
            limit['spent_today'] = 0.0
            limit['last_reset'] = today
            logger.info(f"🔄 Daily reset for {user_id}")


# Singleton instance
_spend_manager: Optional[SpendControlManager] = None

def get_spend_manager() -> SpendControlManager:
    """Get singleton spend control manager"""
    global _spend_manager
    if _spend_manager is None:
        _spend_manager = SpendControlManager()
    return _spend_manager


if __name__ == "__main__":
    manager = SpendControlManager()
    
    print("=" * 60)
    print("rage Spend Control Demo")
    print("=" * 60)
    
    # Initialize user
    status = manager.initialize_user('user123', base_limit=50000)
    print(f"\nInitial status: {status.to_dict()}")
    
    # Normal spend
    can, reason = manager.can_spend('user123', 5000)
    print(f"\nCan spend ₹5000? {can} - {reason}")
    
    if can:
        manager.record_spend('user123', 5000)
    
    # Check status after spend
    status = manager.get_status('user123')
    print(f"After spend: Remaining ₹{status.remaining}")
    
    # Simulate risk detection
    status = manager.adjust_for_risk('user123', 'HIGH', 'Suspicious activity detected')
    print(f"\nAfter HIGH risk adjustment:")
    print(f"  Limit reduced to: ₹{status.current_limit}")
    print(f"  Remaining: ₹{status.remaining}")
    
    # Try to spend more
    can, reason = manager.can_spend('user123', 10000)
    print(f"\nCan spend ₹10000 now? {can} - {reason}")
    
    # Reset
    status = manager.reset_to_default('user123')
    print(f"\nAfter reset: ₹{status.current_limit} available")
