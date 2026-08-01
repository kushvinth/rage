"""
rage SynapseSync - Federated Fraud Pattern Sharing
=====================================================
Local implementation for hackathon demo.
Enables pattern propagation across REAL institutions (or manually injected peers).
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
    
    Operates in 'Real Mode': Only accepts patterns explicitly injected or propagated.
    """
    
    INSTITUTION_ID = "rage_BANK"
    
    def __init__(self):
        self._local_patterns: Dict[str, Dict] = {}
        self._received_patterns: Dict[str, Dict] = {}
        self._propagation_log: List[Dict] = []
        self._connected_peers: List[str] = []
        
    def propagate_pattern(
        self,
        pattern_type: str,
        pattern_data: Dict[str, Any],
        severity: str = "MEDIUM"
    ) -> FraudPatternData:
        """
        Propagate a fraud pattern to the federated network.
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
            'recipients': self._connected_peers
        })
        
        logger.info(f"📡 Propagated pattern {pattern_id} ({pattern_type}) to network")
        
        return pattern
    
    def receive_patterns(
        self,
        pattern_type: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[FraudPatternData]:
        """
        Get received patterns (Real data only).
        """
        patterns = list(self._received_patterns.values())
        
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

    def inject_external_pattern(self, pattern_dict: Dict) -> bool:
        """
        Inject a pattern received from an external peer.
        """
        pid = pattern_dict.get('pattern_id')
        if not pid:
            return False
            
        self._received_patterns[pid] = pattern_dict
        logger.info(f"📥 Received external pattern {pid} from {pattern_dict.get('institution_hash', 'unknown')}")
        return True
    
    def update_local_model(
        self,
        patterns: List[FraudPatternData]
    ) -> Dict[str, Any]:
        """
        Update local model with received patterns.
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
            'connected_peers': len(self._connected_peers),
            'network_status': 'active' if self._connected_peers else 'standalone'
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
