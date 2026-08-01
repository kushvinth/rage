import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Graph() {
  return (
    <div>
      <h1>🕸️ Graph Analysis API</h1>
      <p>
        The Graph Analysis API detects fraud rings and suspicious networks by analyzing 
        transaction patterns, device sharing, and account relationships.
      </p>

      <h2>Graph Concepts</h2>
      <table>
        <thead>
          <tr>
            <th>Node Type</th>
            <th>Description</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>User</strong></td>
            <td>Individual account holder</td>
          </tr>
          <tr>
            <td><strong>Device</strong></td>
            <td>Unique device fingerprint</td>
          </tr>
          <tr>
            <td><strong>Merchant</strong></td>
            <td>Payment recipient/merchant</td>
          </tr>
          <tr>
            <td><strong>IP Address</strong></td>
            <td>Network origin point</td>
          </tr>
        </tbody>
      </table>

      <h2>Detection Patterns</h2>
      <ul>
        <li><strong>Shared Device</strong> - Multiple accounts using identical devices</li>
        <li><strong>Ring Structure</strong> - Circular transaction flows (A → B → C → A)</li>
        <li><strong>Bridge Account</strong> - Single account connecting separate networks</li>
        <li><strong>High Connectivity</strong> - Abnormally high transaction diversity</li>
      </ul>

      <h2>Analyze Network</h2>
      <Endpoint
        method="POST"
        path="/graph/analyze"
        description="Analyze the fraud network around a specific user or transaction. Returns suspicious patterns and risk indicators."
        requestBody={{
          fields: [
            { name: 'user_id', type: 'string', required: false, description: 'User ID to analyze (provide this or transaction_id)' },
            { name: 'transaction_id', type: 'string', required: false, description: 'Transaction ID to analyze' },
            { name: 'depth', type: 'integer', required: false, description: 'Analysis depth (default: 2, max: 4)' }
          ]
        }}
        example={{
          body: {
            user_id: "user_abc123",
            depth: 2
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Analysis complete',
            example: {
              analysis_id: "analysis_xyz789",
              user_id: "user_abc123",
              risk_indicators: [
                {
                  type: "shared_device",
                  severity: "high",
                  details: "Device shared with 3 other accounts",
                  connected_users: ["user_def456", "user_ghi789", "user_jkl012"]
                },
                {
                  type: "high_connectivity",
                  severity: "medium",
                  details: "Transacted with 47 unique recipients in 7 days"
                }
              ],
              network_stats: {
                total_connections: 52,
                unique_devices: 4,
                transaction_volume: 125000,
                ring_patterns_detected: 1
              },
              risk_score: 68
            }
          }
        ]}
      />

      <h2>Detect Fraud Rings</h2>
      <Endpoint
        method="GET"
        path="/graph/rings"
        description="Detect circular transaction patterns that may indicate money laundering or fraud rings."
        parameters={[
          { name: 'min_amount', type: 'float', required: false, description: 'Minimum transaction amount to include' },
          { name: 'days', type: 'integer', required: false, description: 'Analysis window in days (default: 30)' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Rings detected',
            example: {
              rings_detected: 2,
              rings: [
                {
                  ring_id: "ring_001",
                  participants: ["user_a", "user_b", "user_c", "user_a"],
                  total_volume: 150000,
                  transaction_count: 12,
                  detected_at: "2024-01-15T10:30:00Z",
                  risk_level: "high"
                }
              ]
            }
          }
        ]}
      />

      <h2>Get User Connections</h2>
      <Endpoint
        method="GET"
        path="/graph/connections/{user_id}"
        description="Get the network connections for a specific user."
        parameters={[
          { name: 'user_id', type: 'string', required: true, description: 'User ID to query' },
          { name: 'connection_type', type: 'string', required: false, description: 'Filter: transaction, device, all' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Connections retrieved',
            example: {
              user_id: "user_abc123",
              connections: {
                transaction_partners: [
                  { user_id: "user_def456", transaction_count: 5, total_amount: 10000 }
                ],
                shared_devices: [
                  { user_id: "user_xyz789", device_fingerprint: "fp_abc", last_seen: "2024-01-15" }
                ],
                shared_ips: [
                  { user_id: "user_mno345", ip_address: "192.168.x.x", occurrences: 3 }
                ]
              },
              total_connections: 15
            }
          }
        ]}
      />

      <h2>Code Skeleton: Graph-Based Fraud Detection</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Graph Analysis Integration

class GraphAnalyzer {
  constructor(token) {
    this.token = token;
  }
  
  // Analyze user network for fraud indicators
  async analyzeUser(userId, depth = 2) {
    const response = await fetch('/graph/analyze', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        user_id: userId,
        depth: depth
      })
    });
    
    const analysis = await response.json();
    
    // Flag high-risk users
    if (analysis.risk_score >= 70) {
      this.flagAccount(userId, analysis.risk_indicators);
    }
    
    return analysis;
  }
  
  // Periodic ring detection
  async detectFraudRings(minAmount = 10000) {
    const response = await fetch(\`/graph/rings?min_amount=\${minAmount}\`, {
      headers: { 'Authorization': \`Bearer \${this.token}\` }
    });
    
    const result = await response.json();
    
    for (const ring of result.rings) {
      if (ring.risk_level === 'high') {
        // Alert compliance team
        this.notifyCompliance(ring);
        
        // Temporarily freeze participating accounts
        for (const participant of ring.participants) {
          this.addToReviewQueue(participant);
        }
      }
    }
    
    return result;
  }
  
  // Check new account for suspicious connections
  async onNewTransaction(senderId, receiverId) {
    // Check if either party has suspicious connections
    const senderAnalysis = await this.analyzeUser(senderId, 1);
    const receiverAnalysis = await this.analyzeUser(receiverId, 1);
    
    // Combine risk scores
    const combinedRisk = Math.max(
      senderAnalysis.risk_score,
      receiverAnalysis.risk_score
    );
    
    return {
      risk_score: combinedRisk,
      proceed: combinedRisk < 70,
      indicators: [
        ...senderAnalysis.risk_indicators,
        ...receiverAnalysis.risk_indicators
      ]
    };
  }
}`}
      />
    </div>
  )
}
