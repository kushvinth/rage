"""
rage Multi-User Fraud Ring Demo
==================================
Simulates a fraud ring scenario with MULTIPLE USERS sharing the same device fingerprint.
This properly demonstrates the Graph Fraud Mapper detecting coordinated fraud.

Key insight: Fraud rings require 2+ DIFFERENT users sharing the same device.
One user making many transactions is NOT a fraud ring.

Usage: python scripts/demo_fraud_ring_multiuser.py
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

def log(msg, color=RESET):
    print(f"{color}{msg}{RESET}")

def get_auth_token(email, password):
    resp = requests.post(f"{BASE_URL}/auth/token", data={
        "username": email,
        "password": password
    })
    if resp.status_code == 200:
        return resp.json()["access_token"]
    return None

def create_phantom(token, recipient, amount):
    resp = requests.post(
        f"{BASE_URL}/transactions/phantom/create",
        headers={"Authorization": f"Bearer {token}", **HEADERS},
        json={"intended_recipient_upi": recipient, "intended_amount": amount}
    )
    if resp.status_code == 200:
        return resp.json()["phantom_id"]
    return None

def verify_transfer(token, phantom_id, recipient, amount, session_data):
    payload = {
        "phantom_id": phantom_id,
        "amount": amount,
        "receiver_upi_id": recipient,
        "note": "Fraud Ring Demo",
        "session_data": session_data
    }
    
    resp = requests.post(
        f"{BASE_URL}/transactions/phantom/verify",
        headers={"Authorization": f"Bearer {token}", **HEADERS},
        json=payload
    )
    return resp

def run_demo():
    log("═" * 60, CYAN)
    log("🕵️  rage Multi-User Fraud Ring Detection Demo", CYAN)
    log("═" * 60, CYAN)
    
    # Shared device fingerprint - simulates fraud ring using same device
    SHARED_DEVICE = "FRAUD_RING_SHARED_DEVICE_XYZ"
    
    log(f"\n🎯 Scenario: Multiple users share the SAME device", YELLOW)
    log(f"   Device Fingerprint: {SHARED_DEVICE}", YELLOW)
    log(f"   This indicates a fraud ring (fake accounts from one device)", YELLOW)
    
    # Test users - Alice and Bob will both use the SAME device
    users = [
        ("alice@rage.com", "password123", "Alice"),
        ("bob@rage.com", "password123", "Bob"),
    ]
    
    for email, password, name in users:
        log(f"\n" + "─" * 40, CYAN)
        log(f"👤 {name} ({email})", CYAN)
        log("─" * 40, CYAN)
        
        token = get_auth_token(email, password)
        if not token:
            log(f"   ❌ Login failed for {name}", RED)
            continue
        log(f"   ✅ Logged in", GREEN)
        
        # Make transaction with SHARED device fingerprint
        recipient = "bob@rage" if name == "Alice" else "alice@rage"
        amount = 100.0
        
        log(f"   📤 Sending ₹{amount} to {recipient}...", CYAN)
        
        phantom_id = create_phantom(token, recipient, amount)
        if not phantom_id:
            log(f"   ❌ Failed to create phantom", RED)
            continue
        
        # Use SHARED device fingerprint - key for fraud ring detection!
        session_data = {
            "typing_speed": 1.0,
            "session_duration_minutes": 5.0,
            "device_fingerprint": SHARED_DEVICE,  # SAME DEVICE for all users!
            "is_vpn": False,
            "is_tor": False,
            "transactions_last_hour": 1
        }
        
        resp = verify_transfer(token, phantom_id, recipient, amount, session_data)
        
        if resp.status_code == 200:
            log(f"   ✅ Transaction completed", GREEN)
        elif resp.status_code == 403:
            log(f"   🚨 Transaction blocked", RED)
        else:
            log(f"   ⚠️ Status: {resp.status_code}", YELLOW)
        
        time.sleep(1)
    
    # Now run graph analysis to detect fraud ring
    log("\n" + "═" * 60, CYAN)
    log("🕸️  Running Graph Fraud Analysis...", CYAN)
    log("═" * 60, CYAN)
    
    # Login as admin (Alice)
    token = get_auth_token("alice@rage.com", "password123")
    
    resp = requests.post(
        f"{BASE_URL}/graph/analyze",
        headers={"Authorization": f"Bearer {token}", **HEADERS}
    )
    
    if resp.status_code == 200:
        data = resp.json()
        log("\n📊 Graph Analysis Results:", GREEN)
        log(f"   Total Users Analyzed: {data.get('total_users_analyzed', 0)}", CYAN)
        log(f"   Fraud Rings Detected: {len(data.get('fraud_rings', []))}", CYAN)
        log(f"   Synthetic Identities: {len(data.get('synthetic_identities', []))}", CYAN)
        log(f"   High Risk Users: {len(data.get('high_risk_users', []))}", CYAN)
        
        if data.get('fraud_rings'):
            log("\n🚨 FRAUD RINGS DETECTED:", RED)
            for i, ring in enumerate(data['fraud_rings']):
                log(f"   Ring {i+1}: {ring}", RED)
                log(f"   ↳ These users share the SAME device fingerprint!", RED)
        else:
            log("\n⚠️ No fraud rings detected.", YELLOW)
            log("   This may be because transactions don't have device fingerprints yet.", YELLOW)
            log("   Run more transactions through the frontend to build up data.", YELLOW)
        
        if data.get('high_risk_users'):
            log("\n⚠️ HIGH RISK USERS:", RED)
            for user in data['high_risk_users']:
                log(f"   {user}", RED)
    else:
        log(f"❌ Graph analysis failed: {resp.text}", RED)
    
    # Get graph stats
    log("\n📈 Graph Statistics:", YELLOW)
    resp = requests.get(
        f"{BASE_URL}/graph/stats",
        headers={"Authorization": f"Bearer {token}"}
    )
    if resp.status_code == 200:
        stats = resp.json()
        log(f"   Nodes: {stats.get('nodes', 0)}", CYAN)
        log(f"   Edges: {stats.get('edges', 0)}", CYAN)
        log(f"   Node Types: {stats.get('node_types', {})}", CYAN)
        
        # Show device count - key for fraud ring detection
        devices = stats.get('node_types', {}).get('device', 0)
        users = stats.get('node_types', {}).get('user', 0)
        log(f"\n   💡 {users} users connected to {devices} devices", YELLOW)
        if users > 1 and devices == 1:
            log(f"   🚨 Multiple users sharing ONE device = Fraud Ring!", RED)
    
    log("\n" + "═" * 60, GREEN)
    log("✅ Demo Complete!", GREEN)
    log("═" * 60, GREEN)

if __name__ == "__main__":
    run_demo()
