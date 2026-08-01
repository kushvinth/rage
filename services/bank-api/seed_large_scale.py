"""
rage Large-Scale Seed Data Generator
======================================
Creates realistic test data for all schemas at enterprise scale.
Generates 100+ users, 1000+ transactions, fraud patterns, and more.
"""

import os
import sys
import random
import hashlib
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from faker import Faker
import bcrypt

from database import SessionLocal, engine, Base
from models import (
    User, Wallet, Transaction, Contact, ShadowTransaction,
    TimeLock, FraudScoreLog, PoisonedCredential, PhantomPassword,
    SpendLimit, FraudPattern, TransactionStatus
)

fake = Faker('en_IN')

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION - Randomized values near targets
# ═══════════════════════════════════════════════════════════════════════════════

NUM_USERS = random.randint(95, 108)
NUM_TRANSACTIONS = random.randint(980, 1040)
NUM_SHADOWS = random.randint(185, 215)
NUM_HIGH_RISK = random.randint(140, 165)  # ~15% high risk
NUM_MEDIUM_RISK = random.randint(280, 320)  # ~30% medium risk
NUM_FRAUD_PATTERNS = random.randint(45, 55)
NUM_TIME_LOCKS = random.randint(90, 110)
NUM_POISONED = random.randint(18, 24)
NUM_FRAUD_RINGS = random.randint(4, 7)  # Groups of users sharing devices

# Indian cities for geographic distribution
INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata",
    "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
    "Surat", "Kanpur", "Nagpur", "Indore", "Thane"
]

# Device fingerprint pool for fraud rings
SHARED_DEVICE_FINGERPRINTS = [f"RING_DEVICE_{i:04d}" for i in range(NUM_FRAUD_RINGS)]


# Indian bank UPI domains
UPI_DOMAINS = [
    "okicici", "okaxis", "okhdfcbank", "oksbi", "okkotak",
    "ybl", "paytm", "ibl", "upi", "axl", "sbi", "idfcfirst"
]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def generate_upi_id(name: str) -> str:
    """Generate realistic Indian bank UPI ID."""
    clean_name = name.lower().replace(" ", "").replace(".", "")[:10]
    domain = random.choice(UPI_DOMAINS)
    return f"{clean_name}{random.randint(10, 99)}@{domain}"


def generate_device_fingerprint(user_idx: int) -> str:
    """Generate device fingerprint, with some users sharing devices (fraud rings)."""
    # 10% of users share devices (fraud ring members)
    if user_idx < NUM_FRAUD_RINGS * 3:  # First 15 users are in fraud rings
        ring = user_idx // 3
        return SHARED_DEVICE_FINGERPRINTS[ring]
    return f"FP{hashlib.md5(f'{user_idx}{random.random()}'.encode()).hexdigest()[:12].upper()}"


def clear_database(db):
    """Clear all existing data."""
    print("🗑️  Clearing existing data...")
    db.query(FraudPattern).delete()
    db.query(FraudScoreLog).delete()
    db.query(TimeLock).delete()
    db.query(ShadowTransaction).delete()
    db.query(Transaction).delete()
    db.query(Contact).delete()
    db.query(PoisonedCredential).delete()
    db.query(PhantomPassword).delete()
    db.query(SpendLimit).delete()
    db.query(Wallet).delete()
    db.query(User).delete()
    db.commit()


