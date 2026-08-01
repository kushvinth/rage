# Graph Analysis

The graph analysis subsystem detects fraud patterns that are invisible to transaction-level analysis. By constructing relationship networks between users, devices, and recipients, it identifies coordinated fraud rings, synthetic identities, and money laundering structures.

## Graph Structure

### Nodes

The graph contains several node types:

**User Nodes**
Represent individual accounts. Each user node stores:
- User identifier
- Risk score (calculated from graph position)
- Account creation date
- Verification level

**Device Nodes**
Represent unique device fingerprints. Properties include:
- Fingerprint hash
- Device type (mobile, emulator, desktop)
- First seen date
- Usage count

**Recipient Nodes**
Represent payment destination addresses (UPI IDs, bank accounts):
- Identifier
- Type (individual, merchant, utility)
- Cumulative received amount
- Unique sender count

**IP Nodes**
Represent network addressing:
- IP address or range
- Geolocation
- ISP information
- VPN/proxy flags

### Edges

Relationships between nodes:

**USES_DEVICE**
Connects users to devices they have transacted from.

**USED_IP**
Connects users to IP addresses they have appeared at.

**TRANSACTED_WITH**
Connects users to recipients they have paid. Weighted by transaction count and total amount.

**INITIATED**
Connects users to transaction records they created.

**SENT_TO**
Connects transactions to their recipients.

## Fraud Detection Algorithms

### Fraud Ring Detection

Fraud rings are groups of accounts controlled by the same entity. Detection focuses on shared resources:

**Device Sharing**
When multiple user accounts transact from the same device fingerprint, they are likely controlled by one person or organization. Legitimate device sharing (family tablets) is rare in payment contexts.

Detection process:
1. Identify all device nodes
2. For each device, collect predecessor user nodes
3. If user count exceeds threshold, flag as potential ring
4. Calculate ring confidence based on transaction patterns

**IP Clustering**
Similar accounts originating from the same IP addresses, especially over extended periods, suggest coordination. A higher threshold is used since IP sharing is more common (offices, mobile networks).

**Behavioral Similarity**
Even without shared resources, accounts may exhibit matching behavioral signatures:
- Same transaction timing patterns
- Same recipient selection patterns
- Same amount patterns

### Synthetic Identity Detection

Synthetic identities are fabricated accounts with no real person behind them. Graph indicators include:

**High Recipient Diversity**
Real users tend to pay the same recipients repeatedly (rent, utilities, friends). Synthetic accounts distribute payments across many unique recipients to avoid pattern detection.

**Unusual Connectivity**
Synthetic accounts often appear in dense clusters connected primarily to each other rather than to the broader user population.

**Sparse History**
Synthetic accounts lack the gradual relationship building of real accounts. They appear fully-formed with suspicious capability to transact immediately.

### Money Mule Detection

Money mules are accounts used to layer or move illicit funds:

**High PageRank**
PageRank measures node influence. An account receiving many incoming transactions from diverse sources, then sending to diverse destinations, exhibits high PageRank characteristic of mules.

**High Betweenness Centrality**
Accounts that bridge otherwise disconnected network components are often mules connecting legitimate-appearing and criminal networks.

**Rapid Flow-Through**
Funds that arrive and depart quickly, without the holding period typical of real users, indicate mule behavior.

## Graph Metrics

### PageRank

Measures overall node importance. In a transaction graph:
- High PageRank users are transaction hubs
- May indicate legitimate high-volume merchants
- Or may indicate money mule activity
- Context from other factors distinguishes the two

### Betweenness Centrality

Measures how often a node appears on shortest paths between other nodes:
- High betweenness indicates bridging role
- Critical for detecting accounts connecting fraud rings to legitimate economy
- Computationally expensive, sampled for large graphs

### Degree Centrality

Simple count of connections:
- High out-degree: Many unique recipients (suspicious for retail users)
- High in-degree: Many unique senders (merchant or mule)
- Asymmetric degree: Potential indicator of role specialization

### Clustering Coefficient

Measures how interconnected a node's neighbors are:
- High clustering: Node exists within tight-knit group
- Low clustering: Node bridges disparate groups
- Fraud rings tend to have high internal clustering

## Risk Score Calculation

Graph position contributes to overall user risk:

| Factor | Score Contribution |
|--------|-------------------|
| In fraud ring | +50 |
| Synthetic identity suspect | +40 |
| High PageRank (top 5%) | +20 |
| High betweenness (top 5%) | +15 |
| Multiple devices (>2) | +10 per additional device |
| Shares device with flagged user | +30 |

Final graph risk is capped at 100 and combined with transaction-level scoring.

## Analysis Workflow

### Batch Analysis

Periodic full-graph analysis runs nightly:

1. Load recent transaction data (configurable window)
2. Construct graph from transactions
3. Run fraud ring detection
4. Run synthetic identity detection
5. Calculate centrality metrics
6. Update user risk scores
7. Store results for query and dashboard

### Real-Time Updates

Transaction events trigger incremental graph updates:

1. New transaction arrives
2. Add/update relevant nodes and edges
3. Check sender against known fraud rings
4. Check recipient against flagged accounts
5. Quick centrality estimate for anomaly detection
6. Full metrics recalculated in batch

## Data Storage

Graph data can be stored in:

**In-Memory (NetworkX)**
Default for development and small deployments. Fast query performance, no external dependencies. Data rebuilds from transaction database on restart.

**Neo4j**
Production option for persistent graph storage. Supports larger graphs, complex queries, and visualization. Provides native graph algorithms.

## Visualization

Graph structure can be exported for visualization:

- GraphML format for tool import
- JSON format for web visualization
- Direct Neo4j browser for exploration

## Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| MIN_RING_SIZE | Minimum users to constitute a ring | 2 |
| DEVICE_SHARING_THRESHOLD | Max legitimate device sharers | 2 |
| IP_SHARING_THRESHOLD | Max legitimate IP sharers | 5 |
| PAGERANK_THRESHOLD | Top percentile for risk contribution | 5% |
| ANALYSIS_WINDOW_DAYS | Transaction history for graph building | 30 |

## API Endpoints

- `GET /graph/rings` - List detected fraud rings
- `GET /graph/user/{user_id}` - User's graph context and risk
- `GET /graph/stats` - Overall graph statistics
- `POST /graph/analyze` - Trigger on-demand analysis
- `GET /graph/export` - Export graph in specified format
