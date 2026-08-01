import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Poisoning() {
  return (
    <div>
      <h1>🍯 Credential Poisoning API</h1>
      <p>
        The Credential Poisoning system generates realistic fake credentials as honeypots. 
        When attackers steal and use these credentials, they immediately expose themselves.
      </p>

      <h2>Credential Types</h2>
      <table>
        <thead>
          <tr>
            <th>Type</th>
            <th>Format</th>
            <th>Purpose</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>UPI ID</strong></td>
            <td><code>name@okaxis</code></td>
            <td>Detect fake payment requests</td>
          </tr>
          <tr>
            <td><strong>Phone</strong></td>
            <td><code>+91 98765XXXXX</code></td>
            <td>Track phishing attempts</td>
          </tr>
          <tr>
            <td><strong>Email</strong></td>
            <td><code>user@gmail.com</code></td>
            <td>Monitor credential dumps</td>
          </tr>
          <tr>
            <td><strong>Bank Account</strong></td>
            <td><code>14-digit number</code></td>
            <td>Trace fraudulent transfers</td>
          </tr>
          <tr>
            <td><strong>Credit Card</strong></td>
            <td><code>4532-XXXX-XXXX-1234</code></td>
            <td>Detect card fraud attempts</td>
          </tr>
        </tbody>
      </table>

      <h2>Generate Honeypot Credentials</h2>
      <Endpoint
        method="POST"
        path="/security/poison/generate"
        description="Generate a set of poisoned (honeypot) credentials. Each credential has an embedded tracking ID for forensics."
        requestBody={{
          fields: [
            { name: 'credential_type', type: 'string', required: true, description: 'Type: upi, phone, email, bank_account, credit_card' },
            { name: 'count', type: 'integer', required: false, description: 'Number of credentials to generate (default: 1, max: 10)' },
            { name: 'context', type: 'string', required: false, description: 'Context for the credential (merchant type, region, etc.)' }
          ]
        }}
        example={{
          body: {
            credential_type: "upi",
            count: 3,
            context: "merchant_payments"
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Credentials generated',
            example: {
              credentials: [
                {
                  id: "poison_abc123",
                  type: "upi",
                  value: "priya.sharma@okaxis",
                  tracking_id: "TRK-xxx-001",
                  created_at: "2024-01-15T10:30:00Z"
                },
                {
                  id: "poison_def456",
                  type: "upi",
                  value: "rajesh.kumar@oksbi",
                  tracking_id: "TRK-xxx-002",
                  created_at: "2024-01-15T10:30:00Z"
                }
              ],
              message: "3 honeypot credentials generated with tracking"
            }
          }
        ]}
      />

      <h2>Create Phantom Password</h2>
      <Alert type="warning" title="Duress Password">
        Phantom passwords appear to authenticate successfully but actually trigger security protocols.
        Use when under duress or suspecting account takeover.
      </Alert>

      <Endpoint
        method="POST"
        path="/security/phantom/create"
        description="Create a phantom (decoy) password. When used, it appears to log in successfully but flags the session for monitoring."
        requestBody={{
          fields: [
            { name: 'expiry_hours', type: 'integer', required: false, description: 'Hours until phantom expires (default: 24)' }
          ]
        }}
        example={{
          body: {
            expiry_hours: 48
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Phantom password created',
            example: {
              phantom_id: "phantom_xyz789",
              password: "Secure#Pass123!",
              expires_at: "2024-01-17T10:30:00Z",
              instructions: "Use this password under duress. Login will appear normal but transactions are monitored."
            }
          }
        ]}
      />

      <h2>Check if Credential is Poisoned</h2>
      <Endpoint
        method="POST"
        path="/security/poison/check"
        description="Check if a credential is a known honeypot (poisoned). Use this to detect if attackers are using stolen credentials."
        requestBody={{
          fields: [
            { name: 'credential_type', type: 'string', required: true, description: 'Type of credential' },
            { name: 'credential_value', type: 'string', required: true, description: 'The credential value to check' }
          ]
        }}
        example={{
          body: {
            credential_type: "upi",
            credential_value: "attacker@fake"
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Check result',
            example: {
              is_poisoned: true,
              tracking_id: "TRK-xxx-001",
              original_context: "merchant_payments",
              alert: "This credential was created as a honeypot on 2024-01-15"
            }
          }
        ]}
      />

      <h2>Get Poisoning Statistics</h2>
      <Endpoint
        method="GET"
        path="/security/poison/stats"
        description="Get statistics on poisoned credentials and detected usage."
        responses={[
          {
            status: 200,
            description: 'Statistics retrieved',
            example: {
              total_credentials_generated: 45,
              by_type: {
                upi: 15,
                phone: 10,
                email: 12,
                bank_account: 5,
                credit_card: 3
              },
              triggered_alerts: 7,
              active_phantoms: 2
            }
          }
        ]}
      />

      <h2>Code Skeleton: Honeypot Implementation</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Honeypot Credential Management

class HoneypotManager {
  constructor(token) {
    this.token = token;
  }
  
  // Generate honeypot credentials
  async generateHoneypots(type, count = 1) {
    const response = await fetch('/security/poison/generate', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        credential_type: type,
        count: count
      })
    });
    
    return response.json();
  }
  
  // Check incoming credentials against honeypot database
  async validateCredential(type, value) {
    const response = await fetch('/security/poison/check', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        credential_type: type,
        credential_value: value
      })
    });
    
    const result = await response.json();
    
    if (result.is_poisoned) {
      // ATTACKER DETECTED - They're using our honeypot!
      this.logAttacker(result);
      this.notifySecurityTeam(result);
      return { valid: false, isAttack: true };
    }
    
    return { valid: true, isAttack: false };
  }
  
  // Create duress password for user
  async createPhantomPassword(userId) {
    const response = await fetch('/security/phantom/create', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ expiry_hours: 24 })
    });
    
    const phantom = await response.json();
    // Store securely, share with user via secure channel
    return phantom;
  }
}`}
      />
    </div>
  )
}