def create_users(db) -> List[User]:
    """Create 100+ realistic Indian users."""
    print(f"👤 Creating {NUM_USERS} users...")
    users = []
    password_hash = hash_password("password123")
    
    # Create special test users first
    special_users = [
        ("Alice Sharma", "alice@rage.com", "+919876543210", "alice@rage"),
        ("Bob Patel", "bob@rage.com", "+919876543211", "bob@rage"),
        ("Attacker Singh", "attacker@rage.com", "+919876543299", "attacker@rage"),
    ]
    
    for name, email, phone, upi_id in special_users:
        user = User(
            email=email,
            phone=phone,
            full_name=name,
            hashed_password=password_hash,
            is_active=True
        )
        db.add(user)
        db.flush()
        
        wallet = Wallet(
            user_id=user.id,
            balance=random.uniform(10000, 100000),
            upi_id=upi_id
        )
        db.add(wallet)
        users.append(user)
    
    # Create remaining users
    for i in range(NUM_USERS - len(special_users)):
        name = fake.name()
        email = f"{name.lower().replace(' ', '.')}{random.randint(1, 999)}@example.com"
        phone = f"+919{random.randint(100000000, 999999999)}"
        upi_id = generate_upi_id(name)
        
        user = User(
            email=email,
            phone=phone,
            full_name=name,
            hashed_password=password_hash,
            is_active=True
        )
        db.add(user)
        db.flush()
        
        wallet = Wallet(
            user_id=user.id,
            balance=random.uniform(1000, 500000),
            upi_id=upi_id
        )
        db.add(wallet)
        users.append(user)
    
    db.commit()
    print(f"   ✓ Created {len(users)} users with wallets")
    return users


def create_transactions(db, users: List[User]) -> List[Transaction]:
    """Create 1000+ transactions with fraud score distribution."""
    print(f"💸 Creating {NUM_TRANSACTIONS} transactions...")
    transactions = []
    
    # Get all wallets
    wallets = db.query(Wallet).all()
    wallet_map = {w.user_id: w for w in wallets}
    
    for i in range(NUM_TRANSACTIONS):
        sender = random.choice(users)
        receiver = random.choice([u for u in users if u.id != sender.id])
        
        sender_wallet = wallet_map.get(sender.id)
        receiver_wallet = wallet_map.get(receiver.id)
        
        if not sender_wallet or not receiver_wallet:
            continue
        
        # Determine risk level
        if i < NUM_HIGH_RISK:
            amount = random.uniform(20000, 100000)  # High amounts
            status = random.choice([TransactionStatus.BLOCKED, TransactionStatus.TIMELOCKED])
        elif i < NUM_HIGH_RISK + NUM_MEDIUM_RISK:
            amount = random.uniform(5000, 25000)
            status = random.choice([TransactionStatus.COMPLETED, TransactionStatus.TIMELOCKED])
        else:
            amount = random.uniform(100, 5000)
            status = TransactionStatus.COMPLETED
        
        timestamp = datetime.utcnow() - timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        tx = Transaction(
            sender_wallet_id=sender_wallet.id,
            receiver_wallet_id=receiver_wallet.id,
            amount=round(amount, 2),
            status=status,
            timestamp=timestamp,
            reference_id=f"TXN{i:08d}",
            note=fake.sentence(nb_words=4)
        )
        db.add(tx)
        transactions.append(tx)
        
        if (i + 1) % 200 == 0:
            db.flush()
            print(f"   ... {i + 1}/{NUM_TRANSACTIONS} transactions")
    
    db.commit()
    print(f"   ✓ Created {len(transactions)} transactions")
    return transactions


