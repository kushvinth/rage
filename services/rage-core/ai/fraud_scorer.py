"""
rage Fraud Scorer
====================
Real-time fraud risk evaluation per transaction with detailed explanations.
Generates a score (0-100) with categorization and reasoning for each factor.

Score Categories:
- LOW (0-30): Auto-approve
- MEDIUM (31-70): Review required
- HIGH (71-100): Enhanced verification or block

Adapted from FortiFi with enhanced explanation capabilities.
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
import logging
import json

logger = logging.getLogger("rage.ai.scorer")


@dataclass
class RiskFactor:
    """Individual risk factor with score and explanation"""
    name: str
    score: float  # 0-100 contribution
    weight: float  # Weight in final score
    reason: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL


@dataclass
class FraudScore:
    """Complete fraud scoring result with explanations"""
    transaction_id: str
    total_score: float  # 0-100
    category: str  # LOW, MEDIUM, HIGH
    factors: List[RiskFactor] = field(default_factory=list)
    recommendation: str = ""
    should_block: bool = False
    should_timelock: bool = False
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "transaction_id": self.transaction_id,
            "total_score": round(self.total_score, 2),
            "category": self.category,
            "factors": [
                {
                    "name": f.name,
                    "score": round(f.score, 2),
                    "weight": f.weight,
                    "reason": f.reason,
                    "severity": f.severity
                }
                for f in self.factors
            ],
            "recommendation": self.recommendation,
            "should_block": self.should_block,
            "should_timelock": self.should_timelock,
            "timestamp": self.timestamp.isoformat()
        }


class FraudScorer:
    """
    Real-time fraud scoring engine with weighted feature aggregation.
    
    Features evaluated:
    - Amount anomaly (unusual transaction size)
    - Velocity (transaction frequency)
    - Geographic anomaly (location mismatch)
    - Device trust (known vs unknown devices)
    - Behavioral anomaly (typing patterns, session behavior)
    - Time-of-day risk (unusual hours)
    - Recipient risk (new or flagged recipients)
    - Network analysis (IP reputation)
    """
    
    # Feature weights (must sum to 1.0)
    FEATURE_WEIGHTS = {
        'amount': 0.20,
        'velocity': 0.15,
        'geographic': 0.15,
        'device': 0.12,
        'behavior': 0.12,
        'time_of_day': 0.08,
        'recipient': 0.10,
        'network': 0.08
    }
    
    # Thresholds
    TIMELOCK_THRESHOLD = 50  # Score above this triggers time-lock
    BLOCK_THRESHOLD = 75    # Score above this blocks transaction
    
    def __init__(self, user_history: Optional[Dict] = None):
        """
        Initialize scorer with optional user history for personalization.
        
        Args:
            user_history: Dict containing user's historical transaction patterns
        """
        self.user_history = user_history or {}
        self.score_cache: Dict[str, FraudScore] = {}
        
        # ML Models (loaded lazily)
        self._xgb_model = None
        self._isolation_forest = None
        self._scaler = None
        self._models_loaded = False
        self._ml_available = False
        
        # Try to load ML models
        self._load_ml_models()
    
    def _load_ml_models(self):
        """Load trained ML models from disk."""
        import os
        try:
            import joblib
            
            model_dir = os.path.join(os.path.dirname(__file__), 'models')
            
            xgb_path = os.path.join(model_dir, 'fraud_xgboost.pkl')
            if_path = os.path.join(model_dir, 'anomaly_isolation_forest.pkl')
            scaler_path = os.path.join(model_dir, 'feature_scaler.pkl')
            
            if os.path.exists(xgb_path) and os.path.exists(if_path) and os.path.exists(scaler_path):
                self._xgb_model = joblib.load(xgb_path)
                self._isolation_forest = joblib.load(if_path)
                self._scaler = joblib.load(scaler_path)
                self._ml_available = True
                logger.info("🧠 ML models loaded successfully")
            else:
                logger.warning("⚠️ ML models not found, using rule-based scoring only")
                self._ml_available = False
            
            self._models_loaded = True
        except Exception as e:
            logger.warning(f"⚠️ Could not load ML models: {e}")
            self._ml_available = False
            self._models_loaded = True
        
    def score_transaction(
        self,
        transaction: Dict[str, Any],
        session: Optional[Dict[str, Any]] = None
    ) -> FraudScore:
        """
        Score a transaction for fraud risk.
        
        Args:
            transaction: Transaction data including amount, receiver, etc.
            session: Optional session data (device, IP, behavior metrics)
            
        Returns:
            FraudScore with detailed breakdown
        """
        session = session or {}
        tx_id = transaction.get('reference_id', str(hash(str(transaction))))
        
        factors: List[RiskFactor] = []
        
        # Evaluate each risk factor
        factors.append(self._score_amount(transaction))
        factors.append(self._score_velocity(transaction, session))
        factors.append(self._score_geographic(transaction, session))
        factors.append(self._score_device(session))
        factors.append(self._score_behavior(session))
        factors.append(self._score_time_of_day(transaction))
        factors.append(self._score_recipient(transaction))
        factors.append(self._score_network(session))
        
        # Calculate weighted rule-based total
        rule_score = sum(
            f.score * self.FEATURE_WEIGHTS.get(f.name, 0.1)
            for f in factors
        )
        
        # Normalize to 0-100
        rule_score = min(100, max(0, rule_score))
        
        logger.info(f"[FraudScorer] 📏 Rule-Based Score: {rule_score:.1f}")
        for f in factors:
            logger.info(f"   • {f.name.upper()}: {f.score:.0f} (Weight: {f.weight}) -> {f.reason}")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # HYBRID SCORING: Combine Rule-based + ML
        # ═══════════════════════════════════════════════════════════════════════════════
        ml_score = None
        if self._ml_available:
            try:
                logger.info("[FraudScorer] 🧠 Invoking ML Models (XGBoost + Isolation Forest)...")
                ml_result = self._ml_based_score(transaction, session)
                ml_score = ml_result['combined_score'] * 100  # Convert to 0-100
                
                logger.info(f"   • XGBoost Probability: {ml_result['xgb_probability']*100:.1f}%")
                logger.info(f"   • Anomaly Score: {ml_result['anomaly_score']:.2f}")
                
                # Hybrid: 60% ML, 40% Rules
                total_score = 0.6 * ml_score + 0.4 * rule_score
                
                # Add ML factor to explanation
                factors.append(RiskFactor(
                    name="ml_model",
                    score=ml_score,
                    weight=0.6,
                    reason=f"XGBoost: {ml_result['xgb_probability']*100:.1f}%, Anomaly: {ml_result['anomaly_score']:.2f}",
                    severity="HIGH" if ml_score > 75 else ("MEDIUM" if ml_score > 50 else "LOW")
                ))
                
                logger.info(f"[FraudScorer] 🏁 Final Hybrid Score: {total_score:.1f} (ML: {ml_score:.1f} * 0.6 + Rules: {rule_score:.1f} * 0.4)")
            except Exception as e:
                logger.warning(f"[FraudScorer] ⚠️ ML scoring failed, falling back to rules: {e}")
                total_score = rule_score
        else:
            logger.info("[FraudScorer] ⚠️ ML models not available, using Rule-Based Score only")
            total_score = rule_score
        
        total_score = min(100, max(0, total_score))
        
        # Determine category
        if total_score <= 30:
            category = "LOW"
            recommendation = "Auto-approve: Transaction appears safe."
            should_block = False
            should_timelock = False
        elif total_score <= 70:
            category = "MEDIUM"
            recommendation = "Review required: Some risk factors detected. Consider time-lock."
            should_block = False
            should_timelock = total_score >= self.TIMELOCK_THRESHOLD
        else:
            category = "HIGH"
            high_factors = [f for f in factors if f.severity in ('HIGH', 'CRITICAL')]
            factor_names = ", ".join(f.name for f in high_factors[:3])
            recommendation = f"Block recommended: High risk detected. Primary concerns: {factor_names}."
            should_block = True
            should_timelock = True
        
        result = FraudScore(
            transaction_id=tx_id,
            total_score=total_score,
            category=category,
            factors=factors,
            recommendation=recommendation,
            should_block=should_block,
            should_timelock=should_timelock
        )
        
        # Cache result
        self.score_cache[tx_id] = result
        
        logger.info(f"Scored transaction {tx_id}: {total_score:.1f} ({category})")
        return result
    
    def _ml_based_score(self, transaction: Dict, session: Dict) -> Dict[str, Any]:
        """
        Run ML models (XGBoost + Isolation Forest) on transaction.
        
        Returns dict with xgb_probability, anomaly_score, is_anomaly, combined_score
        """
        if not self._ml_available:
            raise ValueError("ML models not available")
        
        # Extract features matching training data format
        amount = transaction.get('amount', 0)
        avg_amount = self.user_history.get('avg_transaction', 500)
        hour = session.get('hour', datetime.now().hour)
        
        features = {
            'amount_log': np.log1p(amount),
            'amount_ratio_avg': amount / max(1, avg_amount),
            'hour_sin': np.sin(2 * np.pi * hour / 24),
            'hour_cos': np.cos(2 * np.pi * hour / 24),
            'day_of_week': session.get('day_of_week', datetime.now().weekday()),
            'tx_last_hour': session.get('transactions_last_hour', 0),
            'tx_today': session.get('transactions_today', 1),
            'is_new_device': int(session.get('device_fingerprint', '') not in self.user_history.get('known_devices', [])),
            'is_emulator': int(session.get('is_emulator', False)),
            'is_rooted': int(session.get('is_rooted', False)),
            'is_vpn': int(session.get('is_vpn', False)),
            'is_tor': int(session.get('is_tor', False)),
            'typing_speed': session.get('typing_speed', 1.0),
            'session_duration': session.get('session_duration_minutes', 5.0),
            'is_new_recipient': int(transaction.get('receiver_upi_id', '') not in self.user_history.get('known_recipients', []))
        }
        
        # Create feature vector in correct order
        feature_cols = [
            'amount_log', 'amount_ratio_avg', 'hour_sin', 'hour_cos', 'day_of_week',
            'tx_last_hour', 'tx_today', 'is_new_device', 'is_emulator', 'is_rooted',
            'is_vpn', 'is_tor', 'typing_speed', 'session_duration', 'is_new_recipient'
        ]
        
        X = np.array([[features[col] for col in feature_cols]])
        X_scaled = self._scaler.transform(X)
        
        # XGBoost prediction
        xgb_prob = float(self._xgb_model.predict_proba(X_scaled)[0, 1])
        
        # Isolation Forest anomaly score
        anomaly_score = float(-self._isolation_forest.decision_function(X_scaled)[0])
        is_anomaly = self._isolation_forest.predict(X_scaled)[0] == -1
        
        # Combined score (weighted average)
        combined_score = 0.7 * xgb_prob + 0.3 * min(1.0, max(0.0, (anomaly_score + 0.5)))
        
        return {
            'xgb_probability': round(xgb_prob, 4),
            'anomaly_score': round(anomaly_score, 4),
            'is_anomaly': bool(is_anomaly),
            'combined_score': round(combined_score, 4)
        }
    
    def _score_amount(self, transaction: Dict) -> RiskFactor:
        """Score based on transaction amount anomaly"""
        amount = transaction.get('amount', 0)
        
        # Get user's typical transaction range
        avg_amount = self.user_history.get('avg_transaction', 500)
        max_amount = self.user_history.get('max_transaction', 5000)
        
        # Calculate deviation
        if amount <= avg_amount:
            score = 10
            reason = f"Amount ₹{amount} is within normal range (avg: ₹{avg_amount})"
            severity = "LOW"
        elif amount <= max_amount:
            ratio = amount / avg_amount
            score = min(50, 10 + (ratio - 1) * 15)
            reason = f"Amount ₹{amount} is {ratio:.1f}x your average (₹{avg_amount})"
            severity = "MEDIUM"
        elif amount <= max_amount * 2:
            score = 70
            reason = f"Amount ₹{amount} exceeds your typical maximum (₹{max_amount})"
            severity = "HIGH"
        else:
            score = 95
            reason = f"Amount ₹{amount} is significantly unusual - {amount/max_amount:.1f}x your max"
            severity = "CRITICAL"
        
        return RiskFactor(
            name="amount",
            score=score,
            weight=self.FEATURE_WEIGHTS['amount'],
            reason=reason,
            severity=severity
        )
    
    def _score_velocity(self, transaction: Dict, session: Dict) -> RiskFactor:
        """Score based on transaction frequency"""
        recent_tx_count = session.get('transactions_last_hour', 0)
        daily_tx_count = session.get('transactions_today', 0)
        
        if recent_tx_count <= 2 and daily_tx_count <= 5:
            score = 10
            reason = f"Normal transaction frequency ({recent_tx_count} in last hour)"
            severity = "LOW"
        elif recent_tx_count <= 5:
            score = 40
            reason = f"Elevated activity: {recent_tx_count} transactions in last hour"
            severity = "MEDIUM"
        elif recent_tx_count <= 10:
            score = 75
            reason = f"High velocity: {recent_tx_count} transactions in last hour - unusual pattern"
            severity = "HIGH"
        else:
            score = 95
            reason = f"Suspicious velocity: {recent_tx_count} rapid transactions detected"
            severity = "CRITICAL"
        
        return RiskFactor(
            name="velocity",
            score=score,
            weight=self.FEATURE_WEIGHTS['velocity'],
            reason=reason,
            severity=severity
        )
    
    def _score_geographic(self, transaction: Dict, session: Dict) -> RiskFactor:
        """Score based on geographic anomalies"""
        current_location = session.get('location', 'Unknown')
        usual_locations = self.user_history.get('usual_locations', ['India'])
        last_location = session.get('last_transaction_location', current_location)
        time_since_last = session.get('minutes_since_last_tx', 60)
        
        # Check for impossible travel
        if current_location != last_location and time_since_last < 30:
            # Potential location spoofing or compromised session
            score = 90
            reason = f"Impossible travel: Location changed from {last_location} to {current_location} in {time_since_last} minutes"
            severity = "CRITICAL"
        elif current_location not in usual_locations and current_location != 'Unknown':
            score = 60
            reason = f"Unusual location: Transaction from {current_location}, typically from {', '.join(usual_locations)}"
            severity = "MEDIUM"
        else:
            score = 10
            reason = f"Location {current_location} matches usual patterns"
            severity = "LOW"
        
        return RiskFactor(
            name="geographic",
            score=score,
            weight=self.FEATURE_WEIGHTS['geographic'],
            reason=reason,
            severity=severity
        )
    
    def _score_device(self, session: Dict) -> RiskFactor:
        """Score based on device trust level"""
        device_id = session.get('device_fingerprint', 'unknown')
        known_devices = self.user_history.get('known_devices', [])
        device_age_days = session.get('device_age_days', 0)
        is_emulator = session.get('is_emulator', False)
        is_rooted = session.get('is_rooted', False)
        
        if is_emulator:
            score = 95
            reason = "Transaction from emulator detected - high fraud risk"
            severity = "CRITICAL"
        elif is_rooted:
            score = 75
            reason = "Rooted/jailbroken device detected - elevated security risk"
            severity = "HIGH"
        elif device_id in known_devices:
            score = 5
            reason = f"Trusted device (known for {device_age_days} days)"
            severity = "LOW"
        elif device_age_days >= 7:
            score = 25
            reason = f"Recently added device ({device_age_days} days old)"
            severity = "LOW"
        else:
            score = 55
            reason = "New/unknown device - first transaction from this device"
            severity = "MEDIUM"
        
        return RiskFactor(
            name="device",
            score=score,
            weight=self.FEATURE_WEIGHTS['device'],
            reason=reason,
            severity=severity
        )
    
    def _score_behavior(self, session: Dict) -> RiskFactor:
        """Score based on behavioral biometrics"""
        typing_speed = session.get('typing_speed', 1.0)  # Normalized
        swipe_pattern = session.get('swipe_pattern_match', 0.8)  # 0-1 match score
        session_duration = session.get('session_duration_minutes', 5)
        
        # Behavioral anomaly detection
        anomalies = []
        
        if typing_speed < 0.3 or typing_speed > 2.5:
            anomalies.append(f"unusual typing speed ({typing_speed:.1f}x normal)")
        
        if swipe_pattern < 0.5:
            anomalies.append(f"swipe pattern mismatch ({swipe_pattern*100:.0f}% match)")
        
        if session_duration < 0.5:
            anomalies.append("rushed session (< 30 seconds)")
        
        if len(anomalies) == 0:
            score = 10
            reason = "Behavioral patterns match user profile"
            severity = "LOW"
        elif len(anomalies) == 1:
            score = 40
            reason = f"Minor behavioral anomaly: {anomalies[0]}"
            severity = "MEDIUM"
        else:
            score = 80
            reason = f"Multiple behavioral anomalies: {', '.join(anomalies)}"
            severity = "HIGH"
        
        return RiskFactor(
            name="behavior",
            score=score,
            weight=self.FEATURE_WEIGHTS['behavior'],
            reason=reason,
            severity=severity
        )
    
    def _score_time_of_day(self, transaction: Dict) -> RiskFactor:
        """Score based on transaction timing"""
        timestamp = transaction.get('timestamp')
        if isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            except:
                timestamp = datetime.utcnow()
        elif timestamp is None:
            timestamp = datetime.utcnow()
        
        hour = timestamp.hour
        usual_hours = self.user_history.get('usual_hours', list(range(8, 23)))
        
        # Night hours (12 AM - 5 AM) are highest risk
        if 0 <= hour < 5:
            score = 60
            reason = f"Late night transaction at {hour}:00 - unusual timing"
            severity = "MEDIUM"
        elif hour not in usual_hours:
            score = 35
            reason = f"Transaction at {hour}:00 outside usual hours ({min(usual_hours)}:00-{max(usual_hours)}:00)"
            severity = "LOW"
        else:
            score = 5
            reason = f"Transaction at {hour}:00 within normal hours"
            severity = "LOW"
        
        return RiskFactor(
            name="time_of_day",
            score=score,
            weight=self.FEATURE_WEIGHTS['time_of_day'],
            reason=reason,
            severity=severity
        )
    
    def _score_recipient(self, transaction: Dict) -> RiskFactor:
        """Score based on recipient risk"""
        receiver_upi = transaction.get('receiver_upi_id', '')
        known_recipients = self.user_history.get('known_recipients', [])
        flagged_recipients = self.user_history.get('flagged_recipients', [])
        
        if receiver_upi in flagged_recipients:
            score = 100
            reason = f"Recipient {receiver_upi} is flagged for suspicious activity"
            severity = "CRITICAL"
        elif receiver_upi in known_recipients:
            score = 5
            reason = f"Trusted recipient: Previous transactions with {receiver_upi}"
            severity = "LOW"
        else:
            # New recipient
            score = 45
            reason = f"First transaction to {receiver_upi} - new recipient"
            severity = "MEDIUM"
        
        return RiskFactor(
            name="recipient",
            score=score,
            weight=self.FEATURE_WEIGHTS['recipient'],
            reason=reason,
            severity=severity
        )
    
    def _score_network(self, session: Dict) -> RiskFactor:
        """Score based on network/IP analysis"""
        ip_address = session.get('ip_address', '')
        is_vpn = session.get('is_vpn', False)
        is_tor = session.get('is_tor', False)
        ip_reputation = session.get('ip_reputation', 0.5)  # 0-1, higher is worse
        
        if is_tor:
            score = 95
            reason = "Transaction via TOR network - high anonymization risk"
            severity = "CRITICAL"
        elif is_vpn:
            score = 50
            reason = "VPN detected - location may be masked"
            severity = "MEDIUM"
        elif ip_reputation > 0.7:
            score = 75
            reason = f"IP {ip_address} has poor reputation score ({ip_reputation*100:.0f}%)"
            severity = "HIGH"
        elif ip_reputation > 0.4:
            score = 35
            reason = f"IP {ip_address} has moderate reputation"
            severity = "LOW"
        else:
            score = 10
            reason = f"Clean IP reputation"
            severity = "LOW"
        
        return RiskFactor(
            name="network",
            score=score,
            weight=self.FEATURE_WEIGHTS['network'],
            reason=reason,
            severity=severity
        )
    
    def get_blocking_reason(self, score: FraudScore) -> str:
        """Generate human-readable blocking reason"""
        if not score.should_block:
            return "Transaction not blocked"
        
        critical_factors = [f for f in score.factors if f.severity == 'CRITICAL']
        high_factors = [f for f in score.factors if f.severity == 'HIGH']
        
        reasons = []
        for f in (critical_factors + high_factors)[:3]:
            reasons.append(f"• {f.name.upper()}: {f.reason}")
        
        return f"""
