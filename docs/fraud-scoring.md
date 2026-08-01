# Fraud Scoring Engine

The Fraud Scoring Engine is the core risk assessment component of rage. It evaluates every transaction in real-time, producing a comprehensive risk score that determines whether the transaction should proceed, require additional verification, or be blocked.

## Scoring Architecture

The engine employs a hybrid approach combining machine learning models with rule-based heuristics. This dual methodology ensures that known fraud patterns are caught reliably while novel attack vectors can still be detected through behavioral anomalies.

### Hybrid Scoring Formula

```
Final Score = (ML Score × 0.60) + (Rule Score × 0.40)
```

The 60/40 weighting provides the flexibility of machine learning while maintaining the predictability of established rules. This ratio can be adjusted based on the maturity of the ML models and the specific threat landscape.

## Risk Factors

### Amount Analysis

Transaction amounts are evaluated against multiple baselines:

- **User History (State-Aware)** - Comparing current transaction against the user's specific historical average and maximums (fetched in real-time).
- **Population Norms** - Is this amount unusual for the general user population?
- **Recipient Context** - Checks if the recipient is in the user's list of previous successful transfers.

**Note:** The system uses a state-aware context loader to ensure new transactions are scored against the *latest* user profile, preventing false positives for known behavior.

Large deviations from expected amounts increase the risk score proportionally. A transaction that is 10x a user's average will score significantly higher than one that is 2x.

Weight: 20%

### Velocity Detection

Transaction velocity measures the frequency of payment activity:

- **Hourly Rate** - Number of transactions in the past 60 minutes
- **Daily Rate** - Cumulative transaction count for the current day
- **Amount Velocity** - Total value transferred in recent time windows

Rapid-fire transactions, especially those approaching or exceeding daily limits, indicate potential automated attacks or compromised accounts.

Weight: 15%

### Geographic Verification

Location data from the device is compared against established patterns:

- **Home Location** - Does the current location match the user's usual access points?
- **Travel Feasibility** - Could the user physically have moved from their last known location?
- **High-Risk Regions** - Is the transaction originating from or destined for a flagged geographic area?

Impossible travel (appearing in Mumbai and Delhi within 10 minutes) triggers immediate escalation.

Weight: 15%

### Device Fingerprinting

Each device is assigned a unique fingerprint based on multiple attributes:

- Hardware identifiers
- Screen resolution and density
- Browser or app characteristics
- Installed fonts and plugins
- Time zone and language settings

New devices, emulators, virtual machines, and rooted devices all contribute to elevated risk scores.

Weight: 12%

### Behavioral Biometrics

User behavior is continuously profiled:

- **Typing Dynamics** - Speed, rhythm, and pressure patterns during PIN entry
- **Touch Patterns** - How the user interacts with the screen (swipes, taps, scrolls)
- **Session Behavior** - Navigation patterns, time spent on screens, interaction sequences

Deviations from established behavioral baselines suggest potential account takeover.

Weight: 12%

### Time of Day Analysis

Transaction timing is evaluated against user patterns:

- **Usual Activity Hours** - When does this user typically transact?
- **Unusual Timing** - Late night transactions (2 AM - 5 AM) carry inherent risk
- **Pattern Breaks** - First-ever transaction at an unusual hour

Weight: 8%

### Recipient Risk

The receiving party is assessed independently:

- **Relationship History** - Has this sender transacted with this recipient before?
- **Recipient Profile** - What is the recipient's own risk history?
- **New Recipient** - First-time recipients receive elevated scrutiny

Weight: 10%

### Network Analysis

Connection characteristics are examined:

- **VPN Detection** - Is the user masking their true location?
- **Proxy Identification** - Is traffic being routed through intermediaries?
- **IP Reputation** - Has this IP address been associated with fraud?
- **Connection Stability** - Are there signs of session hijacking?

Weight: 8%

## Machine Learning Models

### XGBoost Classifier

The primary ML model is an XGBoost gradient boosting classifier trained on historical transaction data. Features include:

- All risk factors listed above
- Derived features (ratios, differences, velocities)
- Temporal features (day of week, hour, time since last transaction)
- Aggregated historical features (average amount, typical recipients)

The model outputs a probability score between 0 and 100.

### Isolation Forest

An unsupervised anomaly detection model runs alongside XGBoost to catch novel attack patterns. Isolation Forest identifies transactions that are fundamentally different from the norm, even if they don't match known fraud signatures.

Anomaly scores are incorporated into the final assessment, with highly anomalous transactions receiving additional scrutiny.

## Risk Categories

Based on the final score, transactions are classified:

| Score Range | Category | Action |
|-------------|----------|--------|
| 0 - 30 | LOW | Proceed immediately |
| 31 - 50 | MEDIUM | Proceed with logging |
| 51 - 70 | HIGH | Time-lock required |
| 71 - 100 | CRITICAL | Block transaction |

## Score Output Format

Each scoring operation produces a detailed result:

```json
{
  "transaction_id": "TXN00001234",
  "total_score": 67.5,
  "category": "HIGH",
  "should_block": false,
  "should_timelock": true,
  "recommendation": "High-risk indicators detected. Time-lock verification required.",
  "factors": [
    {
      "name": "amount",
      "score": 85,
      "weight": 0.20,
      "reason": "Amount is 8x user average",
      "severity": "HIGH"
    },
    {
      "name": "device",
      "score": 60,
      "weight": 0.12,
      "reason": "New device detected",
      "severity": "MEDIUM"
    }
  ]
}
```

## Model Training

The ML models are continuously improved through a feedback loop:

1. Transactions are scored and processed
2. Outcomes are tracked (successful, disputed, reported fraud)
3. Feedback is logged to training datasets
4. Models are periodically retrained with updated data
5. New models are validated against holdout sets before deployment

This cycle ensures the system adapts to evolving fraud patterns over time.

## Configuration

Key scoring parameters can be adjusted:

| Parameter | Description | Default |
|-----------|-------------|---------|
| ML_WEIGHT | Weight given to ML score | 0.60 |
| BLOCK_THRESHOLD | Score above which transactions are blocked | 80 |
| TIMELOCK_THRESHOLD | Score above which time-lock is required | 50 |
| NEW_USER_MULTIPLIER | Risk multiplier for new accounts | 1.2 |

## API Endpoints

- `GET /fraud/score/{transaction_id}` - Retrieve scoring details for a transaction
- `GET /fraud/history/{user_id}` - View scoring history for a user
- `GET /fraud/explain/{transaction_id}` - Detailed explanation of score factors
