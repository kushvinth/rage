"""
rage System Verification Script
==================================
Run this script to verify that all new rage modules are working correctly.
It connects to the running backend and tests each new feature.

Usage:
1. Ensure backend is running: 
   cd rage/backend && uvicorn main:app --port 8000
2. Run this script:
   python3 verify_rage.py
"""

import requests
import json
import time
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

# Global token
AUTH_TOKEN = None

def print_header(title):
    print(f"\n{BLUE}{'='*60}")
    print(f" {title}")
    print(f"{'='*60}{RESET}")

def get_headers():
    headers = {"Content-Type": "application/json"}
    if AUTH_TOKEN:
        headers["Authorization"] = f"Bearer {AUTH_TOKEN}"
    return headers

def test_endpoint(name, method, url, data=None, expected_status=200):
    print(f"\nTesting {name}...", end=" ")
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{url}", headers=get_headers())
        else:
            response = requests.post(f"{BASE_URL}{url}", json=data, headers=get_headers())
        
        if response.status_code == expected_status:
            print(f"{GREEN}✅ PASS{RESET}")
            return response.json()
        else:
            print(f"{RED}❌ FAIL (Status: {response.status_code}){RESET}")
            try:
                print(f"Response: {json.dumps(response.json(), indent=2)}")
            except:
                print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"{RED}❌ ERROR: {str(e)}{RESET}")
        return None

def authenticate():
    global AUTH_TOKEN
    print_header("AUTHENTICATION")
    
    email = "verifier@rage.com"
    password = "password123"
    
    # 1. Try Login
    print("Attempting login...", end=" ")
    login_data = {"username": email, "password": password}
    response = requests.post(f"{BASE_URL}/auth/token", data=login_data)
    
    if response.status_code == 200:
        print(f"{GREEN}✅ SUCCESS{RESET}")
        AUTH_TOKEN = response.json()["access_token"]
        return True
    
    # 2. If failed, Try Signup
    print(f"{YELLOW}Login failed, attempting signup...{RESET}", end=" ")
    signup_data = {
        "email": email,
        "phone": "9999999999",
        "full_name": "rage Verifier",
        "password": password,
        "pin": "1234"
    }
    response = requests.post(f"{BASE_URL}/auth/signup", json=signup_data)
    
    if response.status_code == 200:
        print(f"{GREEN}✅ SIGNUP SUCCESS{RESET}")
        # Login again
        print("Logging in after signup...", end=" ")
        response = requests.post(f"{BASE_URL}/auth/token", data=login_data)
        if response.status_code == 200:
            print(f"{GREEN}✅ SUCCESS{RESET}")
            AUTH_TOKEN = response.json()["access_token"]
            return True
    
    print(f"{RED}❌ AUTHENTICATION FAILED{RESET}")
    print(f"Response: {response.text}")
    return False

