import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Transactions() {
  return (
    <div>
      <h1>💸 Transactions API</h1>
      <p>
        The Transactions API enables secure P2P money transfers with integrated fraud detection. 
        All transfers are automatically scored and protected against MITM attacks.
      </p>

      <Alert type="info" title="Protected Transfers">
        For maximum security, use the Phantom/Protected transfer flow which includes 
        shadow transaction verification to detect interception attempts.
      </Alert>

      <h2>Transfer Money</h2>
      <Endpoint
        method="POST"
        path="/transactions/transfer"
        description="Initiate a P2P money transfer with integrated fraud scoring. The transfer is automatically scored and may be time-locked based on risk level."
        requestBody={{
          fields: [
            { name: 'amount', type: 'float', required: true, description: 'Transfer amount in INR (must be > 0)' },
            { name: 'receiver_upi_id', type: 'string', required: true, description: 'Recipient UPI ID (e.g., merchant@upi)' },
            { name: 'note', type: 'string', required: false, description: 'Transaction note/description' },
            { name: 'device_info', type: 'object', required: false, description: 'Device fingerprint data for fraud detection' },
            { name: 'geo_location', type: 'object', required: false, description: 'Geographic location of the transaction' }
          ]
        }}
        example={{
          body: {
            amount: 5000,
            receiver_upi_id: "merchant@okaxis",
            note: "Payment for services",
            device_info: {
              device_id: "sha256_fingerprint",
              app_version: "1.0.0"
            }
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Transfer initiated successfully',
            example: {
              id: "tx_abc123xyz",
              reference_id: "REF-2024-001234",
              amount: 5000,
              status: "completed",
              timestamp: "2024-01-15T10:30:00Z",
              sender_upi: "user@okaxis",
              receiver_upi: "merchant@okaxis",
              fraud_score: 25.5,
              fraud_category: "LOW",
              shadow_id: "SHADOW-xyz789"
            }
          },
          {
            status: 402,
            description: 'Insufficient balance',
            example: {
              detail: "Insufficient balance. Available: ₹2,500, Required: ₹5,000"
            }
          },
          {
            status: 403,
            description: 'Transaction blocked due to high fraud risk',
            example: {
              detail: "Transaction blocked: Multiple high-risk factors detected",
              fraud_score: 85,
              fraud_category: "HIGH"
            }
          }
        ]}
      />

      <h2>Transaction History</h2>
      <Endpoint
        method="GET"
        path="/transactions/history"
        description="Retrieve the transaction history for the authenticated user. Returns both sent and received transactions."
        parameters={[
          { name: 'limit', type: 'integer', required: false, description: 'Maximum number of transactions (default: 50)' },
          { name: 'offset', type: 'integer', required: false, description: 'Pagination offset' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Transaction history retrieved',
            example: {
              transactions: [
                {
                  id: "tx_abc123",
                  reference_id: "REF-2024-001234",
                  amount: 5000,
                  status: "completed",
                  timestamp: "2024-01-15T10:30:00Z",
                  sender_upi: "user@okaxis",
                  receiver_upi: "merchant@okaxis",
                  type: "sent"
                }
              ],
              total: 156
            }
          }
        ]}
      />

      <h2>Create Phantom Transaction</h2>
      <Alert type="warning" title="MITM Detection">
        Phantom transactions are the first step in the protected transfer flow. 
        Create a phantom BEFORE initiating the real transfer to enable MITM detection.
      </Alert>

      <Endpoint
        method="POST"
        path="/transactions/phantom/create"
        description="Create a phantom (shadow) transaction for MITM attack detection. The phantom records the intended recipient before any potential interception."
        requestBody={{
          fields: [
            { name: 'intended_recipient_upi', type: 'string', required: true, description: 'The intended recipient UPI ID' },
            { name: 'intended_amount', type: 'float', required: true, description: 'The intended transfer amount' }
          ]
        }}
        example={{
          body: {
            intended_recipient_upi: "merchant@okaxis",
            intended_amount: 5000
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Phantom created successfully',
            example: {
              phantom_id: "PHANTOM-abc123xyz",
              message: "Phantom created. Use this ID in protected transfer."
            }
          }
        ]}
      />

      <h2>Protected Transfer</h2>
      <Endpoint
        method="POST"
        path="/transactions/protected-transfer"
        description="Execute a protected transfer with phantom verification. Compares the received recipient with the phantom's intended recipient to detect MITM attacks."
        requestBody={{
          fields: [
            { name: 'phantom_id', type: 'string', required: true, description: 'Phantom ID from the create step' },
            { name: 'amount', type: 'float', required: true, description: 'Transfer amount' },
            { name: 'receiver_upi_id', type: 'string', required: true, description: 'Recipient UPI ID' },
            { name: 'note', type: 'string', required: false, description: 'Transaction note' },
            { name: 'session_data', type: 'object', required: false, description: 'Session telemetry for ML scoring' }
          ]
        }}
        example={{
          body: {
            phantom_id: "PHANTOM-abc123xyz",
            amount: 5000,
            receiver_upi_id: "merchant@okaxis",
            note: "Payment for order #123"
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Transfer completed successfully',
            example: {
              success: true,
              transaction: {
                id: "tx_xyz789",
                reference_id: "REF-2024-001235",
                amount: 5000,
                status: "completed"
              },
              mitm_detected: false,
              message: "Transfer completed securely"
            }
          },
          {
            status: 403,
            description: 'MITM attack detected',
            example: {
              success: false,
              mitm_detected: true,
              attacker_upi: "attacker@fake",
              message: "🚨 ATTACK DETECTED! Recipient was modified. Original: merchant@okaxis, Received: attacker@fake. Transfer blocked."
            }
          }
        ]}
      />

      <h2>Get MITM Alerts</h2>
      <Endpoint
        method="GET"
        path="/transactions/mitm-alerts"
        description="Retrieve a list of detected MITM attack attempts for the authenticated user."
        responses={[
          {
            status: 200,
            description: 'MITM alerts retrieved',
            example: {
              alerts: [
                {
                  phantom_id: "PHANTOM-abc123",
                  expected_recipient: "merchant@okaxis",
                  attacker_upi: "attacker@fake",
                  blocked_amount: 5000,
                  detected_at: "2024-01-15T10:30:00Z",
                  message: "MITM Attack Detected! Transaction blocked."
                }
              ],
              total_attacks_blocked: 3
            }
          }
        ]}
      />

      <h2>Code Skeleton: Protected Transfer Flow</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Complete Protected Transfer Flow

async function secureTransfer(amount, recipientUpi, note) {
  // Step 1: Create phantom with intended recipient
  const phantomResponse = await fetch('/transactions/phantom/create', {
    method: 'POST',
    headers: {
      'Authorization': \`Bearer \${token}\`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      intended_recipient_upi: recipientUpi,
      intended_amount: amount
    })
  });
  
  const { phantom_id } = await phantomResponse.json();
  
  // Step 2: Execute protected transfer
  const transferResponse = await fetch('/transactions/protected-transfer', {
    method: 'POST',
    headers: {
      'Authorization': \`Bearer \${token}\`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      phantom_id: phantom_id,
      amount: amount,
      receiver_upi_id: recipientUpi,
      note: note
    })
  });
  
  const result = await transferResponse.json();
  
  // Step 3: Handle result
  if (result.mitm_detected) {
    // CRITICAL: Attack detected
    showSecurityAlert(result.attacker_upi);
    logSecurityIncident(result);
    return { success: false, attack: true };
  }
  
  if (result.success) {
    return { success: true, transaction: result.transaction };
  }
  
  return { success: false, error: result.message };
}`}
      />
    </div>
  )
}
