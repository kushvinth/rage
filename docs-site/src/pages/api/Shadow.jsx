import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Shadow() {
  return (
    <div>
      <h1>👻 Shadow Transactions API</h1>
      <p>
        Shadow transactions are invisible decoy payments that detect Man-in-the-Middle (MITM) attacks. 
        By comparing the intended recipient with the received recipient, rage can identify when 
        an attacker has intercepted and modified transaction data.
      </p>

      <Alert type="info" title="How Shadow Protection Works">
        <ol style={{marginLeft: '20px', marginTop: '8px'}}>
          <li>Create a shadow with the <strong>intended</strong> recipient</li>
          <li>Send the transfer request through the normal channel</li>
          <li>Verify the shadow - if recipients don't match, MITM detected!</li>
          <li>Real transaction is blocked, attacker data is logged</li>
        </ol>
      </Alert>

      <h2>Create Shadow</h2>
      <Endpoint
        method="POST"
        path="/shadow/create"
        description="Create a shadow transaction for a high-risk transfer. Call this BEFORE the actual transfer to set up the shadow decoy."
        requestBody={{
          fields: [
            { name: 'intended_recipient_upi', type: 'string', required: true, description: 'The intended recipient UPI ID' },
            { name: 'intended_amount', type: 'float', required: true, description: 'The intended transfer amount' }
          ]
        }}
        example={{
          body: {
            intended_recipient_upi: "merchant@okaxis",
            intended_amount: 1000
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Shadow created successfully',
            example: {
              shadow_id: "SHADOW-abc123xyz",
              amount: 1000,
              receiver_upi: "merchant@okaxis",
              message: "Shadow created. Send this through your transfer channel for verification."
            }
          }
        ]}
      />

      <h2>Verify Shadow</h2>
      <Endpoint
        method="POST"
        path="/shadow/verify"
        description="Verify shadow integrity and detect interception. If shadow was tampered with, the real transfer will be blocked."
        requestBody={{
          fields: [
            { name: 'shadow_id', type: 'string', required: true, description: 'Shadow ID from create step' },
            { name: 'receiver_upi_id', type: 'string', required: true, description: 'Received recipient UPI (after potential interception)' },
            { name: 'amount', type: 'float', required: true, description: 'Received amount' },
            { name: 'note', type: 'string', required: false, description: 'Transaction note' }
          ]
        }}
        example={{
          body: {
            shadow_id: "SHADOW-abc123xyz",
            receiver_upi_id: "attacker@fake",
            amount: 1000
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Shadow verified clean',
            example: {
              success: true,
              is_clean: true,
              shadow_id: "SHADOW-abc123xyz",
              message: "Shadow verified clean. Safe to proceed with real transfer."
            }
          },
          {
            status: 200,
            description: 'MITM attack detected',
            example: {
              success: false,
              is_clean: false,
              shadow_id: "SHADOW-abc123xyz",
              attacker_upi: "attacker@fake",
              message: "🚨 ATTACK DETECTED! Shadow was intercepted. Attacker tried to redirect to: attacker@fake. Real transfer blocked."
            }
          }
        ]}
      />

      <h2>Get Triggered Shadows</h2>
      <Endpoint
        method="GET"
        path="/shadow/triggered"
        description="Get list of triggered shadow transactions (detected attacks)."
        responses={[
          {
            status: 200,
            description: 'Triggered shadows retrieved',
            example: {
              shadows: [
                {
                  shadow_id: "SHADOW-abc123",
                  user_id: "user_xyz",
                  original_recipient: "merchant@okaxis",
                  attacker_upi: "attacker@fake",
                  protected_amount: 5000,
                  detected_at: "2024-01-15T10:30:00Z"
                }
              ]
            }
          }
        ]}
      />

      <h2>Get Shadow Statistics</h2>
      <Endpoint
        method="GET"
        path="/shadow/stats"
        description="Get shadow transaction statistics for the authenticated user."
        responses={[
          {
            status: 200,
            description: 'Statistics retrieved',
            example: {
              total_shadows_created: 156,
              attacks_detected: 3,
              pending_verifications: 2,
              protection_rate: "98.1%"
            }
          }
        ]}
      />

      <h2>Code Skeleton: Shadow Protection Flow</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Complete Shadow Protection Implementation

class ShadowProtection {
  constructor(apiToken) {
    this.token = apiToken;
    this.baseUrl = 'https://api.rage.dev';
  }
  
  // Step 1: Create shadow before transfer
  async createShadow(recipientUpi, amount) {
    const response = await fetch(\`\${this.baseUrl}/shadow/create\`, {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        intended_recipient_upi: recipientUpi,
        intended_amount: amount
      })
    });
    
    return response.json();
  }
  
  // Step 2: Verify shadow with received data
  async verifyShadow(shadowId, receivedUpi, amount) {
    const response = await fetch(\`\${this.baseUrl}/shadow/verify\`, {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${this.token}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        shadow_id: shadowId,
        receiver_upi_id: receivedUpi,
        amount: amount
      })
    });
    
    return response.json();
  }
  
  // Full protected transfer
  async protectedTransfer(amount, recipientUpi) {
    // Create shadow
    const shadow = await this.createShadow(recipientUpi, amount);
    
    // Simulate network transfer (potential interception)
    const receivedData = await this.networkTransfer({
      shadow_id: shadow.shadow_id,
      recipient: recipientUpi,
      amount: amount
    });
    
    // Verify integrity
    const verification = await this.verifyShadow(
      shadow.shadow_id,
      receivedData.recipient,
      receivedData.amount
    );
    
    if (!verification.is_clean) {
      // MITM ATTACK DETECTED
      this.logAttack(verification);
      throw new Error(\`MITM Attack! Attacker: \${verification.attacker_upi}\`);
    }
    
    // Safe to proceed
    return this.executeRealTransfer(amount, recipientUpi);
  }
}`}
      />
    </div>
  )
}