def create_fraud_score_logs(db, transactions: List[Transaction]):
    """Create fraud score logs for transactions."""
    print(f"🎯 Creating fraud score logs...")
    
    for i, tx in enumerate(transactions):
        # Determine score based on transaction position
        if i < NUM_HIGH_RISK:
            score = random.uniform(71, 100)
            category = "HIGH"
            should_block = score > 80
        elif i < NUM_HIGH_RISK + NUM_MEDIUM_RISK:
            score = random.uniform(31, 70)
            category = "MEDIUM"
            should_block = False
        else:
            score = random.uniform(0, 30)
            category = "LOW"
            should_block = False
        
        factors = [
            {"name": "amount", "score": random.uniform(10, 95), "weight": 0.2, "severity": "HIGH" if score > 70 else "LOW"},
            {"name": "velocity", "score": random.uniform(10, 60), "weight": 0.15, "severity": "MEDIUM"},
            {"name": "device", "score": random.uniform(10, 80), "weight": 0.12, "severity": "MEDIUM"},
            {"name": "geographic", "score": random.uniform(10, 50), "weight": 0.15, "severity": "LOW"},
            {"name": "behavior", "score": random.uniform(10, 70), "weight": 0.12, "severity": "MEDIUM"},
        ]
        
        log = FraudScoreLog(
            transaction_id=tx.id,
            total_score=round(score, 2),
            category=category,
            factors=factors,
            recommendation=f"{'Block' if should_block else 'Monitor'}: {category} risk detected",
            should_block=should_block,
            should_timelock=score > 50,
            created_at=tx.timestamp
        )
        db.add(log)
        
        if (i + 1) % 200 == 0:
            db.flush()
    
    db.commit()
    print(f"   ✓ Created {len(transactions)} fraud score logs")


def create_shadow_transactions(db, users: List[User]):
    """Create shadow/decoy transactions."""
    print(f"👻 Creating {NUM_SHADOWS} shadow transactions...")
    
    for i in range(NUM_SHADOWS):
        user = random.choice(users)
        is_triggered = random.random() < 0.15  # 15% triggered
        
        shadow = ShadowTransaction(
            shadow_tx_id=f"SHADOW-{i:08d}",
            user_id=user.id,
            amount=round(random.uniform(0.01, 10.00), 2),
            receiver_upi=f"shadow_{random.randint(1000, 9999)}@decoy",
            is_triggered=is_triggered,
            session_fingerprint=generate_device_fingerprint(i),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
            attacker_data={"ip": fake.ipv4(), "ua": fake.user_agent()} if is_triggered else None
        )
        db.add(shadow)
    
    db.commit()
    print(f"   ✓ Created {NUM_SHADOWS} shadow transactions")


def create_time_locks(db, transactions: List[Transaction]):
    """Create time locks for high-risk transactions."""
    print(f"⏰ Creating {NUM_TIME_LOCKS} time locks...")
    
    high_risk_tx = [t for t in transactions[:NUM_HIGH_RISK + NUM_MEDIUM_RISK]]
    sample_tx = random.sample(high_risk_tx, min(NUM_TIME_LOCKS, len(high_risk_tx)))
    
    for tx in sample_tx:
        is_verified = random.random() < 0.7  # 70% verified
        
        lock = TimeLock(
            transaction_id=tx.id,
            lock_until=tx.timestamp + timedelta(hours=24),
            lock_duration_minutes=random.choice([5, 15, 60, 1440]),
            verification_type=random.choice(["OTP", "BIOMETRIC", "PIN"]),
            is_verified=is_verified,
            is_released=is_verified,
            is_blocked=not is_verified and random.random() < 0.3,
            reason="High fraud risk detected",
            created_at=tx.timestamp
        )
        db.add(lock)
    
    db.commit()
    print(f"   ✓ Created {len(sample_tx)} time locks")


def create_fraud_patterns(db):
    """Create fraud patterns for Synapse."""
    print(f"🔮 Creating {NUM_FRAUD_PATTERNS} fraud patterns...")
    
    pattern_types = [
        "velocity_spike", "geo_anomaly", "device_farm", "ring_detected",
        "synthetic_identity", "account_takeover", "mitm_attack",
        "credential_stuffing", "bot_behavior", "money_mule"
    ]
    
    for i in range(NUM_FRAUD_PATTERNS):
        pattern_type = random.choice(pattern_types)
        embedding = [round(random.random(), 4) for _ in range(10)]
        
        pattern = FraudPattern(
            pattern_type=pattern_type,
            pattern_hash=hashlib.sha256(f"{pattern_type}_{i}_{random.random()}".encode()).hexdigest(),
            embedding=embedding,
            institution_hash=hashlib.sha256(b"rage").hexdigest()[:16],
            severity=random.choice(["LOW", "MEDIUM", "HIGH", "CRITICAL"]),
            occurrence_count=random.randint(1, 100),
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 60))
        )
        db.add(pattern)
    
    db.commit()
    print(f"   ✓ Created {NUM_FRAUD_PATTERNS} fraud patterns")


