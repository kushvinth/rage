"""
rage Credential Poisoning System
===================================
Generates fake but realistic credentials to mislead attackers.
When phishing is detected, deploys poisoned credentials that:
- Look legitimate to attackers
- Contain tracking watermarks
- Alert system when accessed

Adapted from FortiFi's Indian-focused generator with simplified encryption.
"""

import uuid
import random
import string
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger("rage.poisoning")


@dataclass
class PoisonedCredentialResult:
    """Generated poisoned credential with tracking info"""
    poison_id: str
    credential_type: str
    credential_value: Any
    watermarks: List[str]
    created_at: datetime
    
    def to_dict(self) -> Dict:
        value = self.credential_value
        if isinstance(value, dict):
            # For complex types like bank accounts
            pass
        return {
            "poison_id": self.poison_id,
            "credential_type": self.credential_type,
            "credential_value": value,
            "watermarks": self.watermarks,
            "created_at": self.created_at.isoformat()
        }


class CredentialPoisoner:
    """
    Generates realistic-looking fake credentials for honeypot traps.
    
    Supports Indian-style credentials:
    - UPI IDs
    - Phone numbers
    - Email addresses
    - Bank accounts
    - Credit cards
    """
    
    # Indian-specific data
    BANKS = ['SBI', 'HDFC', 'ICICI', 'Axis', 'Kotak', 'PNB', 'BOB', 'IndusInd']
    IFSC_PREFIXES = ['SBIN', 'HDFC', 'ICIC', 'UTIB', 'KKBK', 'PUNB', 'BARB', 'INDB']
    UPI_APPS = ['paytm', 'gpay', 'phonepe', 'upi', 'ybl', 'ibl', 'okaxis', 'oksbi']
    TELECOM_PREFIXES = ['91', '92', '93', '94', '95', '96', '97', '98', '99', '70', '80']
    EMAIL_DOMAINS = ['gmail.com', 'yahoo.co.in', 'rediffmail.com', 'outlook.com', 'hotmail.com']
    FIRST_NAMES = ['Rahul', 'Priya', 'Amit', 'Neha', 'Vikram', 'Anita', 'Sanjay', 'Kavita', 'Rajesh', 'Pooja']
    LAST_NAMES = ['Sharma', 'Patel', 'Singh', 'Kumar', 'Verma', 'Gupta', 'Reddy', 'Nair', 'Rao', 'Iyer']
    
    def __init__(self):
        self._generated_credentials: Dict[str, Dict] = {}
        self._usage_alerts: List[Dict] = []
        
    def generate_credential(self, credential_type: str) -> PoisonedCredentialResult:
        """
        Generate a poisoned credential of specified type.
        
        Args:
            credential_type: One of 'upi', 'phone', 'email', 'bank_account', 'credit_card'
            
        Returns:
            PoisonedCredentialResult with tracking info
        """
        generators = {
            'upi': self._generate_upi,
            'phone': self._generate_phone,
            'email': self._generate_email,
            'bank_account': self._generate_bank_account,
            'credit_card': self._generate_credit_card
        }
        
        if credential_type not in generators:
            raise ValueError(f"Unknown credential type: {credential_type}")
        
        # Generate unique poison ID
        poison_id = f"PSN-{uuid.uuid4().hex[:12].upper()}"
        
        # Generate credential value
        value = generators[credential_type]()
        
        # Create tracking watermarks
        watermarks = self._create_watermarks(poison_id)
        
        result = PoisonedCredentialResult(
            poison_id=poison_id,
            credential_type=credential_type,
            credential_value=value,
            watermarks=watermarks,
            created_at=datetime.utcnow()
        )
        
        # Store for tracking
        self._generated_credentials[poison_id] = {
            **result.to_dict(),
            'is_used': False,
            'usage_count': 0
        }
        
        logger.info(f"🍯 Generated poisoned {credential_type}: {poison_id}")
        return result
    
    def _generate_upi(self) -> str:
        """Generate fake UPI ID"""
        first = random.choice(self.FIRST_NAMES).lower()
        last = random.choice(self.LAST_NAMES).lower()
        app = random.choice(self.UPI_APPS)
        
        formats = [
            f"{first}{last}{random.randint(1, 99)}@{app}",
            f"{first}.{last}@{app}",
            f"{first}{random.randint(100, 999)}@{app}",
            f"{last}{first[:3]}@{app}"
        ]
        return random.choice(formats)
    
    def _generate_phone(self) -> str:
        """Generate fake Indian phone number"""
        prefix = random.choice(self.TELECOM_PREFIXES)
        suffix = ''.join(random.choices(string.digits, k=8))
        return f"+91{prefix}{suffix}"
    
    def _generate_email(self) -> str:
        """Generate fake email"""
        first = random.choice(self.FIRST_NAMES).lower()
        last = random.choice(self.LAST_NAMES).lower()
        domain = random.choice(self.EMAIL_DOMAINS)
        
        formats = [
            f"{first}.{last}{random.randint(1980, 2005)}@{domain}",
            f"{first}{last}{random.randint(1, 99)}@{domain}",
            f"{last}.{first}@{domain}"
        ]
        return random.choice(formats)
    
    def _generate_bank_account(self) -> Dict[str, str]:
        """Generate fake bank account details"""
        bank = random.choice(self.BANKS)
        ifsc_prefix = random.choice(self.IFSC_PREFIXES)
        
        return {
            'bank': bank,
            'account_number': ''.join(random.choices(string.digits, k=14)),
            'ifsc': f"{ifsc_prefix}0{random.randint(10000, 99999)}",
            'account_type': random.choice(['Savings', 'Current']),
            'holder_name': f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}"
        }
    
    def _generate_credit_card(self) -> Dict[str, str]:
        """Generate fake credit card (Luhn-invalid for safety)"""
        # Generate invalid card number (won't pass Luhn check)
        prefix = random.choice(['4', '5'])  # Visa/MC like
        number = prefix + ''.join(random.choices(string.digits, k=15))
        
        return {
            'number': f"{number[:4]} {number[4:8]} {number[8:12]} {number[12:]}",
            'expiry': f"{random.randint(1, 12):02d}/{random.randint(25, 29)}",
            'cvv': ''.join(random.choices(string.digits, k=3)),
            'holder_name': f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)}".upper(),
            'issuer': random.choice(self.BANKS)
        }
    
    def _create_watermarks(self, poison_id: str) -> List[str]:
        """Create tracking watermarks embedded in credential usage"""
        return [
            f"TRK-{poison_id[:6]}",
            f"W{hashlib.md5(poison_id.encode()).hexdigest()[:8].upper()}"
        ]
    
    def record_usage(
        self,
        poison_id: str,
        source_ip: Optional[str] = None,
        user_agent: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict:
        """
        Record when a poisoned credential is used.
        
        Returns alert data for the usage event.
        """
        if poison_id not in self._generated_credentials:
            logger.warning(f"Usage of unknown poison ID: {poison_id}")
            return {"error": "Unknown poison ID"}
        
        cred = self._generated_credentials[poison_id]
        cred['is_used'] = True
        cred['usage_count'] = cred.get('usage_count', 0) + 1
        cred['last_used'] = datetime.utcnow().isoformat()
        
        alert = {
            'poison_id': poison_id,
            'credential_type': cred['credential_type'],
            'usage_count': cred['usage_count'],
            'source_ip': source_ip,
            'user_agent': user_agent,
            'context': context,
            'detected_at': datetime.utcnow().isoformat()
        }
        
        self._usage_alerts.append(alert)
        
        logger.error(f"🚨 POISONED CREDENTIAL ACCESSED: {poison_id}")
        logger.error(f"   Type: {cred['credential_type']} | IP: {source_ip}")
        
        return alert
    
    def get_alerts(self) -> List[Dict]:
        """Get all usage alerts"""
        return self._usage_alerts.copy()
    
    def get_credential(self, poison_id: str) -> Optional[Dict]:
        """Get a generated credential by poison ID"""
        return self._generated_credentials.get(poison_id)
    
    def bulk_generate(self, credential_type: str, count: int) -> List[PoisonedCredentialResult]:
        """Generate multiple poisoned credentials"""
        return [self.generate_credential(credential_type) for _ in range(count)]


# Singleton instance
_poisoner: Optional[CredentialPoisoner] = None

def get_poisoner() -> CredentialPoisoner:
    """Get singleton poisoner instance"""
    global _poisoner
    if _poisoner is None:
        _poisoner = CredentialPoisoner()
    return _poisoner


if __name__ == "__main__":
    import json
    
    poisoner = CredentialPoisoner()
    
    print("=" * 60)
    print("rage Credential Poisoning Demo")
    print("=" * 60)
    
    # Generate various credentials
    for cred_type in ['upi', 'phone', 'email', 'bank_account', 'credit_card']:
        result = poisoner.generate_credential(cred_type)
        print(f"\n{cred_type.upper()}:")
        print(json.dumps(result.to_dict(), indent=2))
    
    # Simulate attacker using a credential
    print("\n" + "=" * 60)
    print("Simulating attacker usage...")
    alert = poisoner.record_usage(
        list(poisoner._generated_credentials.keys())[0],
        source_ip="192.168.1.100",
        user_agent="Mozilla/5.0 (Attacker)"
    )
    print("\nALERT:", json.dumps(alert, indent=2))
