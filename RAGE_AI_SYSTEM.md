# rage AI System Architecture
> **"The Brain Behind the Defense"**

This document details the Artificial Intelligence and Machine Learning components of the rage fraud detection system. It explains the **What, How, and Why** of our fraud prevention layers.

---

## 1. The Core ML Engine (Hybrid Scoring)

### What is it?
A dual-model system combining **Supervised Learning (XGBoost)** and **Unsupervised Learning (Isolation Forest)** to score every transaction in real-time.

### How it works?
1.  **Feature Extraction**: Every transaction is converted into a vector of 15 features.
2.  **Parallel Inference**:
    *   **XGBoost** predicts probability of known fraud patterns (0.0 - 1.0).
    *   **Isolation Forest** calculates an anomaly score based on deviation from "normal" behavior.
3.  **Weighted Ensemble**:
    *   `Final Score = (0.7 * XGBoost_Prob) + (0.3 * Anomaly_Score)`
    *   This balances detecting *known* attacks with catching *novel* zero-day exploits.

### Why this approach?
*   **XGBoost** is the industry standard for tabular fraud data (high accuracy, interpretability).
*   **Isolation Forest** catches what XGBoost misses—new attack vectors that haven't been seen before.
*   **Hybrid approach** reduces false positives while maintaining high detection rates.

### Model Performance
*   **AUC-ROC**: ~0.9229 (Excellent discrimination)
*   **Training Data**: 100,000+ realistic synthetic transactions
*   **Inference Time**: < 50ms

---

## 2. Heuristics (Rule-Based Scoring)

While ML catches the *unknown*, heuristics catch the *obvious*. We evaluate 8 specific risk factors with strict weights.

| Factor | Weight | Logic |
|--------|--------|-------|
| **Amount** | **20%** | Is amount > 2x user's max? Is it a sudden spike? |
| **Velocity** | **15%** | >5 transactions in 1 hour? >20 in a day? |
| **Geographic** | **15%** | **Impossible Travel**: Delhi to London in 30 mins? |
| **Device** | **12%** | Is device Rooted? Emulator? New device? |
| **Behavior** | **12%** | Typing speed < 0.3 chars/sec (Bot)? No swipe patterns? |
| **Recipient** | **10%** | Sending to a flagged mule? First time to new person? |
| **Network** | **8%** | Using TOR? VPN? IP with bad reputation? |
| **Time** | **8%** | Transaction at 3:00 AM? (High risk window) |

### The Hybrid Formula
We don't trust just one system. The final score is a weighted ensemble:

```python
Final_Score = (0.60 * ML_Probability) + (0.40 * Heuristic_Score)
```

*   **Why 60% ML?** The ML model is trained on 100k+ patterns and is generally smarter.
*   **Why 40% Rules?** Rules provide a "safety net" and explainability. If a user is in Nigeria using a rooted device, we want to block them *even if* the ML model is unsure.

---

## 3. The Full Transaction Flow

Here is the life of a transaction in rage:

1.  **Frontend Collection**: `sessionCollector.js` gathers device fingerprint, typing speed, and IP.
2.  **Pre-Checks**: Backend verifies Auth Token and Daily Spend Limit.
3.  **Scoring Engine**:
    *   Calculates **Heuristic Score** (0-100).
    *   Runs **XGBoost + Isolation Forest** (0-100).
    *   Computes **Final Hybrid Score**.
4.  **Decision Gate**:
    *   **Score > 75 (HIGH)**: 🔴 **BLOCK**.
        *   Create `ShadowTransaction` (decoy).
        *   Create `TimeLock` (freeze account).
        *   Return "403 Forbidden".
    *   **Score > 50 (MEDIUM)**: 🟡 **TIME-LOCK**.
        *   Hold transaction for 24 hours.
        *   Require additional verification.
    *   **Score < 50 (LOW)**: 🟢 **APPROVE**.
        *   Execute wallet transfer.
5.  **Post-Processing**:
    *   **Feedback**: Result (Block/Approve) sent to `FeedbackTrainer` to teach the AI.
    *   **Graph Analysis**: Transaction added to graph to check for new Fraud Rings.

---

## 4. Dataset & Features

### What data do we use?
We generated a realistic dataset (`scripts/generate_dataset.py`) mimicking the Indian UPI payments ecosystem.

