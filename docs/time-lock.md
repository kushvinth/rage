# Transaction Time-Lock

Transaction time-lock is a verification mechanism that delays high-risk transactions until additional authentication is completed. It provides a critical window for users to recognize and cancel unauthorized payments.

## Purpose

Many fraud attacks rely on speed. Attackers know that once funds are transferred, recovery is difficult. Time-lock counters this by introducing mandatory delays that:

1. Give legitimate users time to notice unauthorized activity
2. Require attackers to maintain access for extended periods
3. Allow automated systems to perform deeper analysis
4. Enable out-of-band verification through secondary channels

## How Time-Lock Works

### Lock Initiation

When a transaction's fraud score exceeds the time-lock threshold:

1. The transaction is created but not executed
2. A time-lock record is generated with a release timestamp
3. The user is notified that verification is required
4. Funds are reserved but not transferred

### Verification Period

During the lock period:

- The user may complete verification to release the transaction
- The user may explicitly cancel the transaction
- Additional fraud analysis continues in the background
- If the lock expires without action, the transaction is cancelled

### Verification Methods

Multiple verification options are available:

**OTP Verification**
A one-time password is sent to the registered mobile number. The user must enter this code to proceed. This confirms possession of the registered device.

**Biometric Confirmation**
Fingerprint or facial recognition on the user's device. This confirms the physical presence of the authorized user.

**PIN Re-entry**
Requiring the transaction PIN to be entered again, after a cooling period. This catches cases where the initial entry was observed or captured.

**Call-Back Verification**
For highest-risk transactions, a verification call is initiated to the registered phone number. The user confirms the transaction verbally.

### Lock Duration

Lock duration scales with risk level:

| Risk Score | Lock Duration | Verification Required |
|------------|---------------|----------------------|
| 51 - 60 | 5 minutes | OTP |
| 61 - 70 | 15 minutes | OTP + Biometric |
| 71 - 80 | 1 hour | OTP + Biometric + PIN |
| 81+ | 24 hours | Call-back verification |

## Time-Lock Properties

Each time-lock record includes:

| Property | Description |
|----------|-------------|
| timelock_id | Unique identifier for the lock |
| transaction_id | Associated transaction |
| lock_until | Timestamp when lock expires |
| lock_duration_minutes | How long the lock lasts |
| verification_type | Required verification method |
| is_verified | Whether verification completed |
| is_released | Whether transaction was released |
| is_blocked | Whether transaction was blocked |
| reason | Why the lock was applied |
| created_at | When the lock was created |
| verified_at | When verification completed |

## User Experience

### Initial Notification

When a transaction is time-locked, the user sees:

```
Your transaction of Rs. 50,000 to merchant@upi has been
placed on hold for your protection.

This transaction will be held for 1 hour to ensure security.

To proceed:
- Complete verification now, OR
- Wait for the hold period to expire, OR
- Cancel this transaction if you didn't initiate it

[Verify Now]  [Cancel Transaction]
```

### Verification Flow

The verification process is designed to be straightforward:

1. User taps "Verify Now"
2. OTP is sent to registered mobile
3. User enters OTP
4. If additional verification required, biometric prompt appears
5. Upon successful verification, transaction proceeds
6. Confirmation message displayed

### Cancellation

If the user recognizes the transaction as fraudulent:

1. User taps "Cancel Transaction"
2. Confirmation prompt appears
3. Transaction is marked as cancelled
4. Reserved funds are released
5. Incident is logged for investigation

## Attack Resistance

Time-lock is specifically designed to resist several attack patterns:

### Session Hijacking

Even if an attacker takes over a session, they cannot complete verification without:
- Access to the registered mobile device (for OTP)
- Physical presence of the user (for biometric)
- Knowledge of the PIN (separate from session)

### SIM Swap Attacks

For high-value transactions, call-back verification requires answering the registered number. Recent SIM swaps are detected through carrier integration.

### Phishing

Time-lock notifications create a second chance for users to recognize they've been phished. The delay between initiating the transaction and it completing gives aware users an opportunity to intervene.

### Automated Attacks

Bots and automated scripts cannot complete biometric verification. The human element requirement defeats purely automated account takeover.

## Administrative Controls

Security teams can:

- Adjust lock thresholds per user or user segment
- Mandate locks for specific transaction types
- Override locks for verified legitimate activity
- View pending locks across the system
- Release or block locks manually in exceptional cases

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| TIMELOCK_THRESHOLD | Score above which locks apply | 50 |
| MIN_LOCK_DURATION | Shortest possible lock | 5 minutes |
| MAX_LOCK_DURATION | Longest possible lock | 24 hours |
| OTP_EXPIRY | How long OTPs remain valid | 10 minutes |
| BIOMETRIC_TIMEOUT | Time allowed for biometric | 60 seconds |

## API Endpoints

- `POST /timelock/initiate` - Create a time-lock for a transaction
- `POST /timelock/verify` - Submit verification credentials
- `POST /timelock/release/{lock_id}` - Release a verified lock
- `POST /timelock/cancel/{lock_id}` - Cancel a locked transaction
- `GET /timelock/status/{transaction_id}` - Check lock status
- `GET /timelock/pending` - List all pending locks (admin)
