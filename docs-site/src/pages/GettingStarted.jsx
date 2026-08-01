import { CodeBlock, SimpleCodeBlock } from '../components/CodeBlock'
import { Alert } from '../components/Endpoint'

export default function GettingStarted() {
  return (
    <div>
      <h1>🚀 Getting Started</h1>
      <p>
        This guide will help you integrate rage fraud detection into your payment application 
        in just a few minutes.
      </p>

      <h2>Prerequisites</h2>
      <ul>
        <li>A rage account with API access</li>
        <li>Node.js 18+ or Python 3.10+</li>
        <li>Basic understanding of REST APIs</li>
      </ul>

      <h2>Step 1: Get Your API Keys</h2>
      <p>
        After signing up, navigate to your dashboard to get your API keys. 
        You'll receive two types of keys:
      </p>
      
      <table>
        <thead>
          <tr>
            <th>Key Type</th>
            <th>Prefix</th>
            <th>Usage</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Test Key</strong></td>
            <td><code>sk_test_</code></td>
            <td>For development and testing. No real transactions.</td>
          </tr>
          <tr>
            <td><strong>Live Key</strong></td>
            <td><code>sk_live_</code></td>
            <td>For production. Real fraud detection.</td>
          </tr>
        </tbody>
      </table>

      <Alert type="warning" title="Keep Your Keys Secret">
        Never share your API keys publicly or commit them to version control. 
        Use environment variables to store keys securely.
      </Alert>

      <h2>Step 2: Install the SDK</h2>
      <p>Choose your preferred package manager:</p>
      
      <h4>npm</h4>
      <SimpleCodeBlock 
        code="npm install @rage/guard-sdk"
        language="bash"
      />

      <h4>yarn</h4>
      <SimpleCodeBlock 
        code="yarn add @rage/guard-sdk"
        language="bash"
      />

      <h4>pip (Python)</h4>
      <SimpleCodeBlock 
        code="pip install rage-guard"
        language="bash"
      />

      <h2>Step 3: Initialize the SDK</h2>
      <p>Initialize rage at the start of your application:</p>

      <SimpleCodeBlock 
        language="javascript"
        code={`import { rageGuard } from '@rage/guard-sdk';

// Initialize the Guard
const guard = new rageGuard({
  apiKey: process.env.rage_API_KEY,
  baseUrl: 'https://api.rage.dev',
  enablePhantom: true,  // Enable shadow transaction protection
  debug: false          // Set true for verbose logging
});

// Start background protection
await guard.init();`}
      />

      <h2>Step 4: Score Your First Transaction</h2>
      <p>Before processing a payment, score it for fraud risk:</p>

      <CodeBlock 
        endpoint="/scoring/score"
        method="POST"
        body={{
          amount: 5000,
          receiver_upi_id: "merchant@okaxis",
          timestamp: "2024-01-15T10:30:00Z"
        }}
      />

      <h4>Response</h4>
      <SimpleCodeBlock 
        language="json"
        code={`{
  "transaction_id": "tx_abc123",
  "total_score": 25.5,
  "category": "LOW",
  "recommendation": "Approve: Transaction appears safe",
  "should_block": false,
  "should_timelock": false,
  "factors": [
    {
      "name": "amount",
      "score": 20,
      "severity": "LOW",
      "reason": "Amount within normal range"
    },
    {
      "name": "recipient",
      "score": 30,
      "severity": "LOW",
      "reason": "Known merchant"
    }
  ]
}`}
      />

      <h2>Step 5: Handle Different Risk Levels</h2>
      <p>Based on the score, take appropriate action:</p>

      <SimpleCodeBlock 
        language="javascript"
        code={`const result = await guard.scoreTransaction({
  amount: transferAmount,
  receiverUpi: recipientUpi
});

if (result.should_block) {
  // HIGH RISK: Block the transaction
  showError("Transaction blocked for security reasons");
  logSecurityEvent(result);
  
} else if (result.should_timelock) {
  // MEDIUM RISK: Require additional verification
  const otp = await requestOTP(userPhone);
  const verified = await verifyOTP(otp);
  if (verified) {
    processTransaction();
  }
  
} else {
  // LOW RISK: Proceed normally
  processTransaction();
}`}
      />

      <h2>Next Steps</h2>
      <ul>
        <li><a href="/authentication">Learn about Authentication</a> - JWT tokens and API keys</li>
        <li><a href="/api/transactions">Transactions API</a> - Full transaction management</li>
        <li><a href="/api/shadow">Shadow Transactions</a> - MITM attack protection</li>
        <li><a href="/sdk">rageGuard SDK</a> - Complete SDK reference</li>
      </ul>
    </div>
  )
}
