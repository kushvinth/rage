# Synapse Federated Learning

Synapse is rage's federated learning system for sharing fraud patterns across institutions without exposing sensitive transaction data. It enables collective defense where an attack detected at one institution immediately strengthens protection at all participating institutions.

## Federated Learning Concept

Traditional machine learning requires centralizing data for training. In financial services, this is problematic:

- Regulatory restrictions prevent sharing customer data
- Competitive concerns limit cooperation
- Data transfer creates security risks
- Centralized repositories become attack targets

Federated learning solves these challenges by bringing models to data rather than data to models. Each institution trains locally, and only model updates are shared.

## Synapse Architecture

### Local Processing

Each rage installation operates independently:

1. Transactions are processed through the local fraud scorer
2. Fraud patterns are extracted from detected incidents
3. Patterns are encoded into anonymized embeddings
4. Embeddings capture pattern structure without transaction details

### Pattern Encoding

Fraud patterns are represented as fixed-length embedding vectors:

```
Original Pattern:
- Attack type: velocity_spike
- Time window: 5 minutes
- Transaction count: 15
- Amount pattern: small-then-large
- Device consistency: new device

Encoded Embedding:
[0.8, 0.2, 0.15, 0.9, 0.3, 0.1, 0.7, 0.4, 0.5, 0.6]
```

The embedding captures the pattern's essential characteristics while removing any specific identifiers, amounts, or timestamps.

### Broadcast Protocol

When a new pattern is detected:

1. Pattern is encoded to embedding
2. A cryptographic hash is computed for deduplication
3. The pattern is signed with the institution's key
4. Broadcast message is sent to peer nodes

Message format:
```json
{
  "pattern_type": "velocity_spike",
  "pattern_hash": "a8f3...",
  "embedding": [0.8, 0.2, ...],
  "signature": "HMAC-SHA256 signature",
  "source_institution": "institution_hash",
  "timestamp": "2024-01-10T12:00:00Z",
  "severity": "HIGH",
  "occurrence_count": 5
}
```

### Reception and Integration

Receiving institutions:

1. Verify the signature against known institution keys
2. Check the pattern hash for duplicates
3. Validate embedding dimensions and ranges
4. Store the pattern in local pattern database
5. Integrate pattern into local detection models

### Model Updates

Periodically, institutions share model weight deltas:

1. Local model is trained on recent data
2. Weight changes are computed (new weights minus previous)
3. Deltas are encrypted before broadcast
4. Receiving institutions decrypt and merge deltas
5. Weighted averaging prevents any single institution from dominating

## Pattern Types

Synapse shares several categories of fraud patterns:

### Velocity Patterns
Unusual transaction frequency signatures. Encoded features include:
- Time window of spike
- Transaction count
- Amount progression
- Device consistency

### Device Patterns
Suspicious device characteristics:
- Emulator signatures
- Virtual machine fingerprints
- Device farm indicators
- Rooting/jailbreak signals

### Geographic Patterns
Location-based anomalies:
- Impossible travel sequences
- High-risk region correlations
- VPN/proxy signatures

### Behavioral Patterns
User interaction anomalies:
- Typing speed deviations
- Navigation pattern changes
- Session timing abnormalities

### Ring Patterns
Coordinated fraud structures:
- Shared device fingerprints
- Circular transaction flows
- Identity document reuse

## Privacy Preservation

Synapse is designed to share knowledge without exposing data:

### No Raw Data

Embeddings are one-way transformations. The original transaction data cannot be reconstructed from the embedding.

### Institution Anonymization

Source institutions are identified by hash, not name. This prevents competitive intelligence gathering through fraud pattern analysis.

### Differential Privacy

Random noise is added to embeddings before sharing. This mathematically guarantees that individual transactions cannot be identified, even with auxiliary information.

### Aggregation

Model updates aggregate across many transactions. No single transaction's contribution can be isolated.

## Trust Model

Participation in Synapse requires:

### Institution Verification

New participants must be verified before joining:
- Regulatory standing confirmed
- Security assessment completed
- Key exchange performed
- Monitoring period observed

### Signature Validation

All broadcast messages are cryptographically signed:
- HMAC ensures message integrity
- Institution keys prevent spoofing
- Timestamp prevents replay attacks
- Hash prevents duplicate processing

### Reputation Scoring

Institutions earn reputation based on:
- Pattern quality (confirmed fraud correlation)
- Uptime and reliability
- False positive rate
- Response time

Low-reputation institutions have reduced influence on model updates.

## Synapse Communication

### gRPC Transport

Inter-institution communication uses gRPC for:
- Efficient binary serialization
- Bidirectional streaming for real-time updates
- Strong typing for message validation
- Built-in authentication support

### Encryption

All traffic is encrypted:
- TLS 1.3 for transport security
- Payload encryption for pattern embeddings
- Forward secrecy to protect historical data

## Local Pattern Storage

Received patterns are stored locally:

| Property | Description |
|----------|-------------|
| pattern_type | Category of pattern |
| pattern_hash | Unique identifier for deduplication |
| embedding | Vector representation |
| source_institution | Hashed identifier of source |
| severity | LOW, MEDIUM, HIGH, CRITICAL |
| occurrence_count | How many times seen at source |
| created_at | When first received |
| local_matches | Count of local matches |

## Integration with Fraud Scoring

Synapse patterns enhance local fraud detection:

1. Incoming transaction features are extracted
2. Features are compared against stored pattern embeddings
3. Cosine similarity identifies matching patterns
4. Matches contribute to fraud score
5. Multiple matches across pattern types increase risk

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| SYNC_INTERVAL | How often to broadcast patterns | 5 minutes |
| MAX_PATTERNS | Maximum patterns to store locally | 10,000 |
| MIN_CONFIDENCE | Minimum confidence to broadcast | 0.8 |
| EMBEDDING_DIMENSION | Size of pattern embeddings | 64 |
| PEER_TIMEOUT | Connection timeout for peers | 30 seconds |

## API Endpoints

- `POST /synapse/propagate` - Broadcast a local pattern
- `GET /synapse/patterns` - List stored patterns
- `POST /synapse/sync` - Force synchronization cycle
- `GET /synapse/peers` - List connected peer institutions
- `GET /synapse/stats` - View synchronization statistics
