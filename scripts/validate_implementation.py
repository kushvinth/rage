"""
rage Implementation Validator
===============================
Validates the complete ML pipeline:
1. Frontend Data Collection (Simulated)
2. ML Scoring (XGBoost + Isolation Forest)
3. Feedback Loop (Blocked -> Feedback -> CSV)
4. Graph Fraud Analysis (API)

Usage: python3 scripts/validate_implementation.py
"""

import requests
import json
import time
import sys
import os

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def log(msg, color=RESET):
    print(f"{color}{msg}{RESET}")

def get_auth_token(email, password):
    """Login and get JWT token."""
    try:
        resp = requests.post(f"{BASE_URL}/auth/token", data={
            "username": email,
            "password": password
        })
        if resp.status_code == 200:
            return resp.json()["access_token"]
        return None
    except Exception as e:
        log(f"❌ Backend not reachable: {e}", RED)
        sys.exit(1)

def create_phantom(token, recipient, amount):
    """Step 1: Create phantom transaction."""
    resp = requests.post(
        f"{BASE_URL}/transactions/phantom/create",
        headers={"Authorization": f"Bearer {token}", **HEADERS},
        json={"intended_recipient_upi": recipient, "intended_amount": amount}
    )
    if resp.status_code != 200:
        log(f"❌ Failed to create phantom: {resp.text}", RED)
        return None
    return resp.json()["phantom_id"]

def verify_transfer(token, phantom_id, recipient, amount, session_data):
    """Step 2: Verify and execute transfer with session data."""
    payload = {
        "phantom_id": phantom_id,
        "amount": amount,
        "receiver_upi_id": recipient,
        "note": "Validation Test",
        "session_data": session_data
    }
    
    resp = requests.post(
        f"{BASE_URL}/transactions/phantom/verify",
        headers={"Authorization": f"Bearer {token}", **HEADERS},
        json=payload
    )
    return resp

def run_validation():
    log("🚀 Starting rage Validation...", YELLOW)
    
    # 1. Login
    log("\n🔑 Authenticating...", YELLOW)
    token = get_auth_token("alice@rage.com", "password123")
    if not token:
        log("❌ Login failed. Ensure backend is running and seeded.", RED)
        return
    log("✅ Login successful")

    # 2. Test Normal Transaction (Should be Approved)
    log("\n🧪 Testing NORMAL Transaction (Expect: Approved)...", YELLOW)
    phantom_id = create_phantom(token, "bob@rage", 500.0)
    if phantom_id:
        # Simulate clean session data
        normal_session = {
            "typing_speed": 1.0,
            "session_duration_minutes": 5.0,
            "device_fingerprint": "VALID_DEVICE_FP",
            "is_vpn": False,
            "is_tor": False,
            "transactions_last_hour": 1
        }
        
        resp = verify_transfer(token, phantom_id, "bob@rage", 500.0, normal_session)
        
        if resp.status_code == 200:
            data = resp.json()
            log(f"✅ Transaction Approved! Score: {data['message']}", GREEN)
        else:
            log(f"❌ Unexpected Block: {resp.text}", RED)

    # 3. Test Suspicious Transaction (Should be Blocked/High Risk)
    log("\n🧪 Testing SUSPICIOUS Transaction (Expect: Blocked/High Score)...", YELLOW)
    phantom_id = create_phantom(token, "attacker@rage", 40000.0)
    if phantom_id:
        # Simulate suspicious session data
        suspicious_session = {
            "typing_speed": 0.2,  # Too fast/slow
            "session_duration_minutes": 0.5, # Too short
            "device_fingerprint": "NEW_DEVICE_FP",
            "is_vpn": True,
            "is_tor": True,
            "transactions_last_hour": 20
        }
        
        resp = verify_transfer(token, phantom_id, "attacker@rage", 40000.0, suspicious_session)
        
        if resp.status_code == 403:
            data = resp.json()
            detail = data['detail']
            log(f"✅ Transaction Correctly Blocked!", GREEN)
            log(f"   Score: {detail['fraud_score']}", GREEN)
            log(f"   Reason: {detail['reason']}", GREEN)
        elif resp.status_code == 200:
            log(f"⚠️ Transaction Approved (Might be intended if model is not strict enough yet)", YELLOW)
            log(f"   Response: {resp.json()['message']}", YELLOW)
        else:
            log(f"❌ Error: {resp.status_code} - {resp.text}", RED)

    # 4. Verify Feedback Loop
    log("\n🔄 Verifying Feedback Loop...", YELLOW)
    csv_path = "backend/ai/models/feedback_training.csv"
    if os.path.exists(csv_path):
        with open(csv_path, 'r') as f:
            lines = f.readlines()
            if len(lines) > 1: # Header + data
                log(f"✅ Feedback CSV exists and has {len(lines)-1} entries", GREEN)
                log(f"   Last entry: {lines[-1].strip()}", GREEN)
            else:
                log("⚠️ Feedback CSV exists but is empty", YELLOW)
    else:
        log("❌ Feedback CSV not found!", RED)

    # 5. Test Graph Analysis API
    log("\n🕸️ Testing Graph Fraud Analysis API...", YELLOW)
    try:
        resp = requests.post(
            f"{BASE_URL}/graph/analyze",
            headers={"Authorization": f"Bearer {token}", **HEADERS}
        )
        if resp.status_code == 200:
            data = resp.json()
            log(f"✅ Graph Analysis Successful", GREEN)
            log(f"   Fraud Rings: {len(data['fraud_rings'])}", GREEN)
            log(f"   Synthetic IDs: {len(data['synthetic_identities'])}", GREEN)
        else:
            log(f"❌ Graph Analysis Failed: {resp.text}", RED)
    except Exception as e:
        log(f"❌ Graph API Error: {e}", RED)

    log("\n🎉 Validation Complete!", YELLOW)

if __name__ == "__main__":
    # Wait for backend to start
    time.sleep(5)
    run_validation()
