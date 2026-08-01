import { Endpoint, Alert } from '../../components/Endpoint'
import { SimpleCodeBlock } from '../../components/CodeBlock'

export default function Scoring() {
  return (
    <div>
      <h1>🎯 Fraud Scoring API</h1>
      <p>
        The Fraud Scoring API evaluates transactions in real-time using 8 weighted risk factors. 
        Each transaction receives a score from 0 (safe) to 100 (fraudulent).
      </p>

      <h2>Risk Factors</h2>
      <table>
        <thead>
          <tr>
            <th>Factor</th>
            <th>Weight</th>
            <th>Description</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Amount</strong></td>
            <td>20%</td>
            <td>Unusual transaction amounts vs user history</td>
          </tr>
          <tr>
            <td><strong>Velocity</strong></td>
            <td>15%</td>
            <td>Too many transactions in short time</td>
          </tr>
          <tr>
            <td><strong>Geographic</strong></td>
            <td>12%</td>
            <td>Location anomalies, VPN usage</td>
          </tr>
          <tr>
            <td><strong>Device Trust</strong></td>
            <td>15%</td>
            <td>Unknown devices, emulators</td>
          </tr>
          <tr>
            <td><strong>Behavioral</strong></td>
            <td>12%</td>
            <td>Typing speed, interaction patterns</td>
          </tr>
          <tr>
            <td><strong>Time of Day</strong></td>
            <td>8%</td>
            <td>Transactions at unusual hours</td>
          </tr>
          <tr>
            <td><strong>Recipient</strong></td>
            <td>10%</td>
            <td>First-time or flagged recipients</td>
          </tr>
          <tr>
            <td><strong>Network</strong></td>
            <td>8%</td>
            <td>IP reputation, VPN detection</td>
          </tr>
        </tbody>
      </table>

      <h2>Score Categories</h2>
      <table>
        <thead>
          <tr>
            <th>Score Range</th>
            <th>Category</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>0-30</td>
            <td><span style={{color: 'var(--color-success)'}}>LOW</span></td>
            <td>Auto-approve transaction</td>
          </tr>
          <tr>
            <td>31-70</td>
            <td><span style={{color: 'var(--color-warning)'}}>MEDIUM</span></td>
            <td>Time-lock for verification</td>
          </tr>
          <tr>
            <td>71-100</td>
            <td><span style={{color: 'var(--color-danger)'}}>HIGH</span></td>
            <td>Block transaction</td>
          </tr>
        </tbody>
      </table>

      <h2>Score Transaction</h2>
      <Endpoint
        method="POST"
        path="/scoring/score"
        description="Score a transaction for fraud risk. Returns detailed breakdown of risk factors and recommendation."
        requestBody={{
          fields: [
            { name: 'amount', type: 'float', required: true, description: 'Transaction amount' },
            { name: 'receiver_upi_id', type: 'string', required: true, description: 'Recipient UPI ID' },
            { name: 'note', type: 'string', required: false, description: 'Transaction note' },
            { name: 'timestamp', type: 'string', required: false, description: 'Transaction timestamp (ISO 8601)' },
            { name: 'session', type: 'object', required: false, description: 'Session data for behavioral analysis' }
          ]
        }}
        example={{
          body: {
            amount: 50000,
            receiver_upi_id: "unknown@upi",
            timestamp: "2024-01-15T03:00:00Z"
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Transaction scored successfully',
            example: {
              transaction_id: "score_abc123",
              total_score: 72.5,
              category: "HIGH",
              recommendation: "Block: Multiple high-risk factors detected",
              should_block: true,
              should_timelock: false,
              timestamp: "2024-01-15T03:00:00Z",
              factors: [
                {
                  name: "amount",
                  score: 95,
                  weight: 0.20,
                  reason: "Amount is 10x user's typical maximum",
                  severity: "CRITICAL"
                },
                {
                  name: "time_of_day",
                  score: 70,
                  weight: 0.08,
                  reason: "Transaction at 3 AM local time",
                  severity: "HIGH"
                },
                {
                  name: "recipient",
                  score: 80,
                  weight: 0.10,
                  reason: "First-time recipient with no history",
                  severity: "HIGH"
                }
              ]
            }
          }
        ]}
      />

      <h2>Get Scoring History</h2>
      <Endpoint
        method="GET"
        path="/scoring/history"
        description="Retrieve fraud scoring history for the authenticated user."
        parameters={[
          { name: 'limit', type: 'integer', required: false, description: 'Maximum results (default: 50)' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Scoring history retrieved',
            example: {
              scores: [
                {
                  transaction_id: "score_abc123",
                  total_score: 25.5,
                  category: "LOW",
                  recommendation: "Approve",
                  should_block: false,
                  created_at: "2024-01-15T10:30:00Z"
                }
              ]
            }
          }
        ]}
      />

      <h2>Get Thresholds</h2>
      <Endpoint
        method="GET"
        path="/scoring/thresholds"
        description="Get the current fraud scoring thresholds."
        responses={[
          {
            status: 200,
            description: 'Thresholds retrieved',
            example: {
              timelock_threshold: 50,
              block_threshold: 75,
              factor_weights: {
                amount: 0.20,
                velocity: 0.15,
                geographic: 0.12,
                device_trust: 0.15,
                behavioral: 0.12,
                time_of_day: 0.08,
                recipient: 0.10,
                network: 0.08
              }
            }
          }
        ]}
      />

      <h2>Explain Score</h2>
      <Endpoint
        method="GET"
        path="/scoring/explain/{transaction_id}"
        description="Get detailed explanation for a previously scored transaction."
        parameters={[
          { name: 'transaction_id', type: 'string', required: true, description: 'Transaction ID to explain' }
        ]}
        responses={[
          {
            status: 200,
            description: 'Explanation retrieved',
            example: {
              transaction_id: "score_abc123",
              total_score: 72.5,
              category: "HIGH",
              detailed_explanation: "This transaction scored HIGH (72.5) due to: 1) Unusually large amount (₹50,000) compared to average (₹5,000), 2) Transaction initiated at 3 AM, 3) First-time recipient with no prior history.",
              factors: [
                {
                  name: "amount",
                  score: 95,
                  contribution: 19.0,
                  explanation: "Amount of ₹50,000 is 10x your typical maximum of ₹5,000"
                }
              ]
            }
          }
        ]}
      />

      <h2>Code Skeleton: Fraud-Aware Transfers</h2>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Score and handle transaction based on risk level

async function processTransferWithFraudCheck(amount, recipientUpi) {
  // Step 1: Score the transaction
  const scoreResponse = await fetch('/scoring/score', {
    method: 'POST',
    headers: {
      'Authorization': \`Bearer \${token}\`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      amount: amount,
      receiver_upi_id: recipientUpi,
      timestamp: new Date().toISOString()
    })
  });
  
  const score = await scoreResponse.json();
  
  // Step 2: Handle based on risk category
  switch (score.category) {
    case 'HIGH':
      // Block transaction
      return {
        success: false,
        blocked: true,
        reason: score.recommendation,
        score: score.total_score
      };
      
    case 'MEDIUM':
      // Require additional verification
      const otpVerified = await requestAndVerifyOTP();
      if (!otpVerified) {
        return { success: false, reason: 'Verification failed' };
      }
      // Fall through to process
      
    case 'LOW':
      // Process normally
      return await executeTransfer(amount, recipientUpi);
  }
}`}
      />
    </div>
  )
}
