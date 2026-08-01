import { SimpleCodeBlock } from '../../components/CodeBlock'
import { Alert } from '../../components/Endpoint'

export default function SdkOverview() {
  return (
    <div>
      <h1>📦 rageGuard SDK</h1>
      <p>
        rageGuard is a client-side security SDK designed for UPI and banking applications. 
        It provides defense-grade protection against fraud, social engineering, and MITM attacks.
      </p>

      <h2>Key Features</h2>
      <div className="feature-grid">
        <div className="feature-card">
          <div className="feature-icon">🛡️</div>
          <h3 className="feature-title">Phantom Protection</h3>
          <p className="feature-description">
            Creates invisible shadow transactions to detect payment interceptors.
          </p>
        </div>
        <div className="feature-card">
          <div className="feature-icon">📱</div>
          <h3 className="feature-title">Device Fingerprinting</h3>
          <p className="feature-description">
            Hardware-bound identifiers to validate device integrity.
          </p>
        </div>
        <div className="feature-card">
          <div className="feature-icon">🧠</div>
          <h3 className="feature-title">Behavioral Biometrics</h3>
          <p className="feature-description">
            Tracks session telemetry to detect automation and coerced behavior.
          </p>
        </div>
        <div className="feature-card">
          <div className="feature-icon">⚡</div>
          <h3 className="feature-title">Zero-Config Integration</h3>
          <p className="feature-description">
            Drop into existing React/React Native apps with minimal code changes.
          </p>
        </div>
      </div>

      <h2>Installation</h2>
      <h4>npm</h4>
      <SimpleCodeBlock code="npm install @rage/guard-sdk" language="bash" />
      
      <h4>yarn</h4>
      <SimpleCodeBlock code="yarn add @rage/guard-sdk" language="bash" />

      <h2>Quick Start</h2>
      <h4>1. Initialize the SDK</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`import { rageGuard } from '@rage/guard-sdk';

// Initialize at app startup
const guard = new rageGuard({
  baseUrl: 'https://api.rage.dev',      // Your backend API
  mitmUrl: 'https://secure.rage-net.com', // rage secure tunnel
  enablePhantom: true,  // Enable shadow transaction protection
  debug: false          // Enable verbose logging
});

// Start background protection
await guard.init();`}
      />

      <h4>2. Set Auth Token After Login</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`// After successful login
const token = await api.login(credentials);
guard.setAuthToken(token);`}
      />

      <h4>3. Use Secure Transfer</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`try {
  const result = await guard.secureTransfer({
    amount: 500,
    receiverUpi: 'merchant@upi',
    note: 'Grocery Payment'
  });

  if (result.success) {
    console.log('Transfer successful!', result.transaction);
  }
} catch (error) {
  if (error.mitm_detected) {
    alert('SECURITY ALERT: Transaction blocked due to tampering!');
  }
  console.error('Transfer failed:', error);
}`}
      />

      <h2>API Reference</h2>

      <h3>Constructor</h3>
      <SimpleCodeBlock 
        language="typescript"
        code={`new rageGuard(config: {
  baseUrl: string;       // Required: Your primary backend URL
  mitmUrl?: string;      // Optional: rage analysis proxy URL
  enablePhantom?: boolean; // Default: true - Enable shadow protection
  debug?: boolean;       // Default: false - Enable verbose logging
})`}
      />

      <h3>Methods</h3>
      <table>
        <thead>
          <tr>
            <th>Method</th>
            <th>Returns</th>
            <th>Description</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>init()</code></td>
            <td><code>Promise&lt;this&gt;</code></td>
            <td>Initialize device fingerprinting and session monitoring</td>
          </tr>
          <tr>
            <td><code>setAuthToken(token)</code></td>
            <td><code>void</code></td>
            <td>Set the JWT/Auth token for authenticated requests</td>
          </tr>
          <tr>
            <td><code>secureTransfer(data)</code></td>
            <td><code>Promise&lt;Object&gt;</code></td>
            <td>Execute a protected transaction with MITM detection</td>
          </tr>
          <tr>
            <td><code>loadUserSettings()</code></td>
            <td><code>Promise&lt;Object&gt;</code></td>
            <td>Fetch security settings from backend</td>
          </tr>
          <tr>
            <td><code>setShadowProtection(enabled)</code></td>
            <td><code>Promise&lt;Object&gt;</code></td>
            <td>Toggle the Phantom Protection feature</td>
          </tr>
        </tbody>
      </table>

      <h2>Modules</h2>

      <h3>DeviceFingerprint</h3>
      <p>Generates a persistent, hardware-bound identity for the device.</p>
      <SimpleCodeBlock 
        language="javascript"
        code={`import { DeviceFingerprint } from '@rage/guard-sdk';

const device = new DeviceFingerprint();
await device.init();

const info = device.getInfo();
// {
//   device_id: "MG-abc123...",
//   sim_id: "8991...",
//   geo_location: { lat: 12.97, lng: 77.59 },
//   os_version: "Android 14",
//   is_emulator: false
// }`}
      />

      <h3>SessionMonitor</h3>
      <p>Silently captures behavioral data for ML scoring.</p>
      <SimpleCodeBlock 
        language="javascript"
        code={`import { SessionMonitor } from '@rage/guard-sdk';

const monitor = new SessionMonitor();
monitor.start();

// Later, get session metrics
const data = monitor.getData();
// {
//   typing_speed: 5.2,        // Keystrokes per second
//   mouse_entropy: 0.78,      // Randomness of cursor movement
//   touch_count: 45,          // Screen interactions
//   focus_changes: 3          // Tab switching frequency
// }`}
      />

      <h3>PhantomProtection</h3>
      <p>The core MITM detection system - handled automatically by <code>secureTransfer()</code>.</p>
      <Alert type="info" title="Automatic Protection">
        PhantomProtection is automatically used inside <code>guard.secureTransfer()</code>. 
        You don't need to call it directly unless building custom flows.
      </Alert>

      <h2>React Integration Example</h2>
      <h4>Step 1: Create Security Service</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`// services/security.js
import { rageGuard } from '@rage/guard-sdk';

export const guard = new rageGuard({
  baseUrl: process.env.REACT_APP_API_URL,
  mitmUrl: process.env.REACT_APP_MITM_URL
});

guard.init(); // Fire & Forget initialization`}
      />

      <h4>Step 2: Update Login Component</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Login.jsx
