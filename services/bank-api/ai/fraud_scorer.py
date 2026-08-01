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
import os
import joblib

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
    TIMELOCK_THRESHOLD = 50
    BLOCK_THRESHOLD = 75
    
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        # Implementation of Singleton for Model Loading
        if cls._instance is None:
            cls._instance = super(FraudScorer, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, user_history: Optional[Dict] = None):
        """
        Initialize scorer. 
        Note: user_history here is valid only if used as instance.
        Ideally pass user_history to score_transaction.
        """
        if getattr(self, '_initialized', False):
            # If re-initializing, just update default history if provided
            if user_history:
                self.default_history = user_history
            return
            
        self.default_history = user_history or {}
        self.score_cache: Dict[str, FraudScore] = {}
        
        # ML Models (Loaded ONCE)
        self._xgb_model = None
        self._isolation_forest = None
        self._scaler = None
        self._ml_available = False
        
        self._load_ml_models()
        self._initialized = True
    
    def _load_ml_models(self):
        """Load trained ML models from disk."""
        try:
            model_dir = os.path.join(os.path.dirname(__file__), 'models')
            
            xgb_path = os.path.join(model_dir, 'fraud_xgboost.pkl')
            if_path = os.path.join(model_dir, 'anomaly_isolation_forest.pkl')
            scaler_path = os.path.join(model_dir, 'feature_scaler.pkl')
            
            if os.path.exists(xgb_path) and os.path.exists(if_path) and os.path.exists(scaler_path):
                self._xgb_model = joblib.load(xgb_path)
                self._isolation_forest = joblib.load(if_path)
                self._scaler = joblib.load(scaler_path)
                self._ml_available = True
                logger.info("🧠 [FraudScorer] ML models loaded successfully (XGBoost + IForest)")
            else:
                logger.warning("⚠️ [FraudScorer] ML models not found, using rule-based scoring only")
                self._ml_available = False
            
        except Exception as e:
            logger.warning(f"⚠️ [FraudScorer] Could not load ML models: {e}")
            self._ml_available = False
        
    def score_transaction(
        self,
        transaction: Dict[str, Any],
        session: Optional[Dict[str, Any]] = None,
        user_history: Optional[Dict[str, Any]] = None
    ) -> FraudScore:
        """
        Score a transaction for fraud risk.
        
        Args:
            transaction: Transaction data
            session: Session data
            user_history: Dynamic user history (overrides default/empty)
        """
        session = session or {}
        history = user_history or self.default_history
        tx_id = transaction.get('reference_id', str(hash(str(transaction))))
        
        factors: List[RiskFactor] = []
        
        # Evaluate each risk factor using the provided history
        factors.append(self._score_amount(transaction, history))
        factors.append(self._score_velocity(transaction, session, history))
        factors.append(self._score_geographic(transaction, session, history))
        factors.append(self._score_device(session, history))
        factors.append(self._score_behavior(session, history))
        factors.append(self._score_time_of_day(transaction, history))
        factors.append(self._score_recipient(transaction, history))
        factors.append(self._score_network(session, history))
        
        # Calculate rule-based total
        rule_score = sum(f.score * self.FEATURE_WEIGHTS.get(f.name, 0.1) for f in factors)
        rule_score = min(100, max(0, rule_score))
        
        logger.info(f"[FraudScorer] 📏 Rule-Based Score: {rule_score:.1f}")
        
        # ML Scoring
        ml_score = None
        if self._ml_available:
            try:
                logger.info("[FraudScorer] 🧠 Invoking ML Models...")
                ml_result = self._ml_based_score(transaction, session, history)
                ml_score = ml_result['combined_score'] * 100
                
                logger.info(f"   • XGBoost Probability: {ml_result['xgb_probability']*100:.1f}%")
                logger.info(f"   • Anomaly Score: {ml_result['anomaly_score']:.2f}")
                
                # Hybrid: 60% ML, 40% Rules
                total_score = 0.6 * ml_score + 0.4 * rule_score
                
                factors.append(RiskFactor(
                    name="ml_model",
                    score=ml_score,
                    weight=0.6,
                    reason=f"ML Confidence: {ml_result['xgb_probability']*100:.1f}%",
                    severity="HIGH" if ml_score > 75 else ("MEDIUM" if ml_score > 50 else "LOW")
                ))
                
                logger.info(f"[FraudScorer] 🏁 Hybrid Score: {total_score:.1f}")
            except Exception as e:
                logger.error(f"[FraudScorer] ❌ ML scoring failed: {e}", exc_info=True)
                total_score = rule_score
        else:
            logger.info(f"[FraudScorer] ⚠️ ML models unavailable. Using rule-based fallback. Score: {rule_score}")
            total_score = rule_score
        
        total_score = min(100, max(0, total_score))
        
        # Determination
        if total_score <= 30:
            category = "LOW"
            recommendation = "Auto-approve"
            should_block = False
            should_timelock = False
        elif total_score <= 70:
            category = "MEDIUM"
            recommendation = "Review required"
            should_block = False
            should_timelock = total_score >= self.TIMELOCK_THRESHOLD
        else:
            category = "HIGH"
            recommendation = "Block recommended"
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
        self.score_cache[tx_id] = result
        return result
    
    def _ml_based_score(self, transaction: Dict, session: Dict, history: Dict) -> Dict[str, Any]:
        """Run ML models with deep logging of inputs."""
        amount = transaction.get('amount', 0)
        avg_amount = history.get('avg_transaction', 500)
        hour = session.get('hour', datetime.now().hour)
        
        # Calculate features (MUST MATCH TRAINER)
        is_new_dev_bool = session.get('device_fingerprint', '') not in history.get('known_devices', [])
        is_new_rec_bool = transaction.get('receiver_upi_id', '') not in history.get('known_recipients', [])

        features = {
            'amount_log': np.log1p(amount),
            'amount_ratio_avg': amount / max(1, avg_amount),
            'hour_sin': np.sin(2 * np.pi * hour / 24),
            'hour_cos': np.cos(2 * np.pi * hour / 24),
            'day_of_week': session.get('day_of_week', datetime.now().weekday()),
            'tx_last_hour': session.get('transactions_last_hour', 0),
            'tx_today': session.get('transactions_today', 1),
            'is_new_device': int(is_new_dev_bool),
            'is_emulator': int(session.get('is_emulator', False)),
            'is_rooted': int(session.get('is_rooted', False)),
            'is_vpn': int(session.get('is_vpn', False)),
            'is_tor': int(session.get('is_tor', False)),
            'typing_speed': session.get('typing_speed', 1.0),
            'session_duration': session.get('session_duration_minutes', 5.0),
            'is_new_recipient': int(is_new_rec_bool)
        }
        
        logger.info(f"📊 [ML INPUTS] Amount: {amount} (Avg: {avg_amount}), NewDev: {is_new_dev_bool}, NewRec: {is_new_rec_bool}")
        
        feature_cols = [
            'amount_log', 'amount_ratio_avg', 'hour_sin', 'hour_cos', 'day_of_week',
            'tx_last_hour', 'tx_today', 'is_new_device', 'is_emulator', 'is_rooted',
            'is_vpn', 'is_tor', 'typing_speed', 'session_duration', 'is_new_recipient'
        ]
        
        X = np.array([[features[col] for col in feature_cols]])
        X_scaled = self._scaler.transform(X)
        
        xgb_prob = float(self._xgb_model.predict_proba(X_scaled)[0, 1])
        anomaly_score = float(-self._isolation_forest.decision_function(X_scaled)[0])
        is_anomaly = self._isolation_forest.predict(X_scaled)[0] == -1
        
        combined_score = 0.7 * xgb_prob + 0.3 * min(1.0, max(0.0, (anomaly_score + 0.5)))
        
        return {
            'xgb_probability': round(xgb_prob, 4),
            'anomaly_score': round(anomaly_score, 4),
            'is_anomaly': bool(is_anomaly),
            'combined_score': round(combined_score, 4)
        }
    
    # -------------------------------------------------------------------------
    # Rule Based Helpers using 'history'
    # -------------------------------------------------------------------------
    
    def _score_amount(self, transaction: Dict, history: Dict) -> RiskFactor:
        amount = transaction.get('amount', 0)
        avg_amount = history.get('avg_transaction', 500)
        max_amount = history.get('max_transaction', 5000)
        
        if amount <= avg_amount:
            score = 10
            reason = f"Normal amount (<= ₹{avg_amount})"
            severity = "LOW"
        elif amount <= max_amount:
            score = 40
            reason = f"Above average amount (Avg: ₹{avg_amount})"
            severity = "MEDIUM"
        else:
            score = 80
            reason = f"Unusual amount (> ₹{max_amount})"
            severity = "HIGH"
            
        return RiskFactor("amount", score, self.FEATURE_WEIGHTS['amount'], reason, severity)

    def _score_velocity(self, transaction: Dict, session: Dict, history: Dict) -> RiskFactor:
        recent = session.get('transactions_last_hour', 0)
        if recent > 5:
            return RiskFactor("velocity", 90, 0.15, f"High velocity: {recent}/hr", "HIGH")
        return RiskFactor("velocity", 10, 0.15, "Normal velocity", "LOW")

    def _score_geographic(self, transaction: Dict, session: Dict, history: Dict) -> RiskFactor:
        current_loc = session.get('location', 'Unknown')
        usual = history.get('usual_locations', ['India'])
        if current_loc not in usual and current_loc != 'Unknown':
             return RiskFactor("geographic", 60, 0.15, f"Unusual location: {current_loc}", "MEDIUM")
        return RiskFactor("geographic", 10, 0.15, "Location matched", "LOW")

    def _score_device(self, session: Dict, history: Dict) -> RiskFactor:
        device = session.get('device_fingerprint', '')
        known = history.get('known_devices', [])
        if device in known:
            return RiskFactor("device", 5, 0.12, "Known device", "LOW")
        return RiskFactor("device", 55, 0.12, "New device detected", "MEDIUM")

    def _score_behavior(self, session: Dict, history: Dict) -> RiskFactor:
        return RiskFactor("behavior", 10, 0.12, "Normal behavior", "LOW")

    def _score_time_of_day(self, transaction: Dict, history: Dict) -> RiskFactor:
        return RiskFactor("time_of_day", 5, 0.08, "Normal time", "LOW")

    def _score_recipient(self, transaction: Dict, history: Dict) -> RiskFactor:
        rec = transaction.get('receiver_upi_id', '')
        known = history.get('known_recipients', [])
        if rec in known:
            return RiskFactor("recipient", 5, 0.1, "Known recipient", "LOW")
        return RiskFactor("recipient", 45, 0.1, "New recipient", "MEDIUM")

    def _score_network(self, session: Dict, history: Dict) -> RiskFactor:
        return RiskFactor("network", 35, 0.08, "Neutral IP", "LOW")

    def get_blocking_reason(self, score: FraudScore) -> str:
        if not score.should_block: return "Safe"
        return f"Blocked due to High Risk Score: {score.total_score}"

def score_transaction(transaction: Dict, session: Dict = None, user_history: Dict = None) -> FraudScore:
    """Convenience wrapper"""
    return FraudScorer().score_transaction(transaction, session, user_history)
