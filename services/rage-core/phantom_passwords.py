"""
rage Phantom Password System
===============================
Creates parallel decoy passwords for breach detection.
When an attacker uses a phantom password:
- No real data is accessed
- Attack is detected and logged
- User is alerted about the breach attempt
"""

import hashlib
import secrets
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger("rage.phantom_password")


class PhantomPasswordManager:
    """
    Manages phantom (decoy) passwords for users.
    
    Phantom passwords:
    - Look like real passwords to attackers
    - Link to no actual data
    - Trigger alerts when used
    - Help identify breach sources
    """
    
    def __init__(self):
        self._phantom_hashes: Dict[str, List[str]] = {}  # user_id -> list of phantom hashes
        self._triggers: List[Dict] = []
        
    def create_phantom_password(
        self,
        user_id: str,
        phantom_password: str
    ) -> Dict:
        """
        Create a phantom password for a user.
        
        Args:
            user_id: User identifier
            phantom_password: The decoy password to set
            
        Returns:
            Confirmation dict with phantom ID
        """
        phantom_hash = self._hash_password(phantom_password)
        phantom_id = f"PHT-{secrets.token_hex(6).upper()}"
        
        if user_id not in self._phantom_hashes:
            self._phantom_hashes[user_id] = []
        
        self._phantom_hashes[user_id].append({
            'phantom_id': phantom_id,
            'hash': phantom_hash,
            'created_at': datetime.utcnow(),
            'trigger_count': 0
        })
        
        logger.info(f"🔐 Phantom password created for user {user_id}: {phantom_id}")
        
        return {
            'phantom_id': phantom_id,
            'user_id': user_id,
            'message': 'Phantom password set. Any use will trigger breach alert.'
        }
    
    def check_password(
        self,
        user_id: str,
        password: str,
        source_ip: Optional[str] = None,
        device_info: Optional[str] = None
    ) -> Tuple[bool, Optional[Dict]]:
        """
        Check if a password is a phantom password.
        
        Args:
            user_id: User identifier
            password: Password to check
            source_ip: Source IP of the attempt
            device_info: Device information
            
        Returns:
            Tuple of (is_phantom, trigger_data if phantom)
        """
        if user_id not in self._phantom_hashes:
            return False, None
        
        password_hash = self._hash_password(password)
        
        for phantom in self._phantom_hashes[user_id]:
            if phantom['hash'] == password_hash:
                # PHANTOM TRIGGERED!
                phantom['trigger_count'] += 1
                phantom['last_trigger'] = datetime.utcnow()
                
                trigger_data = {
                    'phantom_id': phantom['phantom_id'],
                    'user_id': user_id,
                    'source_ip': source_ip,
                    'device_info': device_info,
                    'trigger_count': phantom['trigger_count'],
                    'triggered_at': datetime.utcnow().isoformat()
                }
                
                self._triggers.append(trigger_data)
                
                logger.error("!" * 60)
                logger.error("🚨 PHANTOM PASSWORD TRIGGERED - BREACH DETECTED!")
                logger.error("!" * 60)
                logger.error(f"│ User: {user_id}")
                logger.error(f"│ Phantom ID: {phantom['phantom_id']}")
                logger.error(f"│ Source IP: {source_ip}")
                logger.error(f"│ Device: {device_info}")
                logger.error(f"│ This is attempt #{phantom['trigger_count']}")
                logger.error("!" * 60)
                
                return True, trigger_data
        
        return False, None
    
    def get_user_phantoms(self, user_id: str) -> List[Dict]:
        """Get all phantom passwords for a user (without hashes)"""
        if user_id not in self._phantom_hashes:
            return []
        
        return [
            {
                'phantom_id': p['phantom_id'],
                'created_at': p['created_at'].isoformat(),
                'trigger_count': p['trigger_count'],
                'last_trigger': p.get('last_trigger', {})
            }
            for p in self._phantom_hashes[user_id]
        ]
    
    def get_triggers(self, user_id: Optional[str] = None) -> List[Dict]:
        """Get breach trigger history"""
        if user_id:
            return [t for t in self._triggers if t['user_id'] == user_id]
        return self._triggers.copy()
    
    def remove_phantom(self, user_id: str, phantom_id: str) -> bool:
        """Remove a phantom password"""
        if user_id not in self._phantom_hashes:
            return False
        
        original_count = len(self._phantom_hashes[user_id])
        self._phantom_hashes[user_id] = [
            p for p in self._phantom_hashes[user_id]
            if p['phantom_id'] != phantom_id
        ]
        
        return len(self._phantom_hashes[user_id]) < original_count
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash a password for storage"""
        return hashlib.sha256(password.encode()).hexdigest()


# Singleton instance
_phantom_manager: Optional[PhantomPasswordManager] = None

def get_phantom_manager() -> PhantomPasswordManager:
    """Get singleton phantom password manager"""
    global _phantom_manager
    if _phantom_manager is None:
        _phantom_manager = PhantomPasswordManager()
    return _phantom_manager


if __name__ == "__main__":
    import json
    
    manager = PhantomPasswordManager()
    
    print("=" * 60)
    print("rage Phantom Password Demo")
    print("=" * 60)
    
    # Create phantom password
    result = manager.create_phantom_password('user123', 'decoy_password123')
    print(f"\nCreated: {json.dumps(result, indent=2)}")
    
    # Check real password (should not trigger)
    is_phantom, data = manager.check_password('user123', 'real_password', '1.2.3.4')
    print(f"\nReal password check: is_phantom={is_phantom}")
    
    # Check phantom password (should trigger)
    is_phantom, data = manager.check_password('user123', 'decoy_password123', '5.6.7.8', 'Chrome/Windows')
    print(f"\nPhantom password check: is_phantom={is_phantom}")
    if data:
        print(f"Trigger data: {json.dumps(data, indent=2)}")
    
    print(f"\nTotal triggers: {len(manager.get_triggers())}")
