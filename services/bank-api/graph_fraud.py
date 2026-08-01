"""
rage Graph Fraud Mapper
=========================
Detects fraud rings and synthetic identities using graph analytics.

Features:
- Builds transaction graph (users, devices, IPs, recipients)
- Detects fraud rings (users sharing devices/IPs)
- Detects synthetic identities (users with unusual patterns)
- Provides risk scores for users based on graph position

Based on FortiFi's graph_fraud_mapper.py with adaptations for rage.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Set, Optional, Tuple
from collections import defaultdict

logger = logging.getLogger("rage.graph_fraud")

# Try to import networkx, install if not available
try:
    import networkx as nx
except ImportError:
    import os
    os.system("pip install networkx")
    import networkx as nx


class FraudGraphAnalyzer:
    """
    Graph-based fraud detection using NetworkX.
    
    Builds a directed multigraph with:
    - User nodes
    - Device nodes
    - IP nodes
    - Recipient (UPI) nodes
    
    Edges represent relationships (used_device, used_ip, sent_to, etc.)
    """
    
    def __init__(self):
        self.G = nx.MultiDiGraph()
        self.fraud_rings: List[Set[str]] = []
        self.synthetic_identities: List[str] = []
        self.user_risk_scores: Dict[str, float] = {}
        self.last_analysis_time: Optional[datetime] = None
        
    def build_graph_from_transactions(self, transactions: List[Dict[str, Any]]):
        """
        Build graph from transaction list.
        
        Each transaction should have:
        - user_id or sender_id
        - transaction_id
        - amount
        - receiver_upi_id
        - device_fingerprint (optional)
        - ip_address (optional)
        - timestamp
        """
        logger.info(f"📊 Building fraud graph from {len(transactions)} transactions...")
        
        for tx in transactions:
            user_id = tx.get('user_id') or tx.get('sender_id')
            tx_id = tx.get('transaction_id') or tx.get('id')
            amount = tx.get('amount', 0)
            receiver = tx.get('receiver_upi_id', '')
            device = tx.get('device_fingerprint', '')
            ip = tx.get('ip_address', '')
            timestamp = tx.get('timestamp', datetime.utcnow().isoformat())
            
            if not user_id:
                continue
            
            # Add user node
            if not self.G.has_node(user_id):
                self.G.add_node(user_id, type='user', risk_score=0)
            
            # Add transaction node
            self.G.add_node(tx_id, type='transaction', amount=amount, timestamp=timestamp)
            self.G.add_edge(user_id, tx_id, relation='initiated', amount=amount)
            
            # Add receiver node and edge
            if receiver:
                if not self.G.has_node(receiver):
                    self.G.add_node(receiver, type='recipient')
                self.G.add_edge(tx_id, receiver, relation='sent_to', amount=amount)
                self.G.add_edge(user_id, receiver, relation='transacted_with', amount=amount)
            
            # Add device node and edge (crucial for ring detection)
            if device:
                if not self.G.has_node(device):
                    self.G.add_node(device, type='device')
                self.G.add_edge(user_id, device, relation='used_device')
            
            # Add IP node and edge
            if ip:
                if not self.G.has_node(ip):
                    self.G.add_node(ip, type='ip')
                self.G.add_edge(user_id, ip, relation='used_ip')
        
        logger.info(f"   Graph built: {self.G.number_of_nodes()} nodes, {self.G.number_of_edges()} edges")
    
    def detect_fraud_rings(self, min_ring_size: int = 2) -> List[Set[str]]:
        """
        Detect fraud rings as groups of users sharing devices or IPs.
        
        A fraud ring is a group of users who:
        - Share the same device fingerprint, OR
        - Share the same IP address
        
        Returns list of user sets representing rings.
        """
        logger.info("🔍 Detecting fraud rings...")
        
        rings = []
        
        # Get all device and IP nodes
        device_nodes = [n for n, d in self.G.nodes(data=True) if d.get('type') == 'device']
        ip_nodes = [n for n, d in self.G.nodes(data=True) if d.get('type') == 'ip']
        
        # Find users sharing devices
        for device in device_nodes:
            users = set()
            for predecessor in self.G.predecessors(device):
                if self.G.nodes[predecessor].get('type') == 'user':
                    users.add(predecessor)
            
            if len(users) >= min_ring_size:
                rings.append(users)
                logger.warning(f"   🚨 Device ring: {len(users)} users share device {device[:8]}...")
        
        # Find users sharing IPs (less reliable, but still useful)
        for ip in ip_nodes:
            users = set()
            for predecessor in self.G.predecessors(ip):
                if self.G.nodes[predecessor].get('type') == 'user':
                    users.add(predecessor)
            
            if len(users) >= min_ring_size + 1:  # Higher threshold for IP
                rings.append(users)
                logger.warning(f"   🚨 IP ring: {len(users)} users share IP {ip}")
        
        # Deduplicate rings
        unique_rings = []
        seen = set()
        for ring in rings:
            ring_key = tuple(sorted(ring))
            if ring_key not in seen:
                unique_rings.append(ring)
                seen.add(ring_key)
        
        self.fraud_rings = unique_rings
        logger.info(f"   Found {len(unique_rings)} fraud rings")
        
        return unique_rings
    
    def detect_synthetic_identities(
        self, 
        min_recipients: int = 5, 
        min_diversity: int = 3
    ) -> List[str]:
        """
        Detect synthetic identities - users with unusual transaction patterns.
        
        Synthetic identity signs:
        - High number of unique recipients
        - Transactions to many different types of recipients
        - Abnormally high transaction velocity
        
        Returns list of suspicious user IDs.
        """
        logger.info("🔍 Detecting synthetic identities...")
        
        synthetic = []
        user_nodes = [n for n, d in self.G.nodes(data=True) if d.get('type') == 'user']
        
        for user in user_nodes:
            # Count unique recipients
            recipients = set()
            tx_count = 0
            
            for edge_target in self.G.successors(user):
                edge_data = self.G.get_edge_data(user, edge_target)
                for key, data in edge_data.items():
                    if data.get('relation') == 'transacted_with':
                        recipients.add(edge_target)
                    if data.get('relation') == 'initiated':
                        tx_count += 1
            
            # High recipient diversity is suspicious
            if len(recipients) >= min_recipients and len(recipients) > min_diversity:
                synthetic.append(user)
                logger.warning(f"   🚨 Synthetic ID suspect: {user} ({len(recipients)} unique recipients, {tx_count} txs)")
        
        self.synthetic_identities = synthetic
        logger.info(f"   Found {len(synthetic)} synthetic identity suspects")
        
        return synthetic
    
    def calculate_graph_metrics(self) -> Dict[str, Any]:
        """
        Calculate advanced graph metrics for deeper fraud insights.
        
        Metrics:
        - PageRank: Measures node importance/influence (High = Central Hub/Mule)
        - Betweenness Centrality: Measures control over flow (High = Bridge/Broker)
        - Degree Centrality: Number of direct connections (High = Spammer/Synthetic)
        """
        logger.info("📊 Calculating advanced graph metrics...")
        
        if self.G.number_of_nodes() == 0:
            return {}
            
        # PageRank (Node Importance)
        try:
            pagerank = nx.pagerank(self.G, alpha=0.85)
        except:
            pagerank = {}
            
        # Betweenness Centrality (Bridge Detection) - expensive, so limit k if needed
        try:
            # Use k=None for exact, or k=100 for approximation on large graphs
            betweenness = nx.betweenness_centrality(self.G, k=None) 
        except:
            betweenness = {}
            
        # Degree Centrality (Connectivity)
        try:
            degree = nx.degree_centrality(self.G)
        except:
            degree = {}
            
        return {
            'pagerank': pagerank,
            'betweenness': betweenness,
            'degree': degree
        }
    
    def calculate_user_risk_scores(self) -> Dict[str, float]:
        """
        Calculate risk scores for users based on graph position.
        
        Risk factors:
        - In a fraud ring: +50
        - Synthetic identity: +40
        - Connected to flagged recipients: +20
        - High transaction velocity: +20
        - Uses multiple devices: +10
        """
        logger.info("📊 Calculating user risk scores from graph...")
        
        # Ensure we have analysis results
        if not self.fraud_rings:
            self.detect_fraud_rings()
        if not self.synthetic_identities:
            self.detect_synthetic_identities()
        
        user_nodes = [n for n, d in self.G.nodes(data=True) if d.get('type') == 'user']
        
        for user in user_nodes:
            score = 0
            
            # Check if in a fraud ring
            for ring in self.fraud_rings:
                if user in ring:
                    score += 50
                    break
            
            # Check if synthetic identity
            if user in self.synthetic_identities:
                score += 40
            
            # Check device count
            devices = [
                n for n in self.G.successors(user)
                if self.G.nodes[n].get('type') == 'device'
            ]
            if len(devices) > 2:
                score += 10 * (len(devices) - 2)
            
            # ---------------------------------------------------------
            # Advanced Graph Metrics Integration
            # ---------------------------------------------------------
            metrics = self.calculate_graph_metrics()
            
            # High PageRank = Central Hub (Potential Money Mule)
            pr = metrics.get('pagerank', {}).get(user, 0)
            if pr > 0.05:  # Threshold depends on graph size
                score += 20
                
            # High Betweenness = Bridge/Broker (Connector between rings)
            bc = metrics.get('betweenness', {}).get(user, 0)
            if bc > 0.01:
                score += 15
            # ---------------------------------------------------------
            
            # Normalize to 0-100
            self.user_risk_scores[user] = min(100, score)
        
        logger.info(f"   Calculated scores for {len(self.user_risk_scores)} users")
        
        return self.user_risk_scores
    
    def get_user_risk(self, user_id: str) -> Dict[str, Any]:
        """
        Get detailed risk information for a user.
        """
        if user_id not in self.user_risk_scores:
            self.calculate_user_risk_scores()
        
        in_ring = any(user_id in ring for ring in self.fraud_rings)
        is_synthetic = user_id in self.synthetic_identities
        
        # Get connected users through devices
        connected_users = set()
        for device in self.G.successors(user_id):
            if self.G.nodes.get(device, {}).get('type') == 'device':
                for connected in self.G.predecessors(device):
                    if self.G.nodes.get(connected, {}).get('type') == 'user' and connected != user_id:
                        connected_users.add(connected)
        
        return {
            'user_id': user_id,
            'graph_risk_score': self.user_risk_scores.get(user_id, 0),
            'in_fraud_ring': in_ring,
            'is_synthetic_identity': is_synthetic,
            'connected_users': list(connected_users),
            'connected_user_count': len(connected_users),
            'analysis_timestamp': self.last_analysis_time.isoformat() if self.last_analysis_time else None
        }
    
    def run_full_analysis(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run complete fraud analysis.
        """
        logger.info("═" * 60)
        logger.info("🔬 Running full graph fraud analysis...")
        
        self.build_graph_from_transactions(transactions)
        rings = self.detect_fraud_rings()
        synthetic = self.detect_synthetic_identities()
        scores = self.calculate_user_risk_scores()
        
        self.last_analysis_time = datetime.utcnow()
        
        high_risk_users = [u for u, s in scores.items() if s >= 50]
        
        logger.info("═" * 60)
        logger.info(f"📊 Analysis complete:")
        logger.info(f"   Fraud rings: {len(rings)}")
        logger.info(f"   Synthetic IDs: {len(synthetic)}")
        logger.info(f"   High-risk users: {len(high_risk_users)}")
        
        return {
            'fraud_rings': [list(r) for r in rings],
            'synthetic_identities': synthetic,
            'high_risk_users': high_risk_users,
            'total_users_analyzed': len(scores),
            'timestamp': self.last_analysis_time.isoformat()
        }
    
    def export_graph(self, filepath: str):
        """Export graph to GraphML for visualization."""
        nx.write_graphml(self.G, filepath)
        logger.info(f"📁 Graph exported to {filepath}")


