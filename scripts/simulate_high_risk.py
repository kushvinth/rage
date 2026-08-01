#!/usr/bin/env python3
"""
🚨 SIMULATE HIGH RISK TRANSACTION
=================================
This script forces a HIGH RISK fraud score by combining multiple risk factors:
1. High Amount (₹1,50,000)
2. New Device (Random ID)
3. New Recipient (Unsuspecting Victim)
4. Suspicious Session (VPN + Fast Typing)

Usage: python3 scripts/simulate_high_risk.py
"""

import requests
import json
import uuid
import sys

BANK_URL = "http://localhost:8000"

# 1. Login
print("🔑 Logging in as Alice...")
try:
    resp = requests.post(f"{BANK_URL}/auth/token", data={"username": "alice@rage.com", "password": "password123"})
    if resp.status_code != 200:
        print("❌ Login failed")
        sys.exit(1)
    token = resp.json()['access_token']
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
except Exception as e:
    print(f"❌ Connection failed: {e}")
    sys.exit(1)

# 2. Create Phantom (Required for Protected Flow)
recipient = "attacker@rage" # New recipient (never sent before)
amount = 500.00             # High but within daily limit (to reach Fraud AI)

print(f"👻 Creating Phantom for ₹{amount} to {recipient}...")
p_resp = requests.post(f"{BANK_URL}/transactions/phantom/create", headers=headers, json={
    "intended_recipient_upi": recipient,
    "intended_amount": amount
})
phantom_id = p_resp.json()['phantom_id']

# 3. Execute Protected Transfer with RISK SIGNALS
payload = {
    "phantom_id": phantom_id,
    "amount": amount,
    "receiver_upi_id": recipient,
    "note": "Urgent Transfer",
    "session_data": {
        # 🚩 RISK FACTOR: Random New Device (Not Registered)
        "device_fingerprint": f"UNREGISTERED_DEVICE_{uuid.uuid4()}",
        
        # 🚩 RISK FACTOR: Suspicious IP
        "ip_address": "185.200.11.1", 
        
        # 🚩 RISK FACTOR: Machine-like typing
        "typing_speed": 0.05,
        
        # 🚩 RISK FACTOR: VPN/Proxy
        "is_vpn": True,
        "is_tor": False
    }
}

print("🚀 Sending HIGH RISK Transaction...")
resp = requests.post(f"{BANK_URL}/transactions/protected-transfer", headers=headers, json=payload)

# 4. Analyze Result
print("\n" + "="*50)
print(" 🕵️ FRAUD ANALYSIS RESULT")
print("="*50)

if resp.status_code == 200:
    data = resp.json()
    tx = data.get('transaction', {})
    
    status = tx.get('status')
    score = data.get('fraud_analysis', {}).get('score', 'N/A')
    category = data.get('fraud_analysis', {}).get('category', 'N/A')
    
    print(f"💰 Amount:      ₹{amount}")
    print(f"📊 Fraud Score: {score}")
    print(f"🏷️  Category:    {category}")
    print(f"🚦 Status:      {status}")
    
    if status == 'BLOCKED':
        print("\n✅ SUCCESS: Transaction was correctly BLOCKED!")
        print(f"❌ Reason: {data.get('detail', 'High Risk Detected')}")
    elif status == 'TIMELOCKED':
        print("\n⚠️  WARNING: Transaction TIMELOCKED (Review Required).")
    else:
        print("\n⚠️  NOTE: Transaction Approved (Model might need retraining if this was unexpected)")
        
elif resp.status_code == 403:
    print("\n✅ SUCCESS: Transaction was BLOCKED (403 Forbidden)!")
    print(f"❌ Reason: {resp.json().get('detail')}")
else:
    print(f"\n❌ Error: {resp.status_code} - {resp.text}")

print("="*50)
print("👉 Check Admin Dashboard for details: http://localhost:9000")