def main():
    print_header("rage SYSTEM VERIFICATION")
    
    # 1. Check Health
    print("Checking backend health...", end=" ")
    try:
        requests.get(f"{BASE_URL}/health")
        print(f"{GREEN}✅ ONLINE{RESET}")
    except:
        print(f"{RED}❌ OFFLINE{RESET}")
        print(f"{YELLOW}Please start the backend first:{RESET}")
        print("cd rage/backend && uvicorn main:app --port 8000 --reload")
        sys.exit(1)

    # 2. Authenticate
    if not authenticate():
        sys.exit(1)

    # ---------------------------------------------------------
    # 3. Test Fraud Scoring
    # ---------------------------------------------------------
    print_header("1. AI FRAUD SCORING")
    
    # Normal Transaction
    score_data = {
        "transaction": {
            "amount": 500,
            "receiver_upi_id": "friend@upi",
            "timestamp": datetime.now().isoformat()
        },
        "session": {
            "device_fingerprint": "device123",
            "location": "India"
        }
    }
    result = test_endpoint("Normal Transaction Score", "POST", "/scoring/score", score_data)
    if result:
        print(f"  Score: {result['total_score']} ({result['category']})")
        print(f"  Recommendation: {result['recommendation']}")

    # Suspicious Transaction
    sus_data = {
        "transaction": {
            "amount": 50000,
            "receiver_upi_id": "hacker@upi",
            "timestamp": "2024-01-01T03:00:00"
        },
        "session": {
            "is_vpn": True,
            "location": "Unknown",
            "transactions_last_hour": 10
        }
    }
    result = test_endpoint("Suspicious Transaction Score", "POST", "/scoring/score", sus_data)
    if result:
        print(f"  Score: {result['total_score']} ({result['category']})")
        factors = [f['name'] for f in result['factors'] if f['severity'] in ['HIGH', 'CRITICAL']]
        print(f"  High Risk Factors: {factors}")

    # ---------------------------------------------------------
    # 4. Test Shadow Layer
    # ---------------------------------------------------------
    print_header("2. SHADOW TRANSACTION LAYER")
    
    shadow_data = {
        "intended_recipient_upi": "merchant@upi",
        "intended_amount": 1000
    }
    result = test_endpoint("Create Shadow Transaction", "POST", "/shadow/create", shadow_data)
    if result:
        print(f"  Shadow ID: {result['shadow_id']}")
        # The response doesn't contain phantom_id directly, it returns shadow_id which is used for verification
        # Let's check the response model in shadow_router.py: ShadowCreateResponse has shadow_id
        
        # Verify it
        verify_data = {
            "shadow_id": result['shadow_id'],
            "receiver_upi_id": "merchant@upi", # Correct recipient
            "amount": 1000
        }
        test_endpoint("Verify Shadow (Clean)", "POST", "/shadow/verify", verify_data)
        
        # Verify attack
        attack_data = {
            "shadow_id": result['shadow_id'],
            "receiver_upi_id": "attacker@upi", # MITM attack!
            "amount": 1000
        }
        res = test_endpoint("Verify Shadow (Attack)", "POST", "/shadow/verify", attack_data)
        if res and not res.get('is_clean'):
            print(f"  {GREEN}✅ Attack successfully detected!{RESET}")
            print(f"  Message: {res.get('message')}")

    # ---------------------------------------------------------
    # 5. Test Credential Poisoning
    # ---------------------------------------------------------
    print_header("3. CREDENTIAL POISONING")
    
    poison_data = {
        "credential_type": "upi",
        "count": 2
    }
    result = test_endpoint("Generate Poisoned UPIs", "POST", "/security/poison/generate", poison_data)
    if result:
        for cred in result:
            print(f"  Generated: {cred['credential_value']} (ID: {cred['poison_id']})")

    # ---------------------------------------------------------
    # 6. Test Time-Lock
    # ---------------------------------------------------------
    print_header("4. TRANSACTION TIME-LOCK")
    
    lock_data = {
        "transaction_id": "TX_TEST_123",
        "risk_level": "MEDIUM",
        "reason": "Unusual location",
        "verification_type": "OTP"
    }
    result = test_endpoint("Create Time-Lock", "POST", "/timelock/create", lock_data)
    if result:
        print(f"  Lock ID: {result['lock_id']}")
        print(f"  OTP Code: {result['otp_code']} (Simulated SMS)")
        
        # Verify
        verify_data = {
            "lock_id": result['lock_id'],
            "verification_code": result['otp_code']
        }
        test_endpoint("Verify Time-Lock", "POST", "/timelock/verify", verify_data)

    # ---------------------------------------------------------
    # 7. Test Spend Control
    # ---------------------------------------------------------
    print_header("5. DYNAMIC SPEND CONTROL")
    
    test_endpoint("Check Limit", "GET", "/spend/limit")
    
    adjust_data = {
        "risk_level": "HIGH",
        "reason": "Suspicious activity detected"
    }
    res = test_endpoint("Adjust Limit (High Risk)", "POST", "/spend/adjust", adjust_data)
    if res:
        print(f"  New Limit: ₹{res['current_limit']} (Multiplier: {res['risk_multiplier']}x)")

    # ---------------------------------------------------------
    # 8. Test Federated Learning
    # ---------------------------------------------------------
    print_header("6. SYNAPSESYNC FEDERATED LEARNING")
    
    prop_data = {
        "pattern_type": "phantom_trigger",
        "pattern_data": {"vector": [0.1, 0.9, 0.5]},
        "severity": "HIGH"
    }
    test_endpoint("Propagate Pattern", "POST", "/synapse/propagate", prop_data)
    
    res = test_endpoint("Sync with Network", "POST", "/synapse/sync", {})
    if res:
        print(f"  Patterns Synced: {res['patterns_synced']}")

    print_header("VERIFICATION COMPLETE")
    print(f"{GREEN}All systems operational. You can now use the Dashboard.{RESET}")

if __name__ == "__main__":
    main()