def create_poisoned_credentials(db):
    """Create honeypot credentials."""
    print(f"🍯 Creating {NUM_POISONED} poisoned credentials...")
    
    for i in range(NUM_POISONED):
        cred_type = random.choice(["email", "mobile", "upi", "bank_account"])
        
        if cred_type == "email":
            value = fake.email()
        elif cred_type == "mobile":
            value = f"+919{random.randint(100000000, 999999999)}"
        elif cred_type == "upi":
            value = f"poison_{i}@fake"
        else:
            value = f"0000{random.randint(10000000, 99999999)}"
        
        poisoned = PoisonedCredential(
            poison_id=f"POISON-{i:04d}",
            credential_type=cred_type,
            credential_value=value,
            watermarks={"created": str(datetime.utcnow()), "version": "1.0"},
            is_used=random.random() < 0.1,
            usage_count=random.randint(0, 5) if random.random() < 0.1 else 0
        )
        db.add(poisoned)
    
    db.commit()
    print(f"   ✓ Created {NUM_POISONED} poisoned credentials")


def create_spend_limits(db, users: List[User]):
    """Create spend limits for users."""
    print(f"💳 Creating spend limits...")
    
    for user in users:
        base = random.choice([25000, 50000, 100000, 200000])
        risk_mult = random.uniform(0.5, 1.5)
        
        limit = SpendLimit(
            user_id=user.id,
            base_limit=base,
            current_limit=base * risk_mult,
            risk_multiplier=risk_mult,
            spent_today=random.uniform(0, base * 0.5)
        )
        db.add(limit)
    
    db.commit()
    print(f"   ✓ Created {len(users)} spend limits")


def print_summary(db):
    """Print data summary."""
    print("\n" + "="*60)
    print("📊 DATA SUMMARY")
    print("="*60)
    
    stats = {
        "Users": db.query(User).count(),
        "Wallets": db.query(Wallet).count(),
        "Transactions": db.query(Transaction).count(),
        "Shadow Transactions": db.query(ShadowTransaction).count(),
        "Time Locks": db.query(TimeLock).count(),
        "Fraud Score Logs": db.query(FraudScoreLog).count(),
        "Fraud Patterns": db.query(FraudPattern).count(),
        "Poisoned Credentials": db.query(PoisonedCredential).count(),
        "Spend Limits": db.query(SpendLimit).count(),
    }
    
    for name, count in stats.items():
        print(f"   {name}: {count}")
    
    # Fraud distribution
    high = db.query(FraudScoreLog).filter(FraudScoreLog.category == "HIGH").count()
    med = db.query(FraudScoreLog).filter(FraudScoreLog.category == "MEDIUM").count()
    low = db.query(FraudScoreLog).filter(FraudScoreLog.category == "LOW").count()
    blocked = db.query(FraudScoreLog).filter(FraudScoreLog.should_block == True).count()
    
    print("\n   Fraud Distribution:")
    print(f"      HIGH: {high} | MEDIUM: {med} | LOW: {low}")
    print(f"      Blocked: {blocked}")
    print("="*60 + "\n")


def main():
    print("\n" + "="*60)
    print("🔮 rage Large-Scale Data Seeder")
    print("="*60 + "\n")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        clear_database(db)
        users = create_users(db)
        transactions = create_transactions(db, users)
        create_fraud_score_logs(db, transactions)
        create_shadow_transactions(db, users)
        create_time_locks(db, transactions)
        create_fraud_patterns(db)
        create_poisoned_credentials(db)
        create_spend_limits(db, users)
        print_summary(db)
        
        print("✅ Large-scale data seeding complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
