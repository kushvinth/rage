#!/usr/bin/env python3
"""
rage Database Seeder - Creates test users for demo
"""

import os
import sys
sys.path.append(os.getcwd())

import models
import database
import auth

def seed_data():
    print("\n" + "="*60)
    print("🌱 rage Database Seeder")
    print("="*60)
    
    db = next(database.get_db())
    
    try:
        # Clear existing data (Order matters due to Foreign Keys!)
        print("\n📦 Clearing existing data...")
        
        # 1. Clear dependent tables first
        db.query(models.ShadowTransaction).delete()
        db.query(models.TimeLock).delete()
        db.query(models.FraudScoreLog).delete()
        db.query(models.SpendLimit).delete()
        db.query(models.PhantomPassword).delete()
        db.query(models.PoisonedCredential).delete()
        db.query(models.FraudPattern).delete()
        
        # 2. Clear core transaction/wallet/contact tables
        db.query(models.Transaction).delete()
        db.query(models.Contact).delete()
        db.query(models.Wallet).delete()
        
        # 3. Finally clear users
        db.query(models.User).delete()
        
        db.commit()

        # 1. Create Alice
        print("\n👤 Creating User: Alice")
        alice = models.User(
            email="alice@rage.com",
            phone="9876543210",
            full_name="Alice Wonderland",
            hashed_password=auth.get_password_hash("password123"),
            pin_hash=auth.get_password_hash("1234"),
            is_active=True
        )
        db.add(alice)
        db.commit()
        db.refresh(alice)
        
        alice_wallet = models.Wallet(
            user_id=alice.id,
            upi_id="alice@rage",
            balance=50000.00,
            currency="INR"
        )
        db.add(alice_wallet)

        # 2. Create Bob
        print("👤 Creating User: Bob")
        bob = models.User(
            email="bob@rage.com",
            phone="9876543211",
            full_name="Bob Builder",
            hashed_password=auth.get_password_hash("password123"),
            pin_hash=auth.get_password_hash("1234"),
            is_active=True
        )
        db.add(bob)
        db.commit()
        db.refresh(bob)
        
        bob_wallet = models.Wallet(
            user_id=bob.id,
            upi_id="bob@rage",
            balance=5000.00,
            currency="INR"
        )
        db.add(bob_wallet)
        
        # 3. Create Attacker (for MITM demo)
        print("💀 Creating User: Attacker (MITM Demo)")
        attacker = models.User(
            email="attacker@rage.com",
            phone="6666666666",
            full_name="Evil Hacker",
            hashed_password=auth.get_password_hash("password123"),
            pin_hash=auth.get_password_hash("1234"),
            is_active=True
        )
        db.add(attacker)
        db.commit()
        db.refresh(attacker)
        
        attacker_wallet = models.Wallet(
            user_id=attacker.id,
            upi_id="attacker@rage",
            balance=0.00,  # Starts empty, will receive stolen funds
            currency="INR"
        )
        db.add(attacker_wallet)
        
        db.commit()
        
        print("\n" + "="*60)
        print("✅ SEEDING COMPLETE!")
        print("="*60)
        print("\n📋 TEST CREDENTIALS:")
        print("-"*60)
        print("| User     | Email               | Password    | PIN  | UPI ID           | Balance |")
        print("-"*60)
        print("| Alice    | alice@rage.com    | password123 | 1234 | alice@rage     | ₹5,000  |")
        print("| Bob      | bob@rage.com      | password123 | 1234 | bob@rage       | ₹5,000  |")
        print("| Attacker | attacker@rage.com | password123 | 1234 | attacker@rage  | ₹0      |")
        print("-"*60)
        print("\n💡 For MITM Demo: Alice sends to Bob, but money goes to Attacker!\n")

    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    models.Base.metadata.create_all(bind=database.engine)
    seed_data()
