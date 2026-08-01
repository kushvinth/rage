# Admin Dashboard

The Admin Dashboard provides real-time visibility into fraud prevention operations. It consolidates transaction monitoring, risk assessment, fraud ring detection, and pattern analysis into a unified interface for security operations teams.

## Dashboard Overview

The dashboard is a standalone React application that communicates with the rage backend API. It runs on port 9000 by default and provides the following capabilities:

- Real-time transaction and fraud statistics
- Geographic visualization of fraud activity
- Transaction simulation and scoring sandbox
- User risk profiles and management
- Fraud ring visualization
- Pattern library management

## Dashboard Components

### Statistics Panel

The main statistics panel displays key metrics updated in real-time:

**Total Users**
Current count of registered user accounts.

**Total Transactions**
Cumulative transaction count across all time periods.

**Shadow Transactions**
Number of active decoy transactions deployed.

**High Risk Alerts**
Count of transactions that scored in the HIGH risk category.

**Blocked Transactions**
Total transactions that were blocked due to fraud indicators.

### Fraud Threat Map

A geographic visualization showing fraud activity concentration across India:

- Heat map overlay indicates activity intensity by region
- Major cities are labeled when fraud density exceeds threshold
- Color gradient from yellow (low) to red (critical)
- Updates dynamically as new fraud is detected

The map helps identify emerging fraud hotspots and geographic patterns that may indicate coordinated campaigns or regional fraud rings.

### Recent Alerts

A scrollable list of the most recent high-risk transactions:

- Risk category badge (HIGH, MEDIUM, CRITICAL)
- Total fraud score
- Block status indicator
- Timestamp of occurrence

Clicking an alert opens detailed information about the transaction and its scoring factors.

### Fraud Distribution

Visual breakdown of transaction risk categories:

- Percentage of LOW, MEDIUM, HIGH risk transactions
- Progress bars showing relative proportions
- Trend indicators compared to previous periods

This provides at-a-glance understanding of overall platform risk posture.

## Dashboard Pages

### Transactions

The Transactions page provides detailed transaction management:

**Filtering**
Filter transactions by:
- Risk category (ALL, HIGH, MEDIUM, BLOCKED)
- Date range
- Amount range
- User identifier

**Transaction Table**
Each transaction displays:
- Reference ID
- Amount
- Status (COMPLETED, TIMELOCKED, BLOCKED)
- Risk category
- Fraud score
- Timestamp

**Actions**
For each transaction:
- View detailed scoring breakdown
- View user profile
- Export transaction details
- Add investigation notes

### Users

The Users page displays all registered accounts:

**User Cards**
Each user shows:
- Full name and email
- UPI identifier
- Current wallet balance
- Spending limit
- Calculated risk score

**Risk Indicators**
Color-coded risk levels:
- Green: Low risk (score 0-40)
- Yellow: Medium risk (score 41-70)
- Red: High risk (score 71-100)

**User Actions**
- View transaction history
- View device associations
- Adjust spending limits
- Add to watchlist
- Suspend account

### Fraud Rings

The Fraud Rings page visualizes detected coordinated fraud:

**Graph Statistics**
- Total nodes in the fraud graph
- Total edges (relationships)
- Number of detected fraud rings

**Ring Details**
For each detected ring:
- Number of users involved
- Shared device fingerprint
- List of associated user emails
- Ring severity assessment

**High Risk Users**
Users with elevated graph-based risk scores are listed with:
- User identifier
- Risk score
- Contributing factors

### Sandbox

The Sandbox page allows simulation of transactions to test fraud scoring:

**Simulation Parameters**
Configurable inputs:
- Transaction amount
- Receiver UPI address
- VPN status (on/off)
- Emulator status (on/off)
- New device flag
- Hour of day

**Results Display**
After simulation:
- Total fraud score
- Risk category
- Block/allow recommendation
- Detailed factor breakdown with individual scores

The sandbox is useful for:
- Testing new scoring configurations
- Training security teams
- Investigating false positives
- Understanding edge cases

### Patterns

The Patterns page displays the fraud pattern library from Synapse:

**Pattern Statistics**
Counts by pattern type:
- Velocity spike patterns
- Device farm patterns
- Ring detected patterns
- Account takeover patterns

**Pattern List**
Each pattern shows:
- Pattern type
- Severity (LOW, MEDIUM, HIGH, CRITICAL)
- Pattern hash (unique identifier)
- Occurrence count
- Source institution (hashed)

**Synapse Information**
Educational section explaining:
- How federated learning works
- What protocols are used (gRPC, PyTorch)
- How patterns are validated (HMAC)

## Real-Time Updates

The dashboard employs several mechanisms for real-time data:

**Polling**
Components poll the backend API at configurable intervals (default 10 seconds) for updated statistics.

**Refresh Control**
A manual refresh button triggers immediate data reload across all components.

**Time Display**
A live clock shows current time, confirming the dashboard is active and updating.

## Authentication

Dashboard access requires authentication:

- Separate admin credentials from regular user accounts
- Session timeout after inactivity
- Audit logging of all admin actions
- Role-based access control (viewer, analyst, administrator)

## Technical Details

### Frontend Stack

- React 18 for component framework
- Vite for build tooling
- Tailwind CSS for styling
- Recharts for data visualization
- React Router for navigation

### API Integration

All data is fetched from the rage backend API:

| Endpoint | Purpose |
|----------|---------|
| GET /admin/stats | Dashboard statistics |
| GET /admin/fraud-heatmap | Geographic data |
| GET /admin/recent-alerts | Alert list |
| GET /admin/transactions | Transaction data |
| GET /admin/users | User list |
| GET /admin/fraud-rings | Ring detection |
| GET /admin/patterns | Pattern library |
| POST /admin/sandbox/simulate | Score simulation |

### Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| VITE_API_BASE | Backend API URL | http://localhost:8000 |
| REFRESH_INTERVAL | Auto-refresh period (ms) | 10000 |
| SESSION_TIMEOUT | Inactivity timeout (min) | 30 |

## Deployment

The dashboard can be deployed:

**Development**
```bash
cd admin
npm install
npm run dev
```

**Production**
```bash
cd admin
npm run build
# Serve dist/ folder with web server
```

The production build generates static files that can be served by any web server (nginx, Apache, CDN).