# Global analyzer instance
_analyzer: Optional[FraudGraphAnalyzer] = None

def get_fraud_graph_analyzer() -> FraudGraphAnalyzer:
    """Get or create the global fraud graph analyzer."""
    global _analyzer
    if _analyzer is None:
        _analyzer = FraudGraphAnalyzer()
    return _analyzer


# Example usage and testing
if __name__ == "__main__":
    import json
    
    # Sample transactions
    transactions = [
        {'user_id': 'user1', 'transaction_id': 'tx1', 'amount': 100, 'receiver_upi_id': 'bob@upi', 'device_fingerprint': 'DEVICE_A', 'ip_address': '192.168.1.1'},
        {'user_id': 'user2', 'transaction_id': 'tx2', 'amount': 200, 'receiver_upi_id': 'charlie@upi', 'device_fingerprint': 'DEVICE_A', 'ip_address': '192.168.1.2'},  # Same device!
        {'user_id': 'user3', 'transaction_id': 'tx3', 'amount': 300, 'receiver_upi_id': 'dave@upi', 'device_fingerprint': 'DEVICE_A', 'ip_address': '192.168.1.3'},  # Same device!
        {'user_id': 'user4', 'transaction_id': 'tx4', 'amount': 400, 'receiver_upi_id': 'eve@upi', 'device_fingerprint': 'DEVICE_B', 'ip_address': '192.168.1.1'},
        {'user_id': 'user5', 'transaction_id': 'tx5', 'amount': 500, 'receiver_upi_id': 'frank@upi', 'device_fingerprint': 'DEVICE_C', 'ip_address': '10.0.0.1'},
    ]
    
    # Add more transactions for user5 to make it look synthetic
    for i in range(10):
        transactions.append({
            'user_id': 'user5',
            'transaction_id': f'tx5_{i}',
            'amount': 100 + i * 10,
            'receiver_upi_id': f'recipient_{i}@upi',
            'device_fingerprint': 'DEVICE_C',
            'ip_address': '10.0.0.1'
        })
    
    analyzer = FraudGraphAnalyzer()
    result = analyzer.run_full_analysis(transactions)
    
    print("\n📊 Analysis Result:")
    print(json.dumps(result, indent=2))
    
    print("\n👤 User1 Risk:")
    print(json.dumps(analyzer.get_user_risk('user1'), indent=2))
    
    print("\n👤 User5 Risk:")
    print(json.dumps(analyzer.get_user_risk('user5'), indent=2))
