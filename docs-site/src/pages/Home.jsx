import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div>
      <div className="hero">
        <h1>🛡️ rage Developer Documentation</h1>
        <p className="hero-subtitle">
          Build secure payment applications with advanced fraud detection, 
          real-time MITM protection, and federated learning capabilities.
        </p>
        <div className="hero-cta">
          <Link to="/getting-started" className="btn btn-primary">
            🚀 Get Started
          </Link>
          <Link to="/api" className="btn btn-secondary">
            📚 API Reference
          </Link>
        </div>
      </div>

      <div className="feature-grid">
        <div className="feature-card">
          <div className="feature-icon">🎯</div>
          <h3 className="feature-title">AI Fraud Scoring</h3>
          <p className="feature-description">
            Real-time transaction scoring with 8 weighted risk factors. 
            Get instant fraud assessment from 0-100 with detailed breakdowns.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-icon">👻</div>
          <h3 className="feature-title">Shadow Transactions</h3>
          <p className="feature-description">
            Invisible decoy transactions to detect Man-in-the-Middle attacks. 
            Automatically block compromised transfers.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-icon">🍯</div>
          <h3 className="feature-title">Honeypot Credentials</h3>
          <p className="feature-description">
            Generate trackable fake credentials to catch attackers. 
            Detect credential theft and phishing attempts instantly.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-icon">🔗</div>
          <h3 className="feature-title">Federated Learning</h3>
          <p className="feature-description">
            Share fraud patterns across institutions anonymously. 
            Collective defense without exposing sensitive data.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-icon">🕸️</div>
          <h3 className="feature-title">Graph Analysis</h3>
          <p className="feature-description">
            Detect fraud rings and suspicious networks through 
            relationship graphs and transaction patterns.
          </p>
        </div>

        <div className="feature-card">
          <div className="feature-icon">⏱️</div>
          <h3 className="feature-title">Time-Lock Protection</h3>
          <p className="feature-description">
            Hold high-risk transactions for additional verification. 
            OTP, PIN, or cooling periods based on risk level.
          </p>
        </div>
      </div>

      <h2>Quick Start</h2>
      
      <div className="steps">
        <div className="step">
          <div className="step-number">1</div>
          <div className="step-content">
            <h4 className="step-title">Get your API Key</h4>
            <p>Sign up for a rage account and get your API credentials from the dashboard.</p>
          </div>
        </div>

        <div className="step">
          <div className="step-number">2</div>
          <div className="step-content">
            <h4 className="step-title">Install the SDK</h4>
            <p>Install the rageGuard SDK in your application:</p>
            <pre><code>npm install @rage/guard-sdk</code></pre>
          </div>
        </div>

        <div className="step">
          <div className="step-number">3</div>
          <div className="step-content">
            <h4 className="step-title">Make your first API call</h4>
            <p>Score a transaction for fraud risk:</p>
            <pre><code>{`const response = await fetch("https://api.rage.dev/scoring/score", {
  method: "POST",
  headers: {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    amount: 5000,
    receiver_upi_id: "merchant@upi"
  })
});`}</code></pre>
          </div>
        </div>
      </div>

      <h2>Base URL</h2>
      <p>All API requests should be made to:</p>
      <pre><code>https://api.rage.dev</code></pre>
      
      <div className="alert alert-info">
        <div className="alert-title">ℹ️ Test Mode</div>
        <div className="alert-text">
          Use the test environment at <code>https://sandbox.rage.dev</code> for development. 
          Test API keys start with <code>sk_test_</code>.
        </div>
      </div>
    </div>
  )
}
