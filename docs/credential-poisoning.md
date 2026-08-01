# Credential Poisoning

Credential poisoning is an offensive defense strategy that plants trackable fake credentials into the ecosystem. When these poisoned credentials appear in phishing campaigns, data breaches, or dark web marketplaces, their usage immediately reveals compromise.

## Strategy

Traditional security waits for attackers to act, then responds. Credential poisoning inverts this dynamic by seeding the environment with monitored traps. The approach is inspired by canary tokens and honeypots but applies specifically to authentication credentials.

The key insight is that stolen credentials will eventually be used. By controlling some of the credentials that get stolen, defenders gain early warning of breaches and visibility into attacker infrastructure.

## Types of Poisoned Credentials

### Poisoned Email Addresses

Email addresses that appear in user databases, marketing lists, or exported backups:

- Fully functional email accounts that receive and log all messages
- Designed to look like legitimate user accounts (realistic names and domains)
- Any login attempt, password reset, or phishing target triggers alerts
- Used to track which databases have been compromised

### Poisoned Phone Numbers

Phone numbers that appear in user records:

- Routed to monitoring systems rather than real users
- SMS messages are logged and analyzed
- Call attempts trigger immediate alerts
- Often the first indicator of SIM swap attacks in progress

### Poisoned UPI Identifiers

Payment addresses that look like regular user accounts:

- Any payment sent to these addresses triggers investigation
- Helps identify money mule recruitment attempts
- Tracks which payment fraud rings are active

### Poisoned Bank Accounts

Account numbers with embedded watermarks:

- Appear valid and pass basic validation checks
- Any ACH, wire, or payment attempt is flagged
- Watermarks survive account number manipulation attempts
- Links attempted transactions back to specific breach sources

## Credential Generation

Poisoned credentials are generated with specific properties:

### Authenticity

Credentials must appear legitimate:

- Names drawn from realistic distributions
- Email domains matching company patterns
- Phone numbers in valid ranges with proper area codes
- Account numbers passing checksum validation

### Traceability

Each credential contains hidden tracking information:

- Unique identifier embedded in the credential structure
- Creation timestamp encoded in non-obvious ways
- Source marker indicating where the credential was planted
- Watermarks that survive common masking attempts

### Uniqueness

No two poisoned credentials share identifiable patterns:

- Generated using cryptographically secure random sources
- Distributed across credential space to avoid clustering
- Rotated periodically to maintain freshness

## Deployment Locations

Poisoned credentials are strategically placed:

### Database Records

Inserted into user tables at low rates (typically 1-2%):

- Mixed with real records to be indistinguishable in bulk exports
- Spread across different account creation dates
- Associated with realistic but inactive activity patterns

### Backup Systems

Included in backup files that might be accessed improperly:

- Database dumps contain poisoned records
- Exported CSV files include poisoned entries
- API responses may include poisoned data in certain contexts

### Configuration Files

Planted in locations attackers commonly search:

- Environment files with fake API keys
- Configuration databases with false credentials
- Test accounts that appear to have elevated privileges

## Detection and Response

When a poisoned credential is used:

### Immediate Actions

1. Alert generated to security operations team
2. Source marker decoded to identify the breach point
3. Usage context captured (IP, device, timestamp)
4. Associated attacker infrastructure logged

### Investigation

- Which system was the credential extracted from?
- When was the breach likely to have occurred?
- What other credentials might be compromised?
- Is this part of a broader campaign?

### Remediation

- Affected systems are audited and secured
- Legitimate credentials from the same source are rotated
- Enhanced monitoring deployed for related assets
- Attacker infrastructure shared with threat intelligence networks

## Credential Properties

Each poisoned credential record includes:

| Property | Description |
|----------|-------------|
| poison_id | Unique identifier for the credential |
| credential_type | Type (email, phone, upi, bank_account) |
| credential_value | The actual fake credential |
| watermarks | Embedded tracking information |
| planted_location | Where the credential was placed |
| is_used | Whether the credential has been triggered |
| usage_count | Number of times the credential appeared |
| first_triggered_at | Timestamp of first usage attempt |
| attacker_contexts | Array of captured usage contexts |

## Privacy and Compliance

Poisoned credentials are designed to minimize privacy impact:

- They do not correspond to real individuals
- They are clearly marked in internal systems
- They never interact with actual user data
- Usage tracking applies only to the fake credentials
- Deletion upon request is straightforward since no real data is attached

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| POISON_RATE | Percentage of records that are poisoned | 2% |
| ROTATION_PERIOD | How often credentials are refreshed | 90 days |
| WATERMARK_BITS | Information encoded in watermarks | 64 |
| ALERT_THRESHOLD | Usages before escalation | 1 |

## API Endpoints

- `POST /poison/generate` - Create a new poisoned credential
- `GET /poison/check/{credential}` - Check if a credential is poisoned
- `GET /poison/alerts` - List triggered credential alerts
- `GET /poison/usage/{poison_id}` - View usage details for a specific credential
