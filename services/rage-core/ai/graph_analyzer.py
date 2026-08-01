"""
rage Graph-Based Fraud Mapping Engine
========================================
Discovers fraud rings, synthetic identities, and anomalous transaction patterns
using advanced graph analytics with NetworkX.

Copied from FortiFi with Neo4j dependency removed for standalone operation.
"""

import networkx as nx
from datetime import datetime, timedelta
from typing import Dict, Any, List, Set, Optional
import logging

logger = logging.getLogger("rage.ai.graph")


class FraudGraphAnalyzer:
    """
    Graph-based fraud detection using NetworkX.
    
    Detects:
    - Fraud rings (users sharing devices/IPs)
    - Synthetic identities (high connectivity patterns)
    - Coordinated schemes (clustered behavior)
    """
    
    def __init__(self):
        """Initialize with in-memory graph (no external dependencies)"""
        self.G = nx.MultiDiGraph()  # Directed multigraph for rich relationship modeling
        self._fraud_rings: List[Set[str]] = []
        self._synthetic_identities: List[str] = []
        
    def build_transaction_graph(self, transactions: List[Dict[str, Any]]):
        """
        Builds or updates the in-memory transaction graph from transaction data.
        
        Args:
            transactions: List of transaction dicts with user_id, tx_id, amount, etc.
        """
        for tx in transactions:
            user = tx.get("user_id", "unknown")
            tx_id = tx.get("tx_id", tx.get("reference_id", "unknown"))
            amount = tx.get("amount", 0)
            merchant = tx.get("merchant", tx.get("receiver_upi_id", "Unknown"))
            timestamp = tx.get("timestamp", datetime.utcnow().isoformat())

            # Add user and transaction nodes
            self.G.add_node(user, type="user")
            self.G.add_node(tx_id, type="transaction", amount=amount, merchant=merchant, timestamp=timestamp)

            # Add edge: user -> transaction
            self.G.add_edge(user, tx_id, relation="initiated", timestamp=timestamp)

            # Add merchant node and edge
            self.G.add_node(merchant, type="merchant")
            self.G.add_edge(tx_id, merchant, relation="to_merchant", amount=amount)

            # Add device/IP nodes for advanced mapping
            if "device_fingerprint" in tx:
                device = tx["device_fingerprint"]
                self.G.add_node(device, type="device")
                self.G.add_edge(user, device, relation="used_device")
            if "ip" in tx or "ip_address" in tx:
                ip = tx.get("ip") or tx.get("ip_address")
                self.G.add_node(ip, type="ip")
                self.G.add_edge(user, ip, relation="used_ip")
                
        logger.info(f"Graph built: {self.G.number_of_nodes()} nodes, {self.G.number_of_edges()} edges")

    def detect_fraud_rings(self, min_ring_size: int = 3) -> List[Set[str]]:
        """
        Identifies fraud rings as tightly connected user clusters 
        with shared devices, IPs, or merchants.
        
        Args:
            min_ring_size: Minimum users to consider a ring
            
        Returns:
            List of user sets forming potential fraud rings
        """
        user_nodes = [n for n, d in self.G.nodes(data=True) if d.get("type") == "user"]
        device_nodes = [n for n, d in self.G.nodes(data=True) if d.get("type") == "device"]
        ip_nodes = [n for n, d in self.G.nodes(data=True) if d.get("type") == "ip"]

        fraud_rings = []
        
        # Find user clusters sharing devices
        for device in device_nodes:
            users = [u for u in self.G.predecessors(device) if self.G.nodes[u].get("type") == "user"]
            if len(users) >= min_ring_size:
                fraud_rings.append(set(users))
                
        # Find user clusters sharing IPs
        for ip in ip_nodes:
            users = [u for u in self.G.predecessors(ip) if self.G.nodes[u].get("type") == "user"]
            if len(users) >= min_ring_size:
                fraud_rings.append(set(users))

        # Remove duplicates
        unique_rings = []
        seen = set()
        for ring in fraud_rings:
            ring_tuple = tuple(sorted(ring))
            if ring_tuple not in seen:
                unique_rings.append(ring)
                seen.add(ring_tuple)
                
        self._fraud_rings = unique_rings
        logger.info(f"Detected {len(unique_rings)} potential fraud rings")
        return unique_rings

    def detect_synthetic_identities(self, min_tx: int = 5) -> List[str]:
        """
        Flags user nodes with unusually high connectivity or transactional diversity.
        
        Synthetic identities often have:
        - Many transactions to diverse merchants
        - High out-degree in short time
        - Unusual connectivity patterns
        
        Args:
            min_tx: Minimum transactions to consider
            
        Returns:
            List of suspicious user IDs
        """
        synthetic_users = []
        
        for node, data in self.G.nodes(data=True):
            if data.get("type") == "user":
                out_edges = list(self.G.out_edges(node, data=True))
                if len(out_edges) >= min_tx:
                    merchants = set()
                    for _, tx, edge_data in out_edges:
                        if self.G.nodes[tx].get("type") == "transaction":
                            merchant = self.G.nodes[tx].get("merchant")
                            if merchant:
                                merchants.add(merchant)
                    # High diversity threshold
                    if len(merchants) > 3:
                        synthetic_users.append(node)
                        
        self._synthetic_identities = synthetic_users
        logger.info(f"Detected {len(synthetic_users)} potential synthetic identities")
        return synthetic_users

    def calculate_centrality_metrics(self) -> Dict[str, Dict[str, float]]:
        """
        Calculate centrality metrics for fraud detection.
        
        Returns:
            Dict with degree, betweenness, pagerank, and eigenvector centrality
        """
        user_nodes = [n for n, d in self.G.nodes(data=True) if d.get("type") == "user"]
        subgraph = self.G.subgraph(user_nodes).copy()
        
        # Convert to undirected for some metrics
        undirected = subgraph.to_undirected()
        
        metrics = {
            'degree': dict(nx.degree_centrality(subgraph)),
            'betweenness': dict(nx.betweenness_centrality(subgraph)),
            'pagerank': dict(nx.pagerank(subgraph, max_iter=100)),
        }
        
        # Eigenvector only works on connected graphs
        try:
            metrics['eigenvector'] = dict(nx.eigenvector_centrality(undirected, max_iter=100))
        except:
            metrics['eigenvector'] = {}
            
        return metrics

    def get_high_risk_users(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get users with highest risk based on graph metrics.
        
        Args:
            top_n: Number of top risk users to return
            
        Returns:
            List of user dicts with risk metrics
        """
        metrics = self.calculate_centrality_metrics()
        fraud_ring_users = set()
        for ring in self._fraud_rings:
            fraud_ring_users.update(ring)
            
        users = []
        for user_id in metrics['degree'].keys():
            risk_score = (
                metrics['degree'].get(user_id, 0) * 0.3 +
                metrics['betweenness'].get(user_id, 0) * 0.3 +
                metrics['pagerank'].get(user_id, 0) * 0.2 +
                metrics['eigenvector'].get(user_id, 0) * 0.2
            )
            
            # Boost if in fraud ring or synthetic
            if user_id in fraud_ring_users:
                risk_score *= 1.5
            if user_id in self._synthetic_identities:
                risk_score *= 1.3
                
            users.append({
                'user_id': user_id,
                'risk_score': risk_score,
                'in_fraud_ring': user_id in fraud_ring_users,
                'is_synthetic': user_id in self._synthetic_identities,
                'degree_centrality': metrics['degree'].get(user_id, 0),
                'betweenness_centrality': metrics['betweenness'].get(user_id, 0)
            })
            
        users.sort(key=lambda x: x['risk_score'], reverse=True)
        return users[:top_n]

    def get_graph_stats(self) -> Dict[str, Any]:
        """Get summary statistics about the graph"""
        return {
            'total_nodes': self.G.number_of_nodes(),
            'total_edges': self.G.number_of_edges(),
            'user_count': len([n for n, d in self.G.nodes(data=True) if d.get("type") == "user"]),
            'transaction_count': len([n for n, d in self.G.nodes(data=True) if d.get("type") == "transaction"]),
            'device_count': len([n for n, d in self.G.nodes(data=True) if d.get("type") == "device"]),
            'ip_count': len([n for n, d in self.G.nodes(data=True) if d.get("type") == "ip"]),
            'fraud_ring_count': len(self._fraud_rings),
            'synthetic_identity_count': len(self._synthetic_identities)
        }

    def export_graphml(self, filename: str = "fraud_graph.graphml"):
        """Export the current graph to GraphML for external analysis"""
        nx.write_graphml(self.G, filename)
        logger.info(f"Graph exported to {filename}")
        
    def clear(self):
        """Clear the graph"""
        self.G.clear()
        self._fraud_rings = []
        self._synthetic_identities = []


# Example usage
if __name__ == "__main__":
    analyzer = FraudGraphAnalyzer()
    
    # Sample transactions
    transactions = [
        {"user_id": "user1", "tx_id": "tx1", "amount": 500, "device_fingerprint": "device_A", "ip": "192.168.1.1"},
        {"user_id": "user2", "tx_id": "tx2", "amount": 600, "device_fingerprint": "device_A", "ip": "192.168.1.1"},
        {"user_id": "user3", "tx_id": "tx3", "amount": 700, "device_fingerprint": "device_A", "ip": "192.168.1.2"},
        {"user_id": "user4", "tx_id": "tx4", "amount": 800, "device_fingerprint": "device_B", "ip": "192.168.1.3"},
    ]
    
    analyzer.build_transaction_graph(transactions)
    
    print("Graph Stats:", analyzer.get_graph_stats())
    print("Fraud Rings:", analyzer.detect_fraud_rings(min_ring_size=2))
    print("Synthetic IDs:", analyzer.detect_synthetic_identities(min_tx=1))
    print("High Risk Users:", analyzer.get_high_risk_users(top_n=5))
