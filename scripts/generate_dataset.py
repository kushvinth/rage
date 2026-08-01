#!/usr/bin/env python3
"""
rage Dataset Generator
========================
Generates realistic synthetic transaction data for ML model training.

Features:
- Realistic UPI transaction patterns (Indian market)
- Fraudulent patterns with realistic attack vectors
- User behavior profiles with temporal patterns
- Device and network fingerprinting data
- Configurable fraud ratio and dataset size

Usage:
    python generate_dataset.py --size 100000 --fraud-ratio 0.03 --output ./data
"""

import os
import sys
import json
import random
import hashlib
import uuid
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple
import numpy as np

# Faker for realistic data
try:
    from faker import Faker
except ImportError:
    print("Installing faker...")
    os.system("pip install faker")
    from faker import Faker

fake = Faker('en_IN')  # Indian locale for UPI-style data

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

BANKS = ['@okaxis', '@okicici', '@okhdfcbank', '@oksbi', '@paytm', '@ybl', '@ibl', '@apl', '@upi']
MERCHANTS = [
    'Amazon', 'Flipkart', 'Myntra', 'Swiggy', 'Zomato', 'Uber', 'Ola', 'BigBasket',
    'PhonePe', 'Paytm', 'IRCTC', 'BookMyShow', 'MakeMyTrip', 'Cred', 'RazorPay',
    'DMart', 'Reliance', 'Tata', 'JioMart', 'Nykaa', 'Meesho', 'Dream11'
]
CATEGORIES = ['retail', 'food', 'travel', 'utilities', 'entertainment', 'transfer', 'billpay']
CITIES = [
    'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 
    'Ahmedabad', 'Jaipur', 'Lucknow', 'Chandigarh', 'Indore', 'Bhopal', 'Coimbatore'
]
SUSPICIOUS_LOCATIONS = ['Nigeria', 'Russia', 'Ukraine', 'North Korea', 'Iran', 'Vietnam', 'Indonesia']
DEVICES = ['iPhone', 'Samsung', 'OnePlus', 'Xiaomi', 'Realme', 'Vivo', 'Oppo', 'Pixel']
OS_VERSIONS = ['Android 12', 'Android 13', 'Android 14', 'iOS 16', 'iOS 17']

# ═══════════════════════════════════════════════════════════════════════════════
# USER PROFILE GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

def generate_user_profile(user_id: str) -> Dict[str, Any]:
    """Generate a realistic user behavior profile."""
    return {
        'user_id': user_id,
        'name': fake.name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'upi_id': f"{fake.user_name()}{random.choice(BANKS)}",
        'created_at': fake.date_time_between(start_date='-2y', end_date='-1m').isoformat(),
        'avg_transaction': round(np.random.lognormal(mean=6, sigma=1.2), 2),  # Avg ~400-4000
        'max_transaction': round(random.uniform(5000, 100000), 2),
        'usual_locations': random.sample(CITIES, k=random.randint(1, 3)),
        'usual_hours': list(range(random.randint(6, 9), random.randint(20, 23))),
        'known_recipients': [f"{fake.user_name()}{random.choice(BANKS)}" for _ in range(random.randint(3, 15))],
        'known_devices': [hashlib.sha256(uuid.uuid4().bytes).hexdigest()[:16] for _ in range(random.randint(1, 3))],
        'device': random.choice(DEVICES),
        'os_version': random.choice(OS_VERSIONS),
        'monthly_limit': random.choice([10000, 25000, 50000, 100000, 200000]),
        'risk_tolerance': random.uniform(0.3, 0.9),
        'behavior_profile': {
            'avg_typing_speed': round(random.uniform(0.7, 1.3), 2),
            'avg_session_duration': round(random.uniform(2, 15), 2),  # minutes
            'swipe_pattern_hash': hashlib.md5(uuid.uuid4().bytes).hexdigest()[:8]
        }
    }

# ═══════════════════════════════════════════════════════════════════════════════
# TRANSACTION GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

def generate_normal_transaction(user: Dict, tx_id: int) -> Dict[str, Any]:
    """Generate a normal (non-fraudulent) transaction."""
    amount = round(np.random.lognormal(mean=np.log(user['avg_transaction']), sigma=0.5), 2)
    hour = random.choice(user['usual_hours'])
    timestamp = fake.date_time_between(start_date='-30d', end_date='now')
    timestamp = timestamp.replace(hour=hour, minute=random.randint(0, 59))
    
    # 70% to known recipients, 30% to new
    if random.random() < 0.7 and user['known_recipients']:
        receiver = random.choice(user['known_recipients'])
    else:
        receiver = f"{fake.user_name()}{random.choice(BANKS)}"
    
    return {
        'transaction_id': f"TX{tx_id:08d}",
        'user_id': user['user_id'],
        'sender_upi': user['upi_id'],
        'receiver_upi': receiver,
        'amount': min(amount, user['max_transaction']),
        'category': random.choice(CATEGORIES),
        'merchant': random.choice(MERCHANTS) if random.random() < 0.6 else None,
        'timestamp': timestamp.isoformat(),
        'hour': hour,
        'day_of_week': timestamp.weekday(),
        'location': random.choice(user['usual_locations']),
        'device_fingerprint': random.choice(user['known_devices']),
        'device_type': user['device'],
        'os_version': user['os_version'],
        'ip_address': fake.ipv4_private(),
        'session_duration': round(random.gauss(user['behavior_profile']['avg_session_duration'], 2), 2),
        'typing_speed': round(random.gauss(user['behavior_profile']['avg_typing_speed'], 0.1), 2),
        'is_vpn': False,
        'is_tor': False,
        'is_emulator': False,
        'is_rooted': random.random() < 0.05,  # 5% rooted
        'is_new_recipient': receiver not in user['known_recipients'],
        'is_new_device': False,
        'transactions_last_hour': random.randint(0, 3),
        'transactions_today': random.randint(1, 10),
        'amount_ratio_to_avg': round(amount / user['avg_transaction'], 2),
        'is_fraud': 0,
        'fraud_type': None
    }

