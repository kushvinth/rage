"""
rage Anomaly Detector
========================
Autoencoder-based anomaly detection for novel fraud patterns.
Uses reconstruction error to identify transactions that deviate from learned patterns.

For hackathon demo, uses a simplified numpy-based implementation.
Production would use TensorFlow/Keras autoencoders.
"""

import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger("rage.ai.anomaly")


@dataclass
class AnomalyResult:
    """Result of anomaly detection"""
    transaction_id: str
    is_anomaly: bool
    anomaly_score: float  # 0-1, higher is more anomalous
    reconstruction_error: float
    threshold: float
    features_used: List[str]
    explanation: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "transaction_id": self.transaction_id,
            "is_anomaly": self.is_anomaly,
            "anomaly_score": round(self.anomaly_score, 4),
            "reconstruction_error": round(self.reconstruction_error, 4),
            "threshold": round(self.threshold, 4),
            "features_used": self.features_used,
            "explanation": self.explanation
        }


class AnomalyDetector:
    """
    Simplified autoencoder-based anomaly detector.
    
    For demo purposes, uses statistical methods that mimic autoencoder behavior.
    In production, this would be replaced with a trained TensorFlow model.
    """
    
    # Feature names for transaction encoding
    FEATURES = [
        'amount_normalized',
        'hour_of_day',
        'day_of_week',
        'transaction_velocity',
        'device_trust_score',
        'location_risk',
        'recipient_familiarity'
    ]
    
    def __init__(self, threshold: float = 0.7):
        """
        Initialize detector with anomaly threshold.
        
        Args:
            threshold: MSE threshold above which transactions are flagged (0-1)
        """
        self.threshold = threshold
        self._learned_patterns: Dict[str, np.ndarray] = {}
        self._user_baselines: Dict[str, np.ndarray] = {}
        
    def learn_pattern(self, user_id: str, transactions: List[Dict[str, Any]]):
        """
        Learn normal transaction patterns for a user.
        
        Args:
            user_id: User identifier
            transactions: Historical transaction data
        """
        if not transactions:
            return
            
        features = [self._extract_features(tx) for tx in transactions]
        feature_matrix = np.array(features)
        
        # Store mean and std for each feature
        self._user_baselines[user_id] = {
            'mean': np.mean(feature_matrix, axis=0),
            'std': np.std(feature_matrix, axis=0) + 1e-6  # Avoid division by zero
        }
        
        logger.info(f"Learned patterns for user {user_id} from {len(transactions)} transactions")
    
    def detect_anomaly(
        self,
        transaction: Dict[str, Any],
        user_id: Optional[str] = None
    ) -> AnomalyResult:
        """
        Detect if a transaction is anomalous.
        
        Args:
            transaction: Transaction data
            user_id: Optional user ID for personalized detection
            
        Returns:
            AnomalyResult with detection details
        """
        tx_id = transaction.get('reference_id', str(hash(str(transaction))))
        features = self._extract_features(transaction)
        feature_vector = np.array(features)
        
        # Get baseline (user-specific or global)
        if user_id and user_id in self._user_baselines:
            baseline = self._user_baselines[user_id]
        else:
            # Global baseline (default normal distribution)
            baseline = {
                'mean': np.array([0.1, 12, 3, 2, 0.8, 0.2, 0.7]),
                'std': np.array([0.15, 6, 2, 3, 0.2, 0.3, 0.3])
            }
        
        # Calculate reconstruction error (normalized distance from baseline)
        z_scores = (feature_vector - baseline['mean']) / baseline['std']
        reconstruction_error = np.mean(z_scores ** 2)
        
        # Normalize to 0-1 range
        anomaly_score = min(1.0, reconstruction_error / 10)
        
        is_anomaly = anomaly_score > self.threshold
        
        # Generate explanation
        if is_anomaly:
            # Find which features deviated most
            deviations = abs(z_scores)
            top_deviations = np.argsort(deviations)[-3:][::-1]
            deviation_details = [
                f"{self.FEATURES[i]} (z={z_scores[i]:.2f})"
                for i in top_deviations
                if deviations[i] > 1.0
            ]
            
            if deviation_details:
                explanation = f"Anomaly detected: Unusual patterns in {', '.join(deviation_details)}"
            else:
                explanation = f"Anomaly detected: Combined pattern deviation exceeds threshold"
        else:
            explanation = "Transaction matches expected patterns"
        
        return AnomalyResult(
            transaction_id=tx_id,
            is_anomaly=is_anomaly,
            anomaly_score=anomaly_score,
            reconstruction_error=reconstruction_error,
            threshold=self.threshold,
            features_used=self.FEATURES,
            explanation=explanation
        )
    
    def _extract_features(self, transaction: Dict[str, Any]) -> List[float]:
        """
        Extract normalized features from transaction.
        
        Returns feature vector of length 7.
        """
        # Amount (normalized with log transform)
        amount = transaction.get('amount', 0)
        amount_normalized = np.log10(amount + 1) / 6  # Normalize to ~0-1
        
        # Time features
        timestamp = transaction.get('timestamp')
        if isinstance(timestamp, str):
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            except:
                dt = datetime.now()
        else:
            dt = datetime.now()
        
        hour_of_day = dt.hour / 24.0
        day_of_week = dt.weekday() / 7.0
        
        # Velocity (transactions per hour, normalized)
        velocity = transaction.get('transactions_last_hour', 1)
        velocity_normalized = min(1.0, velocity / 10)
        
        # Device trust (0-1)
        device_trust = 1.0 if transaction.get('device_known', True) else 0.3
        
        # Location risk (0-1, higher is riskier)
        location_risk = 0.2
        if transaction.get('is_foreign', False):
            location_risk = 0.8
        elif transaction.get('is_new_location', False):
            location_risk = 0.5
        
        # Recipient familiarity (0-1, higher is more familiar)
        recipient_familiarity = 0.7
        if transaction.get('is_new_recipient', False):
            recipient_familiarity = 0.2
        elif transaction.get('is_trusted_recipient', False):
            recipient_familiarity = 0.95
        
        return [
            amount_normalized,
            hour_of_day,
            day_of_week,
            velocity_normalized,
            device_trust,
            location_risk,
            recipient_familiarity
        ]
    
    def batch_detect(
        self,
        transactions: List[Dict[str, Any]],
        user_id: Optional[str] = None
    ) -> List[AnomalyResult]:
        """Detect anomalies in batch"""
        return [self.detect_anomaly(tx, user_id) for tx in transactions]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get detector statistics"""
        return {
            'threshold': self.threshold,
            'users_with_baselines': len(self._user_baselines),
            'features': self.FEATURES
        }


if __name__ == "__main__":
    import json
    
    detector = AnomalyDetector(threshold=0.5)
    
    # Learn from historical transactions
    historical = [
        {'amount': 200, 'timestamp': '2024-01-09T10:00:00'},
        {'amount': 350, 'timestamp': '2024-01-09T14:30:00'},
        {'amount': 150, 'timestamp': '2024-01-09T16:00:00'},
    ]
    detector.learn_pattern('user123', historical)
    
    # Test normal transaction
    normal_tx = {
        'reference_id': 'TX001',
        'amount': 250,
        'timestamp': '2024-01-09T11:00:00',
        'device_known': True,
        'is_trusted_recipient': True
    }
    result = detector.detect_anomaly(normal_tx, 'user123')
    print("Normal Transaction:")
    print(json.dumps(result.to_dict(), indent=2))
    
    # Test anomalous transaction
    anomaly_tx = {
        'reference_id': 'TX002',
        'amount': 50000,
        'timestamp': '2024-01-09T03:00:00',
        'device_known': False,
        'is_foreign': True,
        'is_new_recipient': True,
        'transactions_last_hour': 8
    }
    result = detector.detect_anomaly(anomaly_tx, 'user123')
    print("\n\nAnomalous Transaction:")
    print(json.dumps(result.to_dict(), indent=2))
