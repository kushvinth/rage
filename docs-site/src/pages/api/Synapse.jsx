import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Synapse() {
  return (
    <div>
      <h1>🔗 Synapse Network API</h1>
      <p>
        Synapse enables secure fraud pattern sharing across financial institutions through 
        federated learning. Patterns are anonymized and cryptographically signed before sharing.
      </p>

      <Alert type="info" title="Privacy First">
        No personally identifiable information (PII) is ever shared. 
        Only anonymized pattern embeddings are propagated across the network.
      </Alert>

      <h2>Pattern Types</h2>
      <table>
        <thead>
          <tr>
            <th>Pattern Type</th>
            <th>Description</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>phantom_trigger</code></td>
            <td>Shadow transaction interception detected</td>
          </tr>
          <tr>
            <td><code>ring_detected</code></td>
            <td>Fraud ring identified in graph analysis</td>
          </tr>
          <tr>
            <td><code>synthetic_id</code></td>
            <td>Fake identity flagged</td>
          </tr>
          <tr>
            <td><code>velocity_anomaly</code></td>
            <td>Unusual transaction velocity pattern</td>
          </tr>
          <tr>
            <td><code>device_compromise</code></td>
            <td>Compromised device detected</td>
          </tr>
        </tbody>
      </table>

      <h2>Propagate Pattern</h2>
      <Endpoint
        method="POST"
        path="/synapse/propagate"
        description="Share a detected fraud pattern with the Synapse network. The pattern is anonymized and broadcast to peer institutions."
        requestBody={{
          fields: [
            { name: 'pattern_type', type: 'string', required: true, description: 'Type of fraud pattern detected' },
            { name: 'pattern_data', type: 'object', required: true, description: 'Pattern details (will be anonymized)' },
            { name: 'severity', type: 'string', required: false, description: 'Severity: low, medium, high, critical' }
          ]
        }}
        example={{
          body: {
            pattern_type: "phantom_trigger",
            pattern_data: {
              attack_vector: "upi_redirect",
              target_merchant_category: "retail"
            },
            severity: "high"
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Pattern propagated',
            example: {
              pattern_id: "PATTERN-abc123",
              propagated_to: 4,
              peers: ["BANK_ALPHA", "BANK_BETA", "CREDIT_UNION_1", "FINTECH_A"],
              message: "Pattern propagated to 4 network peers"
            }
          }
        ]}
      />

      <h2>Sync with Network</h2>
      <Endpoint
        method="POST"
        path="/synapse/sync"
        description="Synchronize with the Synapse network to receive new fraud patterns from peer institutions."
        requestBody={{
          fields: [
            { name: 'since', type: 'string', required: false, description: 'ISO timestamp to sync from (default: last sync)' },
            { name: 'pattern_types', type: 'array', required: false, description: 'Filter by pattern types' }
          ]
        }}
        example={{
          body: {
            since: "2024-01-15T00:00:00Z",
            pattern_types: ["phantom_trigger", "ring_detected"]
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Sync completed',
            example: {
              patterns_received: 12,
              new_patterns: 5,
              updated_patterns: 7,
              sync_timestamp: "2024-01-15T10:30:00Z",
              patterns: [
                {
                  id: "PATTERN-xyz789",
                  type: "velocity_anomaly",
                  source: "BANK_ALPHA",
                  severity: "medium",
                  received_at: "2024-01-15T10:30:00Z"
                }
              ]
            }
          }
        ]}
      />

      <h2>Get Network Statistics</h2>
      <Endpoint
        method="GET"
        path="/synapse/stats"
        description="Get Synapse network statistics and health metrics."
        responses={[
          {
            status: 200,
            description: 'Statistics retrieved',
            example: {
              network_status: "healthy",
              connected_peers: 4,
              patterns_shared: 45,
              patterns_received: 128,
              last_sync: "2024-01-15T10:30:00Z",
              network_coverage: "regional",
              peers: [
                { name: "BANK_ALPHA", status: "connected", patterns_exchanged: 42 },
                { name: "BANK_BETA", status: "connected", patterns_exchanged: 38 }
              ]
            }
          }
        ]}
      />

      <h2>Get Received Patterns</h2>
      <Endpoint
        method="GET"
        path="/synapse/patterns"
        description="Get fraud patterns received from the network."
        parameters={[
          { name: 'limit', type: 'integer', required: false, description: 'Maximum results (default: 50)' },
          { name: 'type', type: 'string', required: false, description: 'Filter by pattern type' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Patterns retrieved',
            example: {
              patterns: [
                {
                  id: "PATTERN-xyz789",
                  type: "ring_detected",
                  source_institution: "BANK_ALPHA",
                  severity: "high",
                  embedding: "[anonymized vector]",
                  received_at: "2024-01-15T10:30:00Z",
                  applied: true
                }
              ],
              total: 128
            }
          }
        ]}
      />

      <h2>Code Skeleton: Federated Learning Integration</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Synapse Network Integration

class SynapseClient {
  constructor(token, institutionId) {
    this.token = token;
    this.institutionId = institutionId;
    this.lastSync = null;
  }
  
  // Share detected fraud pattern with network
  async sharePattern(patternType, patternData, severity = 'medium') {
    const response = await fetch('/synapse/propagate', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        pattern_type: patternType,
        pattern_data: patternData,
        severity: severity
      })
    });
    
    return response.json();
  }
  
  // Sync with network to receive new patterns
  async syncPatterns() {
    const response = await fetch('/synapse/sync', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        since: this.lastSync
      })
    });
    
    const result = await response.json();
    this.lastSync = result.sync_timestamp;
    
    // Apply new patterns to local fraud detection
    for (const pattern of result.patterns) {
      this.applyPatternToLocalModel(pattern);
    }
    
    return result;
  }
  
  // When detecting fraud, share with network
  async onFraudDetected(fraudEvent) {
    // Share with network
    await this.sharePattern(
      fraudEvent.type,
      this.anonymizePattern(fraudEvent),
      fraudEvent.severity
    );
  }
  
  // Start periodic sync
  startPeriodicSync(intervalMs = 60000) {
    setInterval(() => this.syncPatterns(), intervalMs);
  }
}`}
      />
    </div>
  )
}
