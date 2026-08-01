
import sys
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rage")

print("1. Testing FraudScorer...")
try:
    from ai.fraud_scorer import FraudScorer
    scorer = FraudScorer()
    print("   ✅ FraudScorer instantiated")
    
    tx_data = {
        'reference_id': "REF-TEST",
        'amount': 100.0,
        'receiver_upi_id': "bob@rage",
        'note': "test",
        'timestamp': datetime.utcnow().isoformat()
    }
    session_data = {'ip_address': '127.0.0.1', 'user_agent': 'test'}
    
    score = scorer.score_transaction(tx_data, session_data)
    print(f"   ✅ Scored: {score.total_score}")
except Exception as e:
    print(f"   ❌ FraudScorer failed: {e}")
    import traceback
    traceback.print_exc()

print("\n2. Testing ShadowManager...")
try:
    from shadow_layer import get_shadow_manager
    shadow_manager = get_shadow_manager()
    print("   ✅ ShadowManager instantiated")
    
    payload = shadow_manager.create_shadow("user123", "bob@rage", 100.0)
    print(f"   ✅ Shadow created: {payload['shadow_id']}")
except Exception as e:
    print(f"   ❌ ShadowManager failed: {e}")
    import traceback
    traceback.print_exc()
