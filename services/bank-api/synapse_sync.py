"""
rage SynapseSync - Federated Fraud Pattern Sharing
=====================================================
Local implementation for hackathon demo.
Enables pattern propagation across simulated institutions.
"""

import hashlib
import json
import secrets
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger("rage.synapse")


@dataclass
class FraudPatternData:
    """Fraud pattern for sharing"""
    pattern_id: str
    pattern_type: str
    pattern_hash: str
    embedding: Dict[str, Any]
    institution_hash: str
    severity: str
    created_at: datetime
    
    def to_dict(self) -> Dict:
        return {
            "pattern_id": self.pattern_id,
            "pattern_type": self.pattern_type,
            "pattern_hash": self.pattern_hash,
            "embedding": self.embedding,
            "institution_hash": self.institution_hash,
            "severity": self.severity,
            "created_at": self.created_at.isoformat()
        }


class SynapseSyncManager:
    """
    Local federated learning coordinator.
    
    In production, this would connect to a distributed network.
    For demo, simulates pattern sharing between institutions.
    """
    
    INSTITUTION_ID = "rage_BANK"
    
    def __init__(self):
        self._local_patterns: Dict[str, Dict] = {}
        self._received_patterns: Dict[str, Dict] = {}
        self._propagation_log: List[Dict] = []
        
        # Simulated other institutions
        self._simulated_institutions = [
            "BANK_ALPHA",
            "BANK_BETA",
            "CREDIT_UNION_1",
            "FINTECH_A"
        ]
        
    def propagate_pattern(
        self,
        pattern_type: str,
        pattern_data: Dict[str, Any],
        severity: str = "MEDIUM"
    ) -> FraudPatternData:
        """
        Propagate a fraud pattern to the federated network.
        
        Args:
            pattern_type: Type of pattern (phantom_trigger, ring_detected, etc.)
            pattern_data: Pattern embedding/features
            severity: LOW, MEDIUM, HIGH, CRITICAL
            
        Returns:
            FraudPatternData representing the propagated pattern
        """
        pattern_id = f"PAT-{secrets.token_hex(8).upper()}"
        
        # Hash the pattern data (anonymize)
        pattern_hash = hashlib.sha256(
            json.dumps(pattern_data, sort_keys=True).encode()
        ).hexdigest()
        
        # Hash institution ID for privacy
        institution_hash = hashlib.sha256(
            self.INSTITUTION_ID.encode()
        ).hexdigest()[:16]
        
        pattern = FraudPatternData(
            pattern_id=pattern_id,
            pattern_type=pattern_type,
            pattern_hash=pattern_hash,
            embedding=pattern_data,
            institution_hash=institution_hash,
            severity=severity,
            created_at=datetime.utcnow()
        )
        
        self._local_patterns[pattern_id] = pattern.to_dict()
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # PERSIST TO DATABASE
        # ═══════════════════════════════════════════════════════════════════════════════
        try:
            import models
            import database
            db = next(database.get_db())
            
            db_pattern = models.FraudPattern(
                pattern_type=pattern_type,
                pattern_hash=pattern_hash,
                severity=severity,
                institution_hash=institution_hash,
                occurrence_count=1
            )
            db.add(db_pattern)
            db.commit()
            logger.info(f"💾 Saved pattern {pattern_id} to database")
        except Exception as e:
            logger.warning(f"Could not save pattern to DB: {e}")
        
        # Log propagation
        self._propagation_log.append({
            'pattern_id': pattern_id,
            'pattern_type': pattern_type,
            'severity': severity,
            'propagated_at': datetime.utcnow().isoformat(),
            'recipients': self._simulated_institutions
        })
        
        logger.info(f"📡 Propagated pattern {pattern_id} ({pattern_type}) to federated network")
        
        return pattern
    
    def receive_patterns(
        self,
        pattern_type: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[FraudPatternData]:
        """
        Receive patterns from the federated network.
        
        For demo, generates simulated patterns from other institutions.
        """
        # Simulate receiving patterns from other banks
        simulated = self._generate_simulated_patterns()
        
        patterns = list(self._received_patterns.values()) + simulated
        
        # Filter by type if specified
        if pattern_type:
            patterns = [p for p in patterns if p.get('pattern_type') == pattern_type]
        
        # Filter by date if specified
        if since:
            patterns = [
                p for p in patterns 
                if datetime.fromisoformat(p['created_at']) >= since
            ]
        
        return [
            FraudPatternData(**{
                **p,
                'created_at': datetime.fromisoformat(p['created_at'])
            })
            for p in patterns
        ]
    
    def _generate_simulated_patterns(self) -> List[Dict]:
        """Generate simulated patterns from other institutions"""
        import random
        
        pattern_types = [
            'phantom_trigger',
            'ring_detected',
            'synthetic_id',
            'velocity_anomaly',
            'device_compromise'
        ]
        
        simulated = []
        for _ in range(3):  # Generate 3 random patterns
            institution = random.choice(self._simulated_institutions)
            
            simulated.append({
                'pattern_id': f"EXT-{secrets.token_hex(6).upper()}",
                'pattern_type': random.choice(pattern_types),
                'pattern_hash': secrets.token_hex(32),
                'embedding': {
                    'feature_vector': [random.random() for _ in range(5)],
                    'confidence': random.uniform(0.7, 0.99)
                },
                'institution_hash': hashlib.sha256(institution.encode()).hexdigest()[:16],
                'severity': random.choice(['LOW', 'MEDIUM', 'HIGH']),
                'created_at': datetime.utcnow().isoformat()
            })
        
        return simulated
    
    def update_local_model(
        self,
        patterns: List[FraudPatternData]
    ) -> Dict[str, Any]:
        """
        Update local model with received patterns.
        
        Returns summary of model update.
        """
        # Store received patterns
        for pattern in patterns:
            self._received_patterns[pattern.pattern_id] = pattern.to_dict()
        
        update_summary = {
            'patterns_received': len(patterns),
            'pattern_types': list(set(p.pattern_type for p in patterns)),
            'model_version': datetime.utcnow().isoformat(),
            'status': 'updated'
        }
        
        logger.info(f"🔄 Updated local model with {len(patterns)} patterns")
        return update_summary
    
    def get_network_stats(self) -> Dict[str, Any]:
        """Get federated network statistics"""
        return {
            'institution_id': self.INSTITUTION_ID,
            'local_patterns': len(self._local_patterns),
            'received_patterns': len(self._received_patterns),
            'propagations': len(self._propagation_log),
            'connected_institutions': len(self._simulated_institutions),
            'network_status': 'connected'
        }
    
    def get_propagation_log(self) -> List[Dict]:
        """Get history of pattern propagations"""
        return self._propagation_log.copy()


# Singleton instance
_synapse_manager: Optional[SynapseSyncManager] = None

def get_synapse_manager() -> SynapseSyncManager:
    """Get singleton SynapseSync manager"""
    global _synapse_manager
    if _synapse_manager is None:
        _synapse_manager = SynapseSyncManager()
    return _synapse_manager


if __name__ == "__main__":
    manager = SynapseSyncManager()
    
    print("=" * 60)
    print("rage SynapseSync Demo")
    print("=" * 60)
    
    # Propagate a pattern
    pattern = manager.propagate_pattern(
        pattern_type='phantom_trigger',
        pattern_data={
            'attacker_upi_pattern': 'attacker*@upi',
            'attack_vector': 'MITM',
            'confidence': 0.95
        },
        severity='HIGH'
    )
    print(f"\nPropagated: {json.dumps(pattern.to_dict(), indent=2)}")
    
    # Receive patterns
    received = manager.receive_patterns()
    print(f"\nReceived {len(received)} patterns from network")
    
    # Update model
    update = manager.update_local_model(received)
    print(f"\nModel update: {json.dumps(update, indent=2)}")
    
    # Stats
    stats = manager.get_network_stats()
    print(f"\nNetwork stats: {json.dumps(stats, indent=2)}")