def generate_fraudulent_transaction(user: Dict, tx_id: int, fraud_type: str) -> Dict[str, Any]:
    """Generate a fraudulent transaction with realistic attack patterns."""
    tx = generate_normal_transaction(user, tx_id)
    tx['is_fraud'] = 1
    tx['fraud_type'] = fraud_type
    
    if fraud_type == 'high_amount':
        # Unusually high amount
        tx['amount'] = round(user['max_transaction'] * random.uniform(2, 10), 2)
        tx['amount_ratio_to_avg'] = round(tx['amount'] / user['avg_transaction'], 2)
    
    elif fraud_type == 'velocity':
        # Rapid transactions
        tx['transactions_last_hour'] = random.randint(8, 20)
        tx['transactions_today'] = random.randint(20, 50)
    
    elif fraud_type == 'geo_anomaly':
        # Suspicious location
        tx['location'] = random.choice(SUSPICIOUS_LOCATIONS)
        tx['ip_address'] = fake.ipv4_public()
    
    elif fraud_type == 'device_anomaly':
        # New suspicious device
        tx['device_fingerprint'] = hashlib.sha256(uuid.uuid4().bytes).hexdigest()[:16]
        tx['is_new_device'] = True
        tx['is_emulator'] = random.random() < 0.5
        tx['is_rooted'] = True
    
    elif fraud_type == 'behavior_anomaly':
        # Abnormal behavior
        tx['typing_speed'] = round(random.uniform(0.1, 0.3), 2)  # Slow/automated
        tx['session_duration'] = round(random.uniform(0.1, 0.5), 2)  # Very short
    
    elif fraud_type == 'network_anomaly':
        # TOR/VPN
        tx['is_vpn'] = True
        tx['is_tor'] = random.random() < 0.3
        tx['ip_address'] = fake.ipv4_public()
    
    elif fraud_type == 'time_anomaly':
        # Unusual hours (1-5 AM)
        timestamp = datetime.fromisoformat(tx['timestamp'])
        tx['hour'] = random.randint(1, 5)
        tx['timestamp'] = timestamp.replace(hour=tx['hour']).isoformat()
    
    elif fraud_type == 'new_recipient_high':
        # High amount to new recipient
        tx['receiver_upi'] = f"{fake.user_name()}{random.choice(BANKS)}"
        tx['is_new_recipient'] = True
        tx['amount'] = round(user['max_transaction'] * random.uniform(1.5, 5), 2)
        tx['amount_ratio_to_avg'] = round(tx['amount'] / user['avg_transaction'], 2)
    
    elif fraud_type == 'mitm_attack':
        # MITM - modified recipient
        tx['receiver_upi'] = f"attacker{random.randint(100,999)}{random.choice(BANKS)}"
        tx['is_new_recipient'] = True
        tx['mitm_original_recipient'] = random.choice(user['known_recipients']) if user['known_recipients'] else f"{fake.user_name()}{random.choice(BANKS)}"
    
    elif fraud_type == 'account_takeover':
        # Full compromise
        tx['device_fingerprint'] = hashlib.sha256(uuid.uuid4().bytes).hexdigest()[:16]
        tx['is_new_device'] = True
        tx['location'] = random.choice(SUSPICIOUS_LOCATIONS)
        tx['ip_address'] = fake.ipv4_public()
        tx['is_vpn'] = True
        tx['amount'] = round(user['max_transaction'] * random.uniform(3, 10), 2)
    
    return tx

# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════════

def extract_ml_features(tx: Dict) -> Dict[str, float]:
    """Extract ML features from transaction for model training."""
    return {
        # Amount features
        'amount_log': np.log1p(tx['amount']),
        'amount_ratio_avg': tx['amount_ratio_to_avg'],
        
        # Time features (cyclical encoding)
        'hour_sin': np.sin(2 * np.pi * tx['hour'] / 24),
        'hour_cos': np.cos(2 * np.pi * tx['hour'] / 24),
        'day_of_week': tx['day_of_week'],
        
        # Velocity features
        'tx_last_hour': tx['transactions_last_hour'],
        'tx_today': tx['transactions_today'],
        
        # Device features
        'is_new_device': int(tx['is_new_device']),
        'is_emulator': int(tx['is_emulator']),
        'is_rooted': int(tx['is_rooted']),
        
        # Network features
        'is_vpn': int(tx['is_vpn']),
        'is_tor': int(tx['is_tor']),
        
        # Behavior features
        'typing_speed': tx['typing_speed'],
        'session_duration': tx['session_duration'],
        
        # Recipient features
        'is_new_recipient': int(tx['is_new_recipient']),
        
        # Label
        'is_fraud': tx['is_fraud']
    }

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

