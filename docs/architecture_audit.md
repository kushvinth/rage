# rage 2.0 Codebase Architecture Audit

**Generated:** 2026-01-31  
**Status:** ✅ Verified & Refactored  

This document provides a comprehensive explanation of the current codebase state, confirming the clean separation of concerns between the Client (White-Label App), the Security Layer (SDK), and the Intelligence Layer (Backend).

---

## 1. High-Level Architecture

The system is composed of four distinct components:

1.  **PayApp (`/payapp`)**: A "dumb" white-label banking frontend. It has **NO** custom security logic. It relies 100% on the SDK.
2.  **rageGuard SDK (`/packages/rage-sdk`)**: The commercial product. It encapsulates all client-side security (Fingerprinting, Phantoms, Telemetry).
3.  **rage Core (`/backend`)**: The "brain". Handles Graph Analysis, Synapse Federation, and validates the security proofs sent by the SDK.
4.  **MITM Simulator (`/mitm`)**: A separate service acting as an attacker to test the system.

---

## 2. Component Analysis

### A. The White-Label App (`/payapp`)
*   **Role**: Demonstrates how a bank would integrate rage.
*   **Key Files**:
    *   `src/utils/api.js`: **The Bridge**. It initializes `rageGuard` and wraps `sendPayment` to use `guard.secureTransfer()`. It does *not* know how fingerprints are made.
    *   `src/utils/authService.js`: Refactored to delegate all sensitive transfers to `api.js` (and thus the SDK). Redundant logic was **deleted**.
    *   `src/components/security/SecuritySettings.jsx`: A UI settings page that simply toggles flags via the SDK.
*   **Verification**:
    *   Deleted `deviceFingerprint.js` (Logic moved to SDK).
    *   Deleted `sessionCollector.js` (Logic moved to SDK).
    *   Deleted `environment.js` (Configuration handled by SDK).

### B. The rageGuard SDK (`/packages/rage-sdk`)
*   **Role**: The "Secret Sauce" that runs on the client device.
*   **Modules**:
    *   `index.js`: The Conductor. Orchestrates the subsystems.
    *   `deviceFingerprint.js`: Generates hardware-bound IDs (Device, SIM, Geo).
    *   `phantomProtection.js`: Creates invisible "Ghost" transactions.
    *   `sessionMonitor.js`: Collects keystroke dynamics and mouse entropy.
    *   `apiClient.js`: Intelligent networking with auto-failover (MITM Proxy -> Direct Backend).

### C. The Backend ("The Brain") (`/backend`)
*   **Role**: Server-side validation and advanced intelligence.
*   **Key Routers**:
    *   `transactions_router.py`: Verifies that the "Real" transaction matches the "Phantom" transaction created by the SDK.
    *   `graph_router.py`: Performs Graph Analysis on the transaction web to find circular fraud rings.
    *   `synapse_router.py`: Handles federated learning updates (SynapseSync).
    *   `poisoning_router.py`: Manages Honeytokens and IP lists. (Phase 5).

---

## 3. The Security Flow (verified)

When a user clicks "Send Money" in PayApp:

1.  **PayApp** calls `api.sendPayment()`.
2.  **api.js** calls `guard.secureTransfer()`.
3.  **SDK** (`PhantomProtection.js`) generates a specific "Phantom ID" and sends it to `backend/transactions/phantom/create`.
4.  **SDK** (`DeviceFingerprint.js`) gathers device stats.
5.  **SDK** (`SessionMonitor.js`) snapshots the user's interaction metrics.
6.  **SDK** constructs the payload and sends it via `APIClient`.
7.  **APIClient** tries to send through the MITM tunnel (simulated network).
8.  **Backend** (`transactions_router.py`) receives the request.
    *   It looks up the Phantom ID.
    *   It checks if `receiver_upi` matches the phantom's `intended_recipient`.
    *   **Mismatch?** -> MITM Blocked 🚨.
    *   **Match?** -> Feeds data to `Scoring Engine` and `Graph`.
    *   **Success** -> Transaction processed.

---

## 4. Conclusion
The codebase is now architecturally pure. The `payapp` is strictly a consumer of the `rageGuard SDK`. All advanced logic ("Graph etc etc") resides in the Backend or SDK, ensuring the provided demo app is lightweight and representative of a real customer integration.