### Key Features (The "Signals")
| Feature | Description | Why it matters |
|---------|-------------|----------------|
| `amount_ratio_avg` | Ratio of amount to user's average | Sudden spikes indicate account takeover. |
| `typing_speed` | Keystrokes per second (normalized) | Bots type instantly; humans have rhythm. |
| `session_duration` | Time spent on app before tx | Fraudsters rush; real users browse. |
| `device_fingerprint` | Hash of device attributes | Detects same device used by multiple accounts. |
| `is_new_recipient` | First time sending to this UPI? | High risk for social engineering scams. |
| `hour_sin/cos` | Time of day (cyclical) | 3 AM transactions are riskier than 3 PM. |
| `is_vpn/tor` | Network masking detected? | Hiding location is a strong fraud signal. |

### Fraud Scenarios Simulated
1.  **Velocity Attacks**: Many small transactions in minutes.
2.  **Geo-Anomalies**: Login from Russia/Nigeria for an Indian user.
3.  **Device Anomalies**: New, rooted device or emulator.
4.  **Behavioral Anomalies**: inhuman typing speed (bots).
5.  **MITM Attacks**: Recipient address modified in flight.

---

## 3. Graph Fraud Mapper (The "Ring Hunter")

### What is it?
A graph-based analytics engine (`backend/graph_fraud.py`) that detects connections between seemingly unrelated users.

### How it works?
It builds a directed multigraph using **NetworkX**:
*   **Nodes**: Users, Devices, IPs, Recipients.
*   **Edges**: `USED_DEVICE`, `USED_IP`, `SENT_MONEY_TO`.

### Detection Logic
1.  **Fraud Rings**:
    *   *Logic*: If `User A` and `User B` share `Device X`, they are linked.
    *   *Threshold*: >2 users on 1 device = **Fraud Ring**.
    *   *Why*: Fraudsters use device farms to manage hundreds of fake accounts.
2.  **Synthetic Identities**:
    *   *Logic*: User sends money to 50+ unique recipients in 1 hour.
    *   *Why*: Typical of money mules or laundering accounts.

### Advanced Graph Metrics
We calculate centrality metrics to find key players:
*   **PageRank**: Measures node influence. High PageRank = **Money Mule / Hub**.
*   **Betweenness Centrality**: Measures control over flow. High Betweenness = **Bridge / Broker** connecting different fraud rings.
*   **Degree Centrality**: High connections = **Spammer**.

### Why Graph Analysis?
Standard ML looks at *single transactions*. Graph analysis looks at the *network*. It catches organized crime rings that individual models miss.

---

## 4. Frontend Data Collection (The "Eyes")

### What is it?
A lightweight JavaScript collector (`sessionCollector.js`) running in the React app.

### How it works?
*   **Passive Collection**: Runs in background, no user friction.
*   **Device Fingerprinting**: Canvas fingerprinting + User Agent analysis.
*   **Behavioral Biometrics**: Measures inter-keystroke timing to calculate typing speed.
*   **Privacy**: No actual keystrokes recorded, only timing data.

### Why frontend collection?
Backend data (IP, Amount) is not enough. We need to know *who* is behind the screen. Is it a human? A bot? A remote access tool?

---

## 5. Feedback Loop (Continuous Learning)

### What is it?
A self-improving system (`feedback_trainer.py`) that retrains models on new data.

### How it works?
1.  **Capture**:
    *   Blocked Transaction → Labeled **FRAUD (1)**.
    *   Approved Transaction → Labeled **SAFE (0)**.
2.  **Queue**: stored in `feedback_training.csv`.
3.  **Retrain**: When 50+ new samples accumulate, a background thread updates the XGBoost model.

### Why?
Fraud patterns evolve. Static models die. This system adapts to new attack vectors automatically without manual code updates.

---

## Summary of Defense Layers

1.  **Layer 1 (Frontend)**: Biometrics & Device Fingerprinting.
2.  **Layer 2 (Pre-Check)**: Velocity rules & Spend limits.
3.  **Layer 3 (AI Scoring)**: XGBoost + Isolation Forest (The decision maker).
4.  **Layer 4 (Graph)**: Post-transaction analysis for rings.
5.  **Layer 5 (Shadow)**: Decoy transactions to trap attackers.
