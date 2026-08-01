"""
rage Neo4j Graph Service
===========================
Real graph database integration for fraud ring detection and pattern storage.
Replaces in-memory NetworkX with persistent Neo4j Aura.
"""

import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("rage.neo4j")

# Neo4j Configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")


class Neo4jGraphService:
    """
    Neo4j-backed graph service for fraud detection.
    
    Stores:
    - Users (nodes)
    - Devices (nodes)
    - Transactions (edges between users)
    - Fraud patterns (nodes with embeddings)
    """
    
    def __init__(self):
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(
                NEO4J_URI,
                auth=(NEO4J_USER, NEO4J_PASSWORD)
            )
            self._verify_connection()
            logger.info(f"🔗 Connected to Neo4j at {NEO4J_URI}")
        except Exception as e:
            logger.error(f"❌ Neo4j connection failed: {e}")
            self.driver = None
    
    def _verify_connection(self):
        """Test the connection."""
        with self.driver.session() as session:
            result = session.run("RETURN 1 AS test")
            record = result.single()
            if record["test"] != 1:
                raise Exception("Connection verification failed")
    
    def close(self):
        """Close the driver connection."""
        if self.driver:
            self.driver.close()
    
    # =========================================================================
    # USER GRAPH OPERATIONS
    # =========================================================================
    
    def create_user_node(self, user_id: str, email: str, metadata: Dict = None) -> bool:
        """Create or update a user node."""
        if not self.driver:
            return False
        
        query = """
        MERGE (u:User {user_id: $user_id})
        SET u.email = $email,
            u.updated_at = datetime(),
            u += $metadata
        RETURN u
        """
        try:
            with self.driver.session() as session:
                session.run(query, user_id=user_id, email=email, metadata=metadata or {})
            return True
        except Exception as e:
            logger.error(f"Failed to create user node: {e}")
            return False
    
    def create_device_node(self, device_fingerprint: str, is_emulator: bool = False) -> bool:
        """Create or update a device node."""
        if not self.driver:
            return False
        
        query = """
        MERGE (d:Device {fingerprint: $fingerprint})
        SET d.is_emulator = $is_emulator,
            d.last_seen = datetime()
        RETURN d
        """
        try:
            with self.driver.session() as session:
                session.run(query, fingerprint=device_fingerprint, is_emulator=is_emulator)
            return True
        except Exception as e:
            logger.error(f"Failed to create device node: {e}")
            return False
    
    def link_user_to_device(self, user_id: str, device_fingerprint: str) -> bool:
        """Create USES_DEVICE relationship."""
        if not self.driver:
            return False
        
        query = """
        MATCH (u:User {user_id: $user_id})
        MERGE (d:Device {fingerprint: $fingerprint})
        MERGE (u)-[r:USES_DEVICE]->(d)
        SET r.last_used = datetime()
        RETURN r
        """
        try:
            with self.driver.session() as session:
                session.run(query, user_id=user_id, fingerprint=device_fingerprint)
            return True
        except Exception as e:
            logger.error(f"Failed to link user to device: {e}")
            return False
    
    def record_transaction(
        self,
        sender_id: str,
        receiver_id: str,
        amount: float,
        fraud_score: float,
        is_blocked: bool = False
    ) -> bool:
        """Record a transaction as an edge in the graph."""
        if not self.driver:
            return False
        
        query = """
        MATCH (sender:User {user_id: $sender_id})
        MATCH (receiver:User {user_id: $receiver_id})
        CREATE (sender)-[t:SENT_MONEY {
            amount: $amount,
            fraud_score: $fraud_score,
            is_blocked: $is_blocked,
            timestamp: datetime()
        }]->(receiver)
        RETURN t
        """
        try:
            with self.driver.session() as session:
                session.run(
                    query,
                    sender_id=sender_id,
                    receiver_id=receiver_id,
                    amount=amount,
                    fraud_score=fraud_score,
                    is_blocked=is_blocked
                )
            return True
        except Exception as e:
            logger.error(f"Failed to record transaction: {e}")
            return False
    
    # =========================================================================
    # FRAUD RING DETECTION
    # =========================================================================
    
    def detect_fraud_rings(self, min_shared_devices: int = 2) -> List[Dict]:
        """
        Detect fraud rings: users sharing the same device.
        Returns list of rings with user IDs and shared devices.
        """
        if not self.driver:
            return []
        
        query = """
        MATCH (u1:User)-[:USES_DEVICE]->(d:Device)<-[:USES_DEVICE]-(u2:User)
        WHERE u1.user_id < u2.user_id
        WITH d, COLLECT(DISTINCT u1) + COLLECT(DISTINCT u2) AS users
        WHERE SIZE(users) >= $min_users
        RETURN d.fingerprint AS device, 
               [u IN users | u.email] AS user_emails,
               SIZE(users) AS ring_size
        ORDER BY ring_size DESC
        """
        try:
            with self.driver.session() as session:
                result = session.run(query, min_users=min_shared_devices)
                rings = []
                for record in result:
                    rings.append({
                        "device": record["device"],
                        "users": record["user_emails"],
                        "ring_size": record["ring_size"]
                    })
                return rings
        except Exception as e:
            logger.error(f"Failed to detect fraud rings: {e}")
            return []
    
    def get_user_risk_score(self, user_id: str) -> Dict[str, Any]:
        """Calculate user risk based on graph relationships."""
        if not self.driver:
            return {"risk_score": 0, "factors": []}
        
        query = """
        MATCH (u:User {user_id: $user_id})
        OPTIONAL MATCH (u)-[:USES_DEVICE]->(d:Device)
        OPTIONAL MATCH (u)-[t:SENT_MONEY]->()
        OPTIONAL MATCH (other:User)-[:USES_DEVICE]->(d)
        WHERE other.user_id <> u.user_id
        RETURN 
            COUNT(DISTINCT d) AS device_count,
            COUNT(DISTINCT t) AS transaction_count,
            AVG(t.fraud_score) AS avg_fraud_score,
            COUNT(DISTINCT other) AS shared_device_users
        """
        try:
            with self.driver.session() as session:
                result = session.run(query, user_id=user_id)
                record = result.single()
                
                if not record:
                    return {"risk_score": 0, "factors": []}
                
                risk_score = 0
                factors = []
                
                # Multiple devices = risk
                if record["device_count"] > 2:
                    risk_score += 20
                    factors.append(f"Uses {record['device_count']} devices")
                
                # Shared device users = fraud ring risk
                if record["shared_device_users"] > 0:
                    risk_score += 30 * record["shared_device_users"]
                    factors.append(f"Shares device with {record['shared_device_users']} users")
                
                # High average fraud score
                if record["avg_fraud_score"] and record["avg_fraud_score"] > 50:
                    risk_score += record["avg_fraud_score"] * 0.5
                    factors.append(f"Avg fraud score: {record['avg_fraud_score']:.1f}")
                
                return {
                    "risk_score": min(100, risk_score),
                    "factors": factors,
                    "device_count": record["device_count"],
                    "transaction_count": record["transaction_count"]
                }
        except Exception as e:
            logger.error(f"Failed to get user risk: {e}")
            return {"risk_score": 0, "factors": []}
    
    # =========================================================================
    # FRAUD PATTERN STORAGE (for Synapse)
    # =========================================================================
    
    def store_fraud_pattern(
        self,
        pattern_type: str,
        pattern_hash: str,
        embedding: List[float],
        source_institution: str = "rage"
    ) -> bool:
        """Store a fraud pattern for federated sharing."""
        if not self.driver:
            return False
        
        query = """
        MERGE (p:FraudPattern {pattern_hash: $pattern_hash})
        SET p.pattern_type = $pattern_type,
            p.embedding = $embedding,
            p.source = $source,
            p.created_at = datetime()
        RETURN p
        """
        try:
            with self.driver.session() as session:
                session.run(
                    query,
                    pattern_hash=pattern_hash,
                    pattern_type=pattern_type,
                    embedding=embedding,
                    source=source_institution
                )
            logger.info(f"📊 Stored fraud pattern: {pattern_type}")
            return True
        except Exception as e:
            logger.error(f"Failed to store fraud pattern: {e}")
            return False
    
    def get_fraud_patterns(self, pattern_type: Optional[str] = None) -> List[Dict]:
        """Retrieve stored fraud patterns."""
        if not self.driver:
            return []
        
        query = """
        MATCH (p:FraudPattern)
        """
        if pattern_type:
            query += "WHERE p.pattern_type = $pattern_type\n"
        query += """
        RETURN p.pattern_hash AS hash,
               p.pattern_type AS type,
               p.source AS source,
               p.created_at AS created
        ORDER BY p.created_at DESC
        LIMIT 100
        """
        try:
            with self.driver.session() as session:
                result = session.run(query, pattern_type=pattern_type)
                return [dict(record) for record in result]
        except Exception as e:
            logger.error(f"Failed to get fraud patterns: {e}")
            return []
    
    # =========================================================================
    # ANALYTICS
    # =========================================================================
    
    def get_graph_stats(self) -> Dict[str, Any]:
        """Get overall graph statistics."""
        if not self.driver:
            return {}
        
        query = """
        MATCH (u:User) WITH COUNT(u) AS users
        MATCH (d:Device) WITH users, COUNT(d) AS devices
        MATCH ()-[t:SENT_MONEY]->() WITH users, devices, COUNT(t) AS transactions
        MATCH (p:FraudPattern) WITH users, devices, transactions, COUNT(p) AS patterns
        RETURN users, devices, transactions, patterns
        """
        try:
            with self.driver.session() as session:
                result = session.run(query)
                record = result.single()
                return {
                    "total_users": record["users"],
                    "total_devices": record["devices"],
                    "total_transactions": record["transactions"],
                    "fraud_patterns": record["patterns"]
                }
        except Exception as e:
            logger.error(f"Failed to get graph stats: {e}")
            return {}


# Global instance
_neo4j_service: Optional[Neo4jGraphService] = None


def get_neo4j_service() -> Neo4jGraphService:
    """Get or create the global Neo4j service."""
    global _neo4j_service
    if _neo4j_service is None:
        _neo4j_service = Neo4jGraphService()
    return _neo4j_service


# Test connection
if __name__ == "__main__":
    service = Neo4jGraphService()
    if service.driver:
        print("✅ Neo4j connection successful!")
        stats = service.get_graph_stats()
        print(f"📊 Graph stats: {stats}")
    else:
        print("❌ Neo4j connection failed")