🚨 TRANSACTION BLOCKED (Risk Score: {score.total_score:.0f}/100)

Category: {score.category} RISK

Primary Concerns:
{chr(10).join(reasons)}

Recommendation: {score.recommendation}
"""


# Convenience function for quick scoring
def score_transaction(transaction: Dict, session: Dict = None, user_history: Dict = None) -> FraudScore:
    """Quick scoring function without instantiating FraudScorer"""
    scorer = FraudScorer(user_history=user_history)
    return scorer.score_transaction(transaction, session)


if __name__ == "__main__":
    # Demo scoring
    scorer = FraudScorer(user_history={
        'avg_transaction': 500,
        'max_transaction': 5000,
        'known_recipients': ['bob@upi', 'alice@upi'],
        'known_devices': ['device123'],
        'usual_locations': ['Mumbai', 'Delhi']
    })
    
    # Normal transaction
    normal_tx = {
        'reference_id': 'TX001',
        'amount': 250,
        'receiver_upi_id': 'bob@upi',
        'timestamp': datetime.now().isoformat()
    }
    normal_session = {
        'device_fingerprint': 'device123',
        'location': 'Mumbai',
        'ip_address': '192.168.1.1'
    }
    
    result = scorer.score_transaction(normal_tx, normal_session)
    print("Normal Transaction Score:")
    print(json.dumps(result.to_dict(), indent=2))
    
    # Suspicious transaction
    sus_tx = {
        'reference_id': 'TX002',
        'amount': 25000,
        'receiver_upi_id': 'unknown@upi',
        'timestamp': '2024-01-09T03:30:00'
    }
    sus_session = {
        'device_fingerprint': 'new_device',
        'location': 'Nigeria',
        'is_vpn': True,
        'transactions_last_hour': 8,
        'typing_speed': 0.2
    }
    
    result = scorer.score_transaction(sus_tx, sus_session)
    print("\n\nSuspicious Transaction Score:")
    print(json.dumps(result.to_dict(), indent=2))
    print("\n" + scorer.get_blocking_reason(result))
