# Shadow Transactions

Shadow transactions are a deception-based security mechanism designed to expose man-in-the-middle attacks and other interception attempts. They function as invisible honeypots within the payment flow.

## Concept

When a user initiates a payment, the system may silently generate one or more shadow transactions alongside the real one. These shadows appear identical to legitimate transactions from an attacker's perspective but are designed to be undetectable and harmless.

If an attacker intercepts the communication channel and attempts to modify or redirect a shadow transaction, the system immediately detects the intrusion. This approach shifts the advantage from attacker to defender: the attacker cannot distinguish real targets from traps.

## How Shadow Transactions Work

### Generation

Shadow transactions are generated based on several triggers:

1. **Probabilistic Insertion** - A configurable percentage of transactions receive shadows
2. **Risk-Based Insertion** - Higher-risk contexts (new device, unusual timing) receive more shadows
3. **Targeted Insertion** - Users with recent suspicious activity receive mandatory shadows

Each shadow is crafted to appear legitimate:

- Realistic small amounts (typically under 10 rupees)
- Valid recipient addresses (pointing to monitored shadow accounts)
- Consistent metadata with the user's normal patterns

### Transmission

Shadows are transmitted alongside real transactions in the same API request. From the network layer, they are indistinguishable. The backend processes them with delays that mirror normal transaction timing.

### Verification

When a response returns:

- If the shadow response matches expected parameters, the channel is clean
- If the shadow response is modified, delayed, or missing, interception is detected
- If the shadow is actually executed (funds attempted to be moved), an active attack is confirmed

### Response to Detection

When a shadow transaction reveals an attack:

1. The real transaction is immediately cancelled or reversed
2. The user receives a detailed alert explaining what was prevented
3. The session is invalidated and re-authentication required
4. Forensic data (attacker IP, device fingerprint, session details) is captured
5. The incident is logged for security team review

## Shadow Transaction Properties

Each shadow transaction includes:

| Property | Description |
|----------|-------------|
| shadow_tx_id | Unique identifier for the shadow |
| user_id | Associated user (for correlation) |
| amount | Small decoy amount (0.01 - 10.00) |
| receiver_upi | Shadow receiver address (monitored) |
| session_fingerprint | Device/session identifier |
| is_triggered | Whether the shadow was triggered by an attacker |
| attacker_data | Captured information if triggered |
| created_at | Timestamp of creation |

## Attack Detection Scenarios

### Man-in-the-Middle Modification

Attacker intercepts and modifies transaction details:

```
User Request:     Send 500 to bob@upi
Attacker Modifies: Send 500 to attacker@upi
Shadow in Request: Send 0.50 to shadow@monitor
Attacker Also Modifies: Send 0.50 to attacker@upi
Backend Detects:  Shadow recipient mismatch
Result:           Real transaction blocked, attack exposed
```

### Replay Attack

Attacker captures and replays a transaction:

```
Original Transaction: Processed at 10:00 AM with Shadow-A
Replayed Transaction: Same request at 10:05 AM
Backend Detects:      Shadow-A already processed, duplicate detected
Result:               Replay rejected, investigation triggered
```

### Session Hijacking

Attacker takes over a legitimate session:

```
User Session: Fingerprint FP-12345
Attacker Uses: Different fingerprint FP-99999
Shadow Response: Fingerprint mismatch detected
Result:          Session terminated, user notified
```

## Shadow Account Infrastructure

Shadow receiver accounts are special monitored endpoints:

- They accept incoming shadow transactions
- They never complete actual fund transfers
- Any attempt to interact with received shadow funds triggers alerts
- They maintain detailed logs of all interaction attempts

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| SHADOW_PROBABILITY | Percentage of transactions receiving shadows | 20% |
| SHADOW_AMOUNT_MIN | Minimum shadow transaction amount | 0.01 |
| SHADOW_AMOUNT_MAX | Maximum shadow transaction amount | 10.00 |
| SHADOW_RECEIVER_POOL | Number of shadow receiver addresses | 100 |
| HIGH_RISK_SHADOW_COUNT | Shadows per high-risk transaction | 3 |

## Privacy Considerations

Shadow transactions are designed with privacy in mind:

- Shadows use synthetic recipient addresses, not real user data
- Shadow amounts are negligible and never actually transferred
- Shadow metadata is isolated from real transaction records
- Users are never charged for shadow transactions

## API Endpoints

- `POST /shadow/generate` - Create shadow transactions for a payment
- `GET /shadow/verify/{shadow_id}` - Check if a shadow was triggered
- `GET /shadow/report` - Retrieve triggered shadow statistics
- `GET /shadow/forensics/{shadow_id}` - Access captured attacker data