import { guard } from './services/security';

const handleLogin = async (credentials) => {
  const response = await api.login(credentials);
  const token = response.access_token;
  
  // Set token in SDK
  guard.setAuthToken(token);
  
  // Store for other API calls
  localStorage.setItem('token', token);
  
  navigate('/dashboard');
};`}
      />

      <h4>Step 3: Secure Payment Component</h4>
      <SimpleCodeBlock 
        language="javascript"
        code={`// Payment.jsx
import { guard } from './services/security';
import { useState } from 'react';

export function Payment({ recipient, amount }) {
  const [status, setStatus] = useState('idle');
  const [error, setError] = useState(null);
  
  const handlePay = async () => {
    setStatus('processing');
    
    try {
      const result = await guard.secureTransfer({
        amount: amount,
        receiverUpi: recipient,
        note: 'Payment'
      });
      
      if (result.success) {
        setStatus('success');
      }
    } catch (err) {
      if (err.mitm_detected) {
        setStatus('attack');
        setError('Security threat detected. Transaction blocked.');
        // Log security incident
        logSecurityEvent(err);
      } else {
        setStatus('error');
        setError(err.message);
      }
    }
  };
  
  return (
    <div>
      <button onClick={handlePay} disabled={status === 'processing'}>
        {status === 'processing' ? 'Processing...' : 'Pay Securely'}
      </button>
      {error && <div className="error">{error}</div>}
    </div>
  );
}`}
      />

      <h2>Best Practices</h2>
      <ol>
        <li>
          <strong>Initialize Early</strong>: Call <code>guard.init()</code> in your root component 
          to ensure device fingerprint is ready when users reach the payment screen.
        </li>
        <li>
          <strong>Handle Rejections Gracefully</strong>: If <code>mitm_detected</code> is true, 
          do NOT retry the transaction. Alert the user to check for screen sharing apps or malware.
        </li>
        <li>
          <strong>Token Management</strong>: Call <code>setAuthToken</code> immediately after login 
          and clear it on logout.
        </li>
        <li>
          <strong>Error Logging</strong>: Log all security events to your backend for forensic analysis.
        </li>
      </ol>

      <Alert type="warning" title="Security Notice">
        Never disable Phantom Protection in production. It's your primary defense against 
        sophisticated MITM attacks that can intercept and modify payment data in transit.
      </Alert>
    </div>
  )
}
