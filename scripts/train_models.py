"""
rage ML Trainer
=================
Trains and manages XGBoost + Isolation Forest models for fraud detection.

Usage:
    python train_models.py --data ./data --output ./models
"""

import os
import sys
import json
import joblib
import argparse
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Tuple

# ═══════════════════════════════════════════════════════════════════════════════
# INSTALL DEPENDENCIES
# ═══════════════════════════════════════════════════════════════════════════════

def ensure_dependencies():
    """Install required ML packages if not present."""
    deps = ['pandas', 'scikit-learn', 'xgboost']
    for dep in deps:
        try:
            __import__(dep.replace('-', '_'))
        except ImportError:
            print(f"Installing {dep}...")
            os.system(f"pip install {dep}")

ensure_dependencies()

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE COLUMNS
# ═══════════════════════════════════════════════════════════════════════════════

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

LABEL_COLUMN = 'is_fraud'

# ═══════════════════════════════════════════════════════════════════════════════
# TRAINER CLASS
# ═══════════════════════════════════════════════════════════════════════════════

class FraudModelTrainer:
    """Trains and evaluates fraud detection models."""
    
    def __init__(self, model_dir: str = './models'):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        
        self.xgb_model = None
        self.isolation_forest = None
        self.scaler = None
        self.training_history = []
    
    def load_data(self, data_path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Load ML features from CSV or JSON."""
        if os.path.exists(os.path.join(data_path, 'ml_features.csv')):
            df = pd.read_csv(os.path.join(data_path, 'ml_features.csv'))
        elif os.path.exists(os.path.join(data_path, 'ml_features.json')):
            with open(os.path.join(data_path, 'ml_features.json')) as f:
                df = pd.DataFrame(json.load(f))
        else:
            raise FileNotFoundError(f"No ml_features file found in {data_path}")
        
        print(f"📊 Loaded {len(df)} samples")
        print(f"   Features: {len(FEATURE_COLUMNS)}")
        print(f"   Fraud ratio: {df[LABEL_COLUMN].mean()*100:.2f}%")
        
        return df
    
    def preprocess(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Preprocess and split data."""
        X = df[FEATURE_COLUMNS].values
        y = df[LABEL_COLUMN].values
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train/test split
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"   Train: {len(X_train)} samples")
        print(f"   Test: {len(X_test)} samples")
        
        return X_train, X_test, y_train, y_test
    
    def train_xgboost(self, X_train: np.ndarray, y_train: np.ndarray) -> XGBClassifier:
        """Train XGBoost classifier for supervised fraud detection."""
        print("\n🌲 Training XGBoost Classifier...")
        
        self.xgb_model = XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            scale_pos_weight=len(y_train[y_train==0]) / max(1, len(y_train[y_train==1])),  # Handle imbalance
            random_state=42,
            n_jobs=-1,
            eval_metric='auc'
        )
        
        self.xgb_model.fit(X_train, y_train)
        print("   ✅ XGBoost trained")
        
        return self.xgb_model
    
    def train_isolation_forest(self, X_train: np.ndarray, y_train: np.ndarray) -> IsolationForest:
        """Train Isolation Forest for unsupervised anomaly detection."""
        print("\n🌳 Training Isolation Forest...")
        
        # Train only on normal transactions to learn "normal" behavior
        X_normal = X_train[y_train == 0]
        
        self.isolation_forest = IsolationForest(
            n_estimators=150,
            contamination=0.03,  # Expected fraud ratio
            random_state=42,
            n_jobs=-1
        )
        
        self.isolation_forest.fit(X_normal)
        print(f"   ✅ Isolation Forest trained on {len(X_normal)} normal samples")
        
        return self.isolation_forest
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        """Evaluate both models."""
        print("\n📈 Evaluating Models...")
        
        results = {}
        
        # XGBoost evaluation
        if self.xgb_model:
            y_pred_xgb = self.xgb_model.predict(X_test)
            y_prob_xgb = self.xgb_model.predict_proba(X_test)[:, 1]
            
            results['xgboost'] = {
                'auc_roc': roc_auc_score(y_test, y_prob_xgb),
                'classification_report': classification_report(y_test, y_pred_xgb, output_dict=True),
                'confusion_matrix': confusion_matrix(y_test, y_pred_xgb).tolist()
            }
            
            print(f"\n   XGBoost AUC-ROC: {results['xgboost']['auc_roc']:.4f}")
            print(classification_report(y_test, y_pred_xgb, target_names=['Normal', 'Fraud']))
        
        # Isolation Forest evaluation
        if self.isolation_forest:
            # IsolationForest: -1 = anomaly, 1 = normal
            y_pred_if = self.isolation_forest.predict(X_test)
            y_pred_if_binary = (y_pred_if == -1).astype(int)  # Convert to 0/1
            
            # Decision function gives anomaly score
            y_score_if = -self.isolation_forest.decision_function(X_test)  # Negate so higher = more anomalous
            
            results['isolation_forest'] = {
                'auc_roc': roc_auc_score(y_test, y_score_if),
                'classification_report': classification_report(y_test, y_pred_if_binary, output_dict=True),
                'confusion_matrix': confusion_matrix(y_test, y_pred_if_binary).tolist()
            }
            
            print(f"\n   Isolation Forest AUC-ROC: {results['isolation_forest']['auc_roc']:.4f}")
            print(classification_report(y_test, y_pred_if_binary, target_names=['Normal', 'Fraud']))
        
        return results
    
    def save_models(self):
        """Save trained models to disk."""
        print("\n💾 Saving models...")
        
        if self.xgb_model:
            joblib.dump(self.xgb_model, os.path.join(self.model_dir, 'fraud_xgboost.pkl'))
            print(f"   ✅ XGBoost: {self.model_dir}/fraud_xgboost.pkl")
        
        if self.isolation_forest:
            joblib.dump(self.isolation_forest, os.path.join(self.model_dir, 'anomaly_isolation_forest.pkl'))
            print(f"   ✅ Isolation Forest: {self.model_dir}/anomaly_isolation_forest.pkl")
        
        if self.scaler:
            joblib.dump(self.scaler, os.path.join(self.model_dir, 'feature_scaler.pkl'))
            print(f"   ✅ Scaler: {self.model_dir}/feature_scaler.pkl")
        
        # Save feature columns for inference
        with open(os.path.join(self.model_dir, 'feature_columns.json'), 'w') as f:
            json.dump(FEATURE_COLUMNS, f)
        print(f"   ✅ Feature columns: {self.model_dir}/feature_columns.json")
    
    def load_models(self):
        """Load models from disk."""
        print("📂 Loading models...")
        
        xgb_path = os.path.join(self.model_dir, 'fraud_xgboost.pkl')
        if os.path.exists(xgb_path):
            self.xgb_model = joblib.load(xgb_path)
            print(f"   ✅ XGBoost loaded")
        
        if_path = os.path.join(self.model_dir, 'anomaly_isolation_forest.pkl')
        if os.path.exists(if_path):
            self.isolation_forest = joblib.load(if_path)
            print(f"   ✅ Isolation Forest loaded")
        
        scaler_path = os.path.join(self.model_dir, 'feature_scaler.pkl')
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
            print(f"   ✅ Scaler loaded")
    
    def predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Predict fraud probability for a single transaction."""
        if not self.xgb_model or not self.isolation_forest or not self.scaler:
            raise ValueError("Models not loaded. Call load_models() first.")
        
        # Extract features in correct order
        X = np.array([[features.get(col, 0) for col in FEATURE_COLUMNS]])
        X_scaled = self.scaler.transform(X)
        
        # XGBoost prediction
        xgb_prob = float(self.xgb_model.predict_proba(X_scaled)[0, 1])
        
        # Isolation Forest anomaly score
        anomaly_score = float(-self.isolation_forest.decision_function(X_scaled)[0])
        is_anomaly = self.isolation_forest.predict(X_scaled)[0] == -1
        
        # Combined score (weighted average)
        combined_score = 0.7 * xgb_prob + 0.3 * min(1.0, max(0.0, (anomaly_score + 0.5)))
        
        return {
            'xgb_probability': round(xgb_prob, 4),
            'anomaly_score': round(anomaly_score, 4),
            'is_anomaly': bool(is_anomaly),
            'combined_score': round(combined_score, 4),
            'is_fraud': combined_score > 0.5
        }

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="rage ML Model Trainer")
    parser.add_argument('--data', type=str, default='./data', help='Data directory')
    parser.add_argument('--output', type=str, default='./models', help='Model output directory')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🧠 rage ML Model Trainer")
    print("=" * 60)
    
    trainer = FraudModelTrainer(model_dir=args.output)
    
    # Load data
    df = trainer.load_data(args.data)
    
    # Preprocess
    X_train, X_test, y_train, y_test = trainer.preprocess(df)
    
    # Train models
    trainer.train_xgboost(X_train, y_train)
    trainer.train_isolation_forest(X_train, y_train)
    
    # Evaluate
    results = trainer.evaluate(X_test, y_test)
    
    # Save
    trainer.save_models()
    
    # Save evaluation results
    with open(os.path.join(args.output, 'evaluation_results.json'), 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n📊 Evaluation results: {args.output}/evaluation_results.json")
    
    print("\n" + "=" * 60)
    print("✅ Training complete!")
    print("=" * 60)
    
    # Test prediction
    print("\n🔬 Testing prediction on sample...")
    sample = {
        'amount_log': 5.5,
        'amount_ratio_avg': 1.2,
        'hour_sin': 0.5,
        'hour_cos': 0.86,
        'day_of_week': 2,
        'tx_last_hour': 1,
        'tx_today': 3,
        'is_new_device': 0,
        'is_emulator': 0,
        'is_rooted': 0,
        'is_vpn': 0,
        'is_tor': 0,
        'typing_speed': 1.0,
        'session_duration': 5.0,
        'is_new_recipient': 0
    }
    
    prediction = trainer.predict(sample)
    print(f"   Prediction: {json.dumps(prediction, indent=2)}")

if __name__ == "__main__":
    main()
