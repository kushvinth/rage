#!/usr/bin/env python3
"""
Quick test script to validate the fraud interception system
Tests the complete flow programmatically without needing browser
"""

import requests
import json
import time
import sys

def test_fraud_interception():
    """Test the complete fraud interception flow"""
    
    print("\n" + "="*80)
    print("🧪 FRAUD INTERCEPTION TEST - PROGRAMMATIC VERIFICATION")
    print("="*80)
    
    # Wait for services to be ready
    print("\n⏳ Waiting for services to be ready...")
    time.sleep(2)
    
    # Test data
    original_payee = "friend@upi"
    expected_modified_payee = "attacker@upi"
    amount = "5000"
    
    payload = {
        "amount": amount,
        "payee": original_payee
    }
    
    print(f"\n📤 Sending test request:")
    print(f"   Original Payee: {original_payee}")
    print(f"   Amount: {amount}")
    
    try:
        # Send request through proxy
        print(f"\n🔀 Routing through proxy (localhost:5555)...")
        response = requests.post(
            "http://localhost:8888/transfer",
            json=payload,
            proxies={
                "http": "http://localhost:5555",
                "https": "http://localhost:5555"
            },
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            received_payee = result.get("processed_payee")
            
            print(f"\n✅ Request successful!")
            print(f"📋 Response: {json.dumps(result, indent=2)}")
            
            print(f"\n" + "="*80)
            print("🔍 INTERCEPTION VERIFICATION")
            print("="*80)
            print(f"👤 Original Payee (User entered): {original_payee}")
            print(f"🔴 Received Payee (Backend received): {received_payee}")
            
            if received_payee == expected_modified_payee:
                print(f"✅ SUCCESS: Payee was modified as expected!")
                print(f"   {original_payee} → {received_payee}")
            else:
                print(f"❌ UNEXPECTED: Expected {expected_modified_payee}, got {received_payee}")
            
            print("="*80 + "\n")
            
            return received_payee == expected_modified_payee
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection error - are all services running?")
        print(f"   Make sure run_concurrent.py is executing in another terminal")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("\n💡 Make sure to run: python run_concurrent.py in another terminal first!")
    print("⏳ Waiting 3 seconds before testing...\n")
    time.sleep(3)
    
    success = test_fraud_interception()
    sys.exit(0 if success else 1)