def generate_dataset(
    num_users: int = 1000,
    num_transactions: int = 100000,
    fraud_ratio: float = 0.03,
    output_dir: str = './data'
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """Generate complete dataset with users, transactions, and ML features."""
    
    print(f"🚀 rage Dataset Generator")
    print(f"   Users: {num_users}")
    print(f"   Transactions: {num_transactions}")
    print(f"   Fraud Ratio: {fraud_ratio*100:.1f}%")
    print(f"   Output: {output_dir}")
    print("=" * 60)
    
    # Generate users
    print("👤 Generating user profiles...")
    users = [generate_user_profile(f"USER{i:06d}") for i in range(num_users)]
    
    # Generate transactions
    print("💰 Generating transactions...")
    transactions = []
    ml_features = []
    
    num_fraud = int(num_transactions * fraud_ratio)
    num_normal = num_transactions - num_fraud
    
    fraud_types = [
        'high_amount', 'velocity', 'geo_anomaly', 'device_anomaly',
        'behavior_anomaly', 'network_anomaly', 'time_anomaly',
        'new_recipient_high', 'mitm_attack', 'account_takeover'
    ]
    
    # Normal transactions
    for i in range(num_normal):
        user = random.choice(users)
        tx = generate_normal_transaction(user, i)
        transactions.append(tx)
        ml_features.append(extract_ml_features(tx))
        
        if (i + 1) % 10000 == 0:
            print(f"   ✅ {i+1}/{num_transactions} transactions generated")
    
    # Fraudulent transactions
    print(f"🚨 Generating {num_fraud} fraudulent transactions...")
    for i in range(num_fraud):
        user = random.choice(users)
        fraud_type = random.choice(fraud_types)
        tx = generate_fraudulent_transaction(user, num_normal + i, fraud_type)
        transactions.append(tx)
        ml_features.append(extract_ml_features(tx))
    
    # Shuffle transactions
    combined = list(zip(transactions, ml_features))
    random.shuffle(combined)
    transactions, ml_features = zip(*combined)
    transactions = list(transactions)
    ml_features = list(ml_features)
    
    # Save to files
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"💾 Saving to {output_dir}...")
    
    with open(os.path.join(output_dir, 'users.json'), 'w') as f:
        json.dump(users, f, indent=2)
    
    with open(os.path.join(output_dir, 'transactions.json'), 'w') as f:
        json.dump(transactions, f, indent=2)
    
    with open(os.path.join(output_dir, 'ml_features.json'), 'w') as f:
        json.dump(ml_features, f, indent=2)
    
    # Also save as CSV for easy pandas loading
    try:
        import pandas as pd
        pd.DataFrame(transactions).to_csv(os.path.join(output_dir, 'transactions.csv'), index=False)
        pd.DataFrame(ml_features).to_csv(os.path.join(output_dir, 'ml_features.csv'), index=False)
        print("   📊 CSV files generated")
    except ImportError:
        print("   ⚠️  pandas not installed, skipping CSV export")
    
    # Summary
    fraud_count = sum(1 for tx in transactions if tx['is_fraud'])
    print("=" * 60)
    print("✅ Dataset generation complete!")
    print(f"   Total transactions: {len(transactions)}")
    print(f"   Normal: {len(transactions) - fraud_count}")
    print(f"   Fraudulent: {fraud_count} ({fraud_count/len(transactions)*100:.2f}%)")
    print(f"   Users: {len(users)}")
    
    # Fraud type distribution
    fraud_dist = {}
    for tx in transactions:
        if tx['is_fraud']:
            ft = tx['fraud_type']
            fraud_dist[ft] = fraud_dist.get(ft, 0) + 1
    
    print("\n📊 Fraud Type Distribution:")
    for ft, count in sorted(fraud_dist.items(), key=lambda x: -x[1]):
        print(f"   {ft}: {count} ({count/fraud_count*100:.1f}%)")
    
    return users, transactions, ml_features

# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="rage Dataset Generator")
    parser.add_argument('--users', type=int, default=1000, help='Number of users')
    parser.add_argument('--size', type=int, default=100000, help='Number of transactions')
    parser.add_argument('--fraud-ratio', type=float, default=0.03, help='Fraud ratio (0.0-1.0)')
    parser.add_argument('--output', type=str, default='./data', help='Output directory')
    
    args = parser.parse_args()
    
    generate_dataset(
        num_users=args.users,
        num_transactions=args.size,
        fraud_ratio=args.fraud_ratio,
        output_dir=args.output
    )
