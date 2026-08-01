# rage System Documentation

> **rage** - Proactive AI Fraud Detection System  
> A comprehensive fraud detection platform built for the Indian UPI payment ecosystem.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Running the System](#running-the-system)
4. [Component Deep Dive](#component-deep-dive)
5. [Data Models & Parameters](#data-models--parameters)
6. [API Reference](#api-reference)
7. [Frontend Integration](#frontend-integration)
8. [Current Status & Limitations](#current-status--limitations)

---

## System Overview

rage is a real-time fraud detection system designed to protect UPI (Unified Payments Interface) transactions. It employs multiple layers of defense:

| Layer | Purpose | Status |
|-------|---------|--------|
| **AI Fraud Scoring** | Score transactions 0-100 based on 8 risk factors | ✅ Working |
| **Shadow Transactions** | Decoy transactions to detect MITM attacks | ✅ Working |
| **Credential Poisoning** | Generate honeypot credentials to trap attackers | ✅ Working |
| **Transaction Time-Lock** | Hold risky transactions for verification | ✅ Working (in-memory) |
| **Dynamic Spend Control** | Risk-based spending limits | ✅ Working |
| **Federated Learning** | Share fraud patterns across institutions | ✅ Working (simulated) |
| **React Dashboard** | Admin monitoring UI | ⚠️ Needs Integration |

---

## Architecture

### Service Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                         rage SYSTEM                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Frontend  │    │   Backend   │    │  PostgreSQL │         │
│  │   (React)   │◄──►│  (FastAPI)  │◄──►│   Database  │         │
│  │  Port 5173  │    │  Port 8000  │    │  Port 5433  │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│                            │                                    │
│                     ┌──────┴──────┐                            │
│                     │   pgAdmin   │                            │
│                     │  Port 5050  │                            │
│                     └─────────────┘                            │
│                                                                 │
│  ┌─────────────┐                                               │
│  │    MITM     │  (Optional - for attack simulation)          │
│  │   Proxy     │                                               │
│  │  Port 5000  │                                               │
│  └─────────────┘                                               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Backend** | Python 3.11 + FastAPI | REST API server |
| **Frontend** | React + Vite | Payment app UI |
| **Database** | PostgreSQL 15 | Persistent storage |
| **ORM** | SQLAlchemy 2.0 | Database abstraction |
| **Auth** | JWT (PyJWT) | User authentication |
| **Admin** | SQLAdmin | Database admin UI at `/admin` |
| **AI/ML** | NumPy, NetworkX | Scoring algorithms |

---

## Running the System

### Option 1: Docker Compose (Recommended)

```bash
cd /media/mohana/New\ Volume5/vortex/rage
docker-compose up --build
```

**Access Points:**
- **Frontend (PayApp):** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **SQLAdmin Panel:** http://localhost:8000/admin
- **pgAdmin:** http://localhost:5050 (Email: `admin@rage.com` / Pass: `admin123`)

### Option 2: Manual Start

```bash
# Terminal 1: Start PostgreSQL (if not using Docker)
docker run -d --name rage-db -e POSTGRES_USER=rage -e POSTGRES_PASSWORD=rage_password -e POSTGRES_DB=rage_db -p 5433:5432 postgres:15

# Terminal 2: Start Backend
cd backend
pip install -r requirements.txt
export DATABASE_URL=postgresql://rage:rage_password@localhost:5433/rage_db
uvicorn main:app --port 8000 --reload

# Terminal 3: Start Frontend
cd payapp
npm install
npm run dev
```

### Verifying the System

```bash
python3 verify_rage.py
```

This script tests all API endpoints and reports status.

---

## Component Deep Dive

### 1. AI Fraud Scoring (`/backend/ai/fraud_scorer.py`)

**What it does:** Scores every transaction from 0 (safe) to 100 (fraudulent) using 8 weighted risk factors.

**Risk Factors & Weights:**

| Factor | Weight | What it Measures |
|--------|--------|------------------|
| `amount` | 20% | Unusual transaction amounts vs user history |
| `velocity` | 15% | Too many transactions in short time |
| `geographic` | 12% | Location anomalies, VPN usage |
| `device_trust` | 15% | Unknown devices, emulators |
| `behavioral` | 12% | Typing speed, interaction patterns |
| `time_of_day` | 8% | Transactions at unusual hours (2-5 AM) |
| `recipient` | 10% | First-time or flagged recipients |
| `network` | 8% | IP reputation, VPN detection |

**Score Categories:**
- **0-30 (LOW):** Auto-approve
- **31-70 (MEDIUM):** Review recommended, maybe time-lock
- **71-100 (HIGH):** Block transaction

**Data Flow:**
```
Transaction Data → Normalize Features → Apply Weights → Sum Scores → Category + Recommendation
```

**Example Input:**
```python
{
    "amount": 50000,           # Transaction amount in INR
    "receiver_upi_id": "unknown@upi",
    "timestamp": "2024-01-09T03:00:00"  # 3 AM - suspicious
}
```

**Example Output:**
```json
{
    "total_score": 72.5,
    "category": "HIGH",
    "recommendation": "Block: Multiple high-risk factors detected.",
    "factors": [
        {"name": "amount", "score": 95, "severity": "CRITICAL", "reason": "10x your max"},
        {"name": "time_of_day", "score": 70, "severity": "HIGH", "reason": "Transaction at 3 AM"}
    ]
}
```

---

### 2. Shadow Transaction Layer (`/backend/shadow_layer.py`)

**What it does:** Creates decoy "shadow" transactions to detect Man-in-the-Middle (MITM) attacks.

**How it works:**
1. Before a real transaction, create a shadow with the intended recipient
2. If an attacker intercepts and modifies the recipient, the shadow comparison reveals tampering
3. Real transaction is blocked if shadow was tampered with

**Data Stored:**
```python
{
    "shadow_id": "SHADOW-ABC123",
    "intended_recipient": "merchant@upi",
    "amount": 1000,
    "timestamp": "2024-01-09T10:00:00"
}
```

**Detection Logic:**
```
If received_recipient != intended_recipient:
    → MITM ATTACK DETECTED
    → Block real transaction
    → Log attacker UPI
```

---

### 3. Credential Poisoning (`/backend/credential_poisoning.py`)

**What it does:** Generates realistic fake Indian credentials as honeypots to detect credential theft.

**Credential Types Generated:**

| Type | Example | Format |
|------|---------|--------|
| UPI ID | `priya.sharma@okaxis` | Indian names + UPI handles |
| Phone | `9876543210` | Valid Indian mobile format |
| Email | `rajesh.kumar@gmail.com` | Realistic Indian emails |
| Bank Account | `12345678901234` | 14-digit format |
| Credit Card | `4532-XXXX-XXXX-1234` | Visa/Mastercard prefix |

**Watermarking:** Each credential has an embedded tracking ID that identifies when/where it was used by an attacker.

---

### 4. Transaction Time-Lock (`/backend/time_lock.py`)

**What it does:** Temporarily holds risky transactions for OTP/PIN verification.

**Lock Durations by Risk:**
- LOW: 3 minutes
- MEDIUM: 5 minutes  
- HIGH: 10 minutes

**Verification Types:**
- OTP (6-digit code via SMS)
- PIN (4-digit user PIN)

**Data Structure:**
```python
{
    "lock_id": "LOCK-XYZ789",
    "transaction_id": "TX-123",
    "lock_until": "2024-01-09T10:05:00",
    "verification_type": "OTP",
    "otp_code": "123456",  # Simulated SMS
    "attempts": 0,
    "max_attempts": 3
}
```

> **Note:** Currently uses in-memory storage. Database persistence requires a valid `transaction_id` FK.

---

### 5. Dynamic Spend Control (`/backend/spend_control.py`)

**What it does:** Adjusts daily spending limits based on detected risk.

**Default Limits:**
- Base daily limit: ₹50,000
- Multipliers by risk:
  - LOW: 1.0x (no change)
  - MEDIUM: 0.5x (₹25,000)
  - HIGH: 0.2x (₹10,000)

**Features:**
- Automatic daily reset at midnight
- Temporary limit increases (with reason logging)
- Per-user limit tracking

---

### 6. Federated Learning - SynapseSync (`/backend/synapse_sync.py`)

**What it does:** Shares fraud patterns across multiple financial institutions (simulated for demo).

**How it works:**
1. When a fraud pattern is detected (e.g., MITM attack), create an embedding
2. Hash the pattern for privacy (no PII shared)
3. "Propagate" to simulated partner institutions
4. Receive patterns from other institutions

**Simulated Partners:**
- BANK_ALPHA
- BANK_BETA
- CREDIT_UNION_1
- FINTECH_A

**Pattern Types:**
- `phantom_trigger` - Shadow transaction interception
- `ring_detected` - Fraud ring identified
- `synthetic_id` - Fake identity flagged
- `velocity_anomaly` - Transaction velocity abuse
- `device_compromise` - Compromised device detected

---

## Data Models & Parameters

### Core Database Tables

| Table | Purpose |
|-------|---------|
| `users` | User accounts (email, phone, hashed password) |
| `wallets` | UPI wallets linked to users |
| `transactions` | All payment transactions |
| `contacts` | User's saved payment contacts |
| `shadow_transactions` | Shadow/decoy transaction logs |
| `time_locks` | Transaction holds |
| `fraud_score_logs` | Scoring history |
| `poisoned_credentials` | Honeypot credentials |
| `phantom_passwords` | Decoy passwords for breach detection |
| `spend_limits` | Per-user spending limits |
| `fraud_patterns` | Federated learning patterns |

### Key Parameters

**Authentication:**
- JWT algorithm: HS256
- Token expiry: 30 minutes
- Password hashing: bcrypt

**Fraud Detection Thresholds:**
```python
TIMELOCK_THRESHOLD = 50  # Score >= 50 triggers time-lock
BLOCK_THRESHOLD = 75     # Score >= 75 blocks transaction
```

---

## API Reference

### Authentication
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/signup` | POST | Create new user |
| `/auth/token` | POST | Login, get JWT token |
| `/auth/verify-pin` | POST | Verify UPI PIN |

### Fraud Scoring
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/scoring/score` | POST | Score a transaction |
| `/scoring/history` | GET | Get scoring history |
| `/scoring/thresholds` | GET | Get current thresholds |

### Shadow Transactions
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/shadow/create` | POST | Create shadow transaction |
| `/shadow/verify` | POST | Verify shadow integrity |
| `/shadow/stats` | GET | Get shadow statistics |

### Credential Poisoning
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/security/poison/generate` | POST | Generate honeypot credentials |
| `/security/phantom/create` | POST | Create phantom password |

### Time-Lock
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/timelock/create` | POST | Create transaction lock |
| `/timelock/verify` | POST | Verify lock with OTP/PIN |
| `/timelock/pending` | GET | Get pending locks |

### Spend Control
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/spend/limit` | GET | Get current limit |
| `/spend/adjust` | POST | Adjust limit by risk |
| `/spend/reset` | POST | Reset to base limit |

### Federated Learning
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/synapse/propagate` | POST | Share fraud pattern |
| `/synapse/sync` | POST | Sync with network |
| `/synapse/stats` | GET | Network statistics |

---

## Frontend Integration

### React Dashboard Component

**Location:** `/payapp/src/components/dashboard/FraudDashboard.jsx`

**Accessing the Dashboard:**
1. Start the frontend: `npm run dev` in `/payapp`
2. Open http://localhost:5173
3. Log in with a user account
4. Navigate to **Manage** tab
5. Click **🛡️ rage Fraud Center**

**Dashboard Features:**
- Real-time risk score monitoring
- Active time-locks display
- Federated network status
- Protection feature toggles
- Risk scoring factor legend

### Current Integration Issues

> ⚠️ **KNOWN ISSUES:**

1. **Dashboard Route:** The FraudDashboard component is created but may not be properly routed in App.jsx
2. **API Calls:** Dashboard makes calls to `/scoring/history`, `/shadow/stats`, `/synapse/stats`, `/spend/limit`
3. **Auth Context:** Dashboard requires valid JWT token in localStorage

---

## Current Status & Limitations

### What's Working ✅

| Feature | Backend | Frontend | Notes |
|---------|---------|----------|-------|
| User Auth | ✅ | ✅ | JWT-based |
| Transactions | ✅ | ✅ | Full P2P transfers |
| Fraud Scoring | ✅ | ⚠️ | API works, needs dashboard integration |
| Shadow Layer | ✅ | ⚠️ | Backend verified, frontend TBD |
| Credential Poisoning | ✅ | ❌ | Backend only |
| Time-Lock | ✅* | ❌ | In-memory only, no DB persistence |
| Spend Control | ✅ | ❌ | Backend only |
| Federated Learning | ✅ | ⚠️ | Simulated network |

### Known Limitations

1. **Database Schema Mismatch:** New columns in `Transaction` model (`fraud_score`, `fraud_category`, `is_shadow`) don't exist in the DB. Commented out to avoid errors.

2. **Foreign Key Constraints:** 
   - `FraudScoreLog.transaction_id` expects a real transaction
   - `TimeLock.transaction_id` expects a real transaction
   - Workaround: Use `NULL` or skip DB insert

3. **No Real ML Models:** Fraud scoring uses weighted heuristics, not trained ML models.

4. **Federated Learning is Simulated:** No actual network communication; patterns stored locally.

5. **Frontend Dashboard:** Component exists but may not be properly accessible via routing.

---

## Files Reference

```
rage/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # JWT authentication
│   ├── database.py          # DB connection
│   ├── ai/
│   │   ├── fraud_scorer.py  # 8-factor scoring
│   │   ├── graph_analyzer.py # Graph-based fraud detection
│   │   └── anomaly_detector.py # Statistical anomaly detection
│   ├── shadow_layer.py      # Shadow transaction manager
│   ├── credential_poisoning.py
│   ├── phantom_passwords.py
│   ├── time_lock.py
│   ├── spend_control.py
│   ├── synapse_sync.py      # Federated learning
│   └── routers/
│       ├── auth_router.py
│       ├── transactions_router.py
│       ├── scoring_router.py
│       ├── shadow_router.py
│       ├── poisoning_router.py
│       ├── timelock_router.py
│       ├── spend_router.py
│       └── synapse_router.py
├── payapp/
│   └── src/
│       ├── App.jsx          # Main app with routing
│       └── components/
│           ├── dashboard/
│           │   └── FraudDashboard.jsx
│           └── pages/
│               └── ManagePage.jsx  # Has dashboard link
├── mitm/
│   └── fraud_intercepter.py # MITM attack simulator
├── docker-compose.yml
├── verify_rage.py         # System verification script
└── rage_SYSTEM.md         # This file
```

---

## Quick Test Commands

```bash
# Health check
curl http://localhost:8000/health

# Login and get token
TOKEN=$(curl -s -X POST http://localhost:8000/auth/token \
  -d "username=verifier@rage.com&password=password123" \
  | jq -r '.access_token')

# Score a transaction
curl -X POST http://localhost:8000/scoring/score \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"transaction": {"amount": 500, "receiver_upi_id": "test@upi"}}'

# Create shadow transaction
curl -X POST http://localhost:8000/shadow/create \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"intended_recipient_upi": "merchant@upi", "intended_amount": 1000}'
```

---

*Last Updated: January 9, 2026*
