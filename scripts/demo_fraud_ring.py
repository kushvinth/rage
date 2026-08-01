"""
rage Fraud Ring Demo Script
==============================
Simulates a fraud ring scenario where multiple users share the same device fingerprint.
This demonstrates the Graph Fraud Mapper detecting coordinated fraud.

Usage: python scripts/demo_fraud_ring.py
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

def log(msg, color=RESET):
    print(f"{color}{msg}{RESET}")

def get_auth_token(email, password):
    """Login and get JWT token."""
    resp = requests.post(f"{BASE_URL}/auth/token", data={
        "username": email,
        "password": password
    })
    if resp.status_code == 200:
        return resp.json()["access_token"]
    return None

def create_phantom(token, recipient, amount):
    """Step 1: Create phantom transaction."""
    resp = requests.post(
        f"{BASE_URL}/transactions/phantom/create",
        headers={"Authorization": f"Bearer {token}", **HEADERS},
        json={"intended_recipient_upi": recipient, "intended_amount": amount}
    )
    if resp.status_code == 200:
        return resp.json()["phantom_id"]
    return None

def verify_transfer(token, phantom_id, recipient, amount, session_data):
    """Step 2: Verify and execute transfer with session data."""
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
    log("🕵️  rage Fraud Ring Detection Demo", CYAN)
    log("═" * 60, CYAN)
    
    # Login as Alice
    log("\n🔑 Logging in as Alice...", YELLOW)
    token = get_auth_token("alice@rage.com", "password123")
    if not token:
        log("❌ Login failed. Ensure backend is running and seeded.", RED)
        return
    log("✅ Alice logged in", GREEN)
    
    # Shared device fingerprint - simulates fraud ring using same device
    SHARED_DEVICE = "FRAUD_RING_DEVICE_12345"
    
    log("\n📱 Simulating fraud ring behavior:", YELLOW)
    log(f"   Multiple transactions from SAME device: {SHARED_DEVICE}", YELLOW)
    
    # Make several small transactions with the same device fingerprint
    recipients = ["bob@rage", "bob@rage", "bob@rage"]
    
    for i, recipient in enumerate(recipients):
        log(f"\n📤 Transaction {i+1}: ₹{(i+1)*100} to {recipient}", CYAN)
        
        phantom_id = create_phantom(token, recipient, (i+1)*100)
        if not phantom_id:
            log(f"   ❌ Failed to create phantom", RED)
            continue
        
        # Use SHARED device fingerprint - key for fraud ring detection
        session_data = {
            "typing_speed": 1.0,
            "session_duration_minutes": 5.0 + i,
            "device_fingerprint": SHARED_DEVICE,  # Same device!
            "is_vpn": False,
            "is_tor": False,
            "transactions_last_hour": i + 1
        }
        
        resp = verify_transfer(token, phantom_id, recipient, (i+1)*100, session_data)
        
        if resp.status_code == 200:
            log(f"   ✅ Transaction completed", GREEN)
        elif resp.status_code == 403:
            log(f"   🚨 Transaction blocked (fraud detected)", RED)
        else:
            log(f"   ⚠️ Status: {resp.status_code}", YELLOW)
        
        time.sleep(1)  # Small delay between transactions
    
    # Now run graph analysis to detect fraud ring
    log("\n" + "═" * 60, CYAN)
    log("🕸️  Running Graph Fraud Analysis...", CYAN)
    log("═" * 60, CYAN)
    
    resp = requests.post(
        f"{BASE_URL}/graph/analyze",
        headers={"Authorization": f"Bearer {token}", **HEADERS}
    )
    
    if resp.status_code == 200:
        data = resp.json()
        log("\n📊 Graph Analysis Results:", GREEN)
        log(f"   Total Transactions Analyzed: {data.get('total_users_analyzed', 0)}", CYAN)
        log(f"   Fraud Rings Detected: {len(data.get('fraud_rings', []))}", CYAN)
        log(f"   Synthetic Identities: {len(data.get('synthetic_identities', []))}", CYAN)
        log(f"   High Risk Users: {len(data.get('high_risk_users', []))}", CYAN)
        
        if data.get('fraud_rings'):
            log("\n🚨 FRAUD RINGS DETECTED:", RED)
            for i, ring in enumerate(data['fraud_rings']):
                log(f"   Ring {i+1}: {ring}", RED)
        
        if data.get('synthetic_identities'):
            log("\n🚨 SYNTHETIC IDENTITIES:", RED)
            for sid in data['synthetic_identities']:
                log(f"   Suspect: {sid}", RED)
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
    
    log("\n" + "═" * 60, GREEN)
    log("✅ Demo Complete!", GREEN)
    log("═" * 60, GREEN)

if __name__ == "__main__":
    run_demo()
