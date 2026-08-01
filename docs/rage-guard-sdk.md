# rageGuard SDK Documentation

**Package:** `@rage/guard-sdk`  
**Version:** 1.0.0  
**Description:** Defense-grade security layer for UPI applications against advanced fraud, social engineering, and MITM attacks.

---

## 1. Overview
rageGuard is a client-side security SDK designed to be integrated into UPI and banking applications. It acts as a shield between the user's device and your backend, actively detecting fraud patterns, validating device integrity, and preventing Man-in-the-Middle (MITM) attacks using the proprietary **Phantom Transaction Protocol**.

### Key Features
*   **🛡️ Phantom Protection:** Creates invisible "shadow" transactions alongside real ones to detect payment interceptors.
*   **📱 Device Fingerprinting:** Generates deep hardware-bound identifiers (Device ID, SIM ID, OS Signature) to validate device integrity.
*   **🧠 Behavioral Biometrics:** Tracks session telemetry (keystroke dynamics, mouse patterns) to detect automation and coerced behavior.
*   **🔌 Auto-Failover API:** Built-in resilience that attempts to use the secure tunnel (MITM proxy) first and seamlessly falls back to direct connection if blocked.
*   **⚡ Zero-Config Integration:** Designed to be dropped into existing React/React Native apps with minimal code changes.

---

## 2. Installation

```bash
npm install @rage/guard-sdk
# or
yarn add @rage/guard-sdk
```

---

## 3. Quick Start

### Initialization
Initialize the SDK at the root of your application (e.g., in `App.jsx` or a global service).

```javascript
import { rageGuard } from '@rage/guard-sdk';

// Initialize the Guard
const guard = new rageGuard({
    baseUrl: 'https://api.yourbank.com',  // Your backend API
    mitmUrl: 'https://secure.rage-net.com', // rage secure tunnel layer
    enablePhantom: true, // Enable shadow transaction protection
    debug: false        // Enable verbose logging
});

// Start background protection
await guard.init();
```

### Secure Transfer (The "Magic" Function)
Replace your standard API call for money transfer with `guard.secureTransfer()`. This single method handles:
1.  Generating device signatures.
2.  Collecting session stats.
3.  Creating a "Phantom" transaction for verification.
4.  Executing the real transfer securely.

```javascript
try {
    const result = await guard.secureTransfer({
        amount: 500,
        receiverUpi: 'merchant@upi',
        senderUpi: 'user@upi',
        note: 'Grocery Payment'
    });

    if (result.success) {
        console.log('Transfer successful!', result.transaction);
    }
} catch (error) {
    if (error.mitm_detected) {
        alert('SECURITY ALERT: Transaction blocked due to detected tampering!');
    }
    console.error('Transfer failed:', error);
}
```

---

## 4. Core Concepts & Modules

The SDK is composed of four modular components. You can use the main `rageGuard` class (recommended) or import individual modules for advanced custom integration.

### 4.1. Device Fingerprint (`DeviceFingerprint`)
Generates a persistent, hardware-bound identity for the device.

**Fields Collected:**
*   `device_id`: Persistent unique ID (canvas fingerprint + hardware entropy).
*   `sim_id`: Simulated ICCID extraction (for UPI realism).
*   `geo_location`: GPS coordinates (if permission granted) or intelligent fallback.
*   `os_version`: Detailed OS signature.
*   `is_emulator`: Heuristic detection of emulated environments.

**Usage:**
```javascript
import { DeviceFingerprint } from '@rage/guard-sdk';
const device = new DeviceFingerprint();
await device.init();
const info = device.getInfo();
// { device_id: "MG-...", sim_id: "8991...", ... }
```

### 4.2. Session Monitor (`SessionMonitor`)
Silently runs in the background to capture behavioral data for ML scoring.

**Metrics:**
*   `typing_speed`: Average keystrokes per second.
*   `mouse_entropy`: Randomness of cursor movement (low entropy = bot).
*   `touch_count`: Screen interactions.
*   `focus_changes`: Tab switching frequency.

**Usage:**
```javascript
import { SessionMonitor } from '@rage/guard-sdk';
const monitor = new SessionMonitor();
monitor.start();
// ... later ...
const data = monitor.getData();
```

### 4.3. Phantom Protection (`PhantomProtection`)
The crown jewel of rageGuard. Before a real transaction is sent, the SDK creates a "Ghost" transaction with the **intended** recipient.
*   If a malware/screen-overlay swaps the UPI ID in the app, it cannot easily swap the ID in the invisible shadow request.
*   The Backend compares the "Ghost" recipient with the "Real" recipient.
*   **Mismatch = MITM Attack Blocked.**

This happens automatically inside `guard.secureTransfer()`.

### 4.4. API Client (`APIClient`)
A resilient HTTP client wrapper.
*   **Primary Path:** Attempts to route requests through the rage Interception Layer (`mitmUrl`) to analyze traffic.
*   **Failover Path:** If the interception layer is down or blocked, it silently falls back to the direct backend (`baseUrl`).

---

## 5. API Reference

### `class rageGuard`

#### `constructor(config)`
*   `config.baseUrl` (required): URL of your primary backend.
*   `config.mitmUrl` (optional): URL of the rage analysis proxy.
*   `config.enablePhantom` (default: `true`): Toggle shadow protection.

#### `init()` -> `Promise<this>`
Initializes device fingerprinting and starts session monitoring. Should be called once on app startup.

#### `setAuthToken(token)`
Sets the JWT/Auth token for authenticated requests.
*   `token`: Bearer token string.

#### `secureTransfer(transferData)` -> `Promise<Object>`
Executes a protected transaction.
*   `transferData`:
    *   `amount`: Number.
    *   `receiverUpi`: String (Target UPI ID).
    *   `note`: String (optional).
*   **Returns:** Transaction result object. Throws error if MITM is detected.

#### `loadUserSettings()` -> `Promise<Object>`
Fetches security settings (e.g., is shadow protection enabled?) from the backend.

#### `setShadowProtection(enabled)` -> `Promise<Object>`
Toggles the Phantom Protection feature for the user.
*   `enabled`: Boolean.

---

## 6. Integration Guide (React Example)

### Step 1: Setup SDK
Create a `services/security.js` file:
```javascript
import { rageGuard } from '@rage/guard-sdk';

export const guard = new rageGuard({
    baseUrl: process.env.REACT_APP_API_URL,
    mitmUrl: process.env.REACT_APP_MITM_URL
});

guard.init(); // Fire & Forget initialization
```

### Step 2: Use in Login
Update your auth logic to set the token:
```javascript
// Login.jsx
import { guard } from './services/security';

const handleLogin = async () => {
    const token = await api.login(credentials);
    guard.setAuthToken(token); // <--- Important!
}
```

### Step 3: Protect Payments
Update your payment component:
```javascript
// Payment.jsx
import { guard } from './services/security';

const onPay = async () => {
    try {
        await guard.secureTransfer({
            amount: 1000,
            receiverUpi: 'merchant@okicici'
        });
        showSuccess("Payment Secure & Complete");
    } catch (err) {
        showError("Payment Failed: " + err.message);
    }
}
```

---

## 7. Security Best Practices
1.  **Always `init()` early**: Call `init()` in your root component to ensure device fingerprint is ready when the user reaches the payment screen.
2.  **Handle Rejections Gracefully**: If `mitm_detected` is true, do NOT retry the transaction immediately. Alert the user to check for screen sharing apps or malware.
3.  **Token Management**: Ensure `setAuthToken` is called immediately after login and cleared on logout.
