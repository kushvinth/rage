"""
rage Feedback Trainer
=======================
Continuous learning system that improves fraud detection over time.

Features:
- Queues feedback from blocked/approved transactions
- Periodically retrains XGBoost model
- Persists training data to CSV
- Supports model versioning

Based on FortiFi's feedback_trainer.py with adaptations for rage.
"""

import os
import time
import json
import threading
import queue
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger("rage.ai.trainer")

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
FEEDBACK_DATA_PATH = os.path.join(MODEL_DIR, 'feedback_training.csv')
MIN_SAMPLES_FOR_RETRAIN = 50  # Minimum samples before retraining
RETRAIN_INTERVAL_SECONDS = 3600  # 1 hour

# Feature columns (must match train_models.py)
FEATURE_COLUMNS = [
    'amount_log',
    'amount_ratio_avg',
    'hour_sin',
    'hour_cos',
    'day_of_week',
    'tx_last_hour',
    'tx_today',
    'is_new_device',
    'is_emulator',
    'is_rooted',
    'is_vpn',
    'is_tor',
    'typing_speed',
    'session_duration',
    'is_new_recipient'
]


class FeedbackTrainer:
    """
    Continuous learning trainer for fraud detection.
    
    Collects feedback from transactions (blocked = fraud, approved = safe)
    and periodically retrains the model.
    """
    
    def __init__(self, auto_start: bool = True):
        self.feedback_queue = queue.Queue()
        self.feedback_history: List[Dict[str, Any]] = []
        self.last_retrain_time = datetime.min
        self.training_thread: Optional[threading.Thread] = None
        self.running = False
        self.model = None
        self.scaler = None
        
        os.makedirs(MODEL_DIR, exist_ok=True)
        
        if auto_start:
            self.start_background_trainer()
    
    def submit_feedback(
        self,
        transaction_id: str,
        features: Dict[str, float],
        is_fraud: bool,
        fraud_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Submit feedback for a transaction.
        
        Args:
            transaction_id: Unique transaction ID
            features: ML feature dict
            is_fraud: True if transaction was fraudulent
            fraud_type: Optional fraud type (e.g., 'blocked', 'mitm_attack')
            metadata: Optional additional metadata
        """
        feedback = {
            'transaction_id': transaction_id,
            'features': features,
            'is_fraud': int(is_fraud),
            'fraud_type': fraud_type,
            'metadata': metadata or {},
            'timestamp': datetime.utcnow().isoformat()
        }
        
        self.feedback_queue.put(feedback)
        logger.info(f"📝 Feedback queued for {transaction_id}: is_fraud={is_fraud}")
    
    def start_background_trainer(self):
        """Start background training thread."""
        if self.running:
            return
        
        self.running = True
        self.training_thread = threading.Thread(target=self._training_loop, daemon=True)
        self.training_thread.start()
        logger.info("🧠 Background trainer started")
    
    def stop_background_trainer(self):
        """Stop background training thread."""
        self.running = False
        if self.training_thread:
            self.training_thread.join(timeout=2)
        logger.info("🧠 Background trainer stopped")
    
    def _training_loop(self):
        """Background loop that processes feedback and retrains model."""
        while self.running:
            try:
                # Process feedback queue
                self._process_feedback_queue()
                
                # Check if retrain is needed
                seconds_since_retrain = (datetime.now() - self.last_retrain_time).total_seconds()
                if seconds_since_retrain >= RETRAIN_INTERVAL_SECONDS:
                    self._trigger_retrain()
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logger.error(f"Training loop error: {e}")
    
    def _process_feedback_queue(self):
        """Process all pending feedback and save to CSV."""
        feedbacks = []
        
        while not self.feedback_queue.empty():
            try:
                feedback = self.feedback_queue.get_nowait()
                feedbacks.append(feedback)
                self.feedback_history.append(feedback)
                self.feedback_queue.task_done()
            except queue.Empty:
                break
        
        if feedbacks:
            self._append_feedback_to_csv(feedbacks)
            logger.info(f"📝 Processed {len(feedbacks)} feedback entries")
    
    def _append_feedback_to_csv(self, feedbacks: List[Dict[str, Any]]):
        """Append feedback to CSV file."""
        try:
            import pandas as pd
            
            rows = []
            for fb in feedbacks:
                row = {
                    'transaction_id': fb['transaction_id'],
                    'timestamp': fb['timestamp'],
                    'is_fraud': fb['is_fraud'],
                    'fraud_type': fb.get('fraud_type', ''),
                }
                # Add feature columns
                for col in FEATURE_COLUMNS:
                    row[col] = fb['features'].get(col, 0)
                rows.append(row)
            
            df = pd.DataFrame(rows)
            
            if os.path.exists(FEEDBACK_DATA_PATH):
                df.to_csv(FEEDBACK_DATA_PATH, mode='a', header=False, index=False)
            else:
                df.to_csv(FEEDBACK_DATA_PATH, index=False)
            
            logger.info(f"📁 Saved {len(rows)} rows to {FEEDBACK_DATA_PATH}")
            
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
    
    def _trigger_retrain(self):
        """Trigger model retraining if we have enough data."""
        if not os.path.exists(FEEDBACK_DATA_PATH):
            logger.info("No feedback data yet, skipping retrain")
            return
        
        try:
            import pandas as pd
            
            df = pd.read_csv(FEEDBACK_DATA_PATH)
            
            if len(df) < MIN_SAMPLES_FOR_RETRAIN:
                logger.info(f"Only {len(df)} samples, need {MIN_SAMPLES_FOR_RETRAIN} for retrain")
                return
            
            logger.info(f"🔄 Retraining model on {len(df)} samples...")
            self._retrain_model(df)
            self.last_retrain_time = datetime.now()
            
        except Exception as e:
            logger.error(f"Retrain error: {e}")
    
    def _retrain_model(self, df):
        """Retrain XGBoost model on feedback data."""
        try:
            import numpy as np
            from sklearn.preprocessing import StandardScaler
            from xgboost import XGBClassifier
            import joblib
            
            X = df[FEATURE_COLUMNS].values
            y = df['is_fraud'].values
            
            # Scale features
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
            
            # Train XGBoost
            self.model = XGBClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                scale_pos_weight=len(y[y == 0]) / max(1, len(y[y == 1])),
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_scaled, y)
            
            # Save model with version
            version = datetime.now().strftime("%Y%m%d_%H%M%S")
            model_path = os.path.join(MODEL_DIR, f'fraud_xgboost_{version}.pkl')
            scaler_path = os.path.join(MODEL_DIR, f'feature_scaler_{version}.pkl')
            
            joblib.dump(self.model, model_path)
            joblib.dump(self.scaler, scaler_path)
            
            # Also update latest
            joblib.dump(self.model, os.path.join(MODEL_DIR, 'fraud_xgboost.pkl'))
            joblib.dump(self.scaler, os.path.join(MODEL_DIR, 'feature_scaler.pkl'))
            
            logger.info(f"✅ Model retrained and saved: {model_path}")
            
        except Exception as e:
            logger.error(f"Model training error: {e}")
    
    def manual_retrain(self):
        """Manually trigger retraining."""
        logger.info("🔄 Manual retrain triggered")
        self._process_feedback_queue()  # Process pending feedback first
        self._trigger_retrain()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trainer statistics."""
        pending = self.feedback_queue.qsize()
        processed = len(self.feedback_history)
        
        return {
            'pending_feedback': pending,
            'processed_feedback': processed,
            'last_retrain': self.last_retrain_time.isoformat() if self.last_retrain_time != datetime.min else None,
            'is_running': self.running,
            'feedback_data_exists': os.path.exists(FEEDBACK_DATA_PATH),
            'model_dir': MODEL_DIR
        }
    
    def get_feedback_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent feedback history."""
        return self.feedback_history[-limit:]


# Global trainer instance
_trainer: Optional[FeedbackTrainer] = None

def get_feedback_trainer() -> FeedbackTrainer:
    """Get or create the global feedback trainer."""
    global _trainer
    if _trainer is None:
        _trainer = FeedbackTrainer(auto_start=True)
    return _trainer


# Example usage
if __name__ == "__main__":
    import numpy as np
    
    trainer = FeedbackTrainer(auto_start=False)
    
    # Submit some feedback
    for i in range(10):
        features = {col: np.random.rand() for col in FEATURE_COLUMNS}
        trainer.submit_feedback(
            transaction_id=f"TX_TEST_{i}",
            features=features,
            is_fraud=(i % 3 == 0),  # Every 3rd is fraud
            fraud_type="test"
        )
    
    # Process feedback
    trainer._process_feedback_queue()
    
    print("\n📊 Trainer Stats:")
    print(json.dumps(trainer.get_stats(), indent=2))
