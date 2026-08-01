import { Link } from 'react-router-dom'

export default function ApiOverview() {
  const apiCategories = [
    {
      title: 'Transactions',
      icon: '💸',
      path: '/api/transactions',
      description: 'P2P transfers, transaction history, and protected transfers with MITM detection.',
      endpoints: [
        { method: 'POST', path: '/transactions/transfer' },
        { method: 'GET', path: '/transactions/history' },
        { method: 'POST', path: '/transactions/phantom/create' },
        { method: 'POST', path: '/transactions/protected-transfer' }
      ]
    },
    {
      title: 'Fraud Scoring',
      icon: '🎯',
      path: '/api/scoring',
      description: 'Real-time transaction risk scoring with 8-factor analysis.',
      endpoints: [
        { method: 'POST', path: '/scoring/score' },
        { method: 'GET', path: '/scoring/history' },
        { method: 'GET', path: '/scoring/thresholds' },
        { method: 'GET', path: '/scoring/explain/{id}' }
      ]
    },
    {
      title: 'Shadow Transactions',
      icon: '👻',
      path: '/api/shadow',
      description: 'Create and verify shadow transactions for MITM attack detection.',
      endpoints: [
        { method: 'POST', path: '/shadow/create' },
        { method: 'POST', path: '/shadow/verify' },
        { method: 'GET', path: '/shadow/triggered' },
        { method: 'GET', path: '/shadow/stats' }
      ]
    },
    {
      title: 'Credential Poisoning',
      icon: '🍯',
      path: '/api/poisoning',
      description: 'Generate and manage honeypot credentials to trap attackers.',
      endpoints: [
        { method: 'POST', path: '/security/poison/generate' },
        { method: 'POST', path: '/security/phantom/create' },
        { method: 'POST', path: '/security/poison/check' },
        { method: 'GET', path: '/security/poison/stats' }
      ]
    },
    {
      title: 'Synapse Network',
      icon: '🔗',
      path: '/api/synapse',
      description: 'Federated learning network for cross-institution fraud pattern sharing.',
      endpoints: [
        { method: 'POST', path: '/synapse/propagate' },
        { method: 'POST', path: '/synapse/sync' },
        { method: 'GET', path: '/synapse/stats' },
        { method: 'GET', path: '/synapse/patterns' }
      ]
    },
    {
      title: 'Graph Analysis',
      icon: '🕸️',
      path: '/api/graph',
      description: 'Network analysis for fraud ring detection and relationship mapping.',
      endpoints: [
        { method: 'POST', path: '/graph/analyze' },
        { method: 'GET', path: '/graph/rings' },
        { method: 'GET', path: '/graph/connections/{user}' }
      ]
    }
  ]

  return (
    <div>
      <h1>📚 API Reference</h1>
      <p>
        Complete reference for all rage API endpoints. All requests require authentication 
        and should include the <code>Authorization: Bearer YOUR_TOKEN</code> header.
      </p>

      <h2>Base URL</h2>
      <table>
        <thead>
          <tr>
            <th>Environment</th>
            <th>URL</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Production</strong></td>
            <td><code>https://api.rage.dev</code></td>
          </tr>
          <tr>
            <td><strong>Sandbox</strong></td>
            <td><code>https://sandbox.rage.dev</code></td>
          </tr>
        </tbody>
      </table>

      <h2>Response Format</h2>
      <p>All responses are returned in JSON format with consistent structure:</p>
      <pre><code>{`// Success Response
{
  "data": { ... },
  "status": "success"
}

// Error Response
{
  "detail": "Error message",
  "status_code": 400
}`}</code></pre>

      <h2>Rate Limits</h2>
      <table>
        <thead>
          <tr>
            <th>Tier</th>
            <th>Requests/minute</th>
            <th>Requests/day</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Free</td>
            <td>60</td>
            <td>1,000</td>
          </tr>
          <tr>
            <td>Pro</td>
            <td>300</td>
            <td>50,000</td>
          </tr>
          <tr>
            <td>Enterprise</td>
            <td>Unlimited</td>
            <td>Unlimited</td>
          </tr>
        </tbody>
      </table>

      <h2>API Categories</h2>
      <div className="feature-grid">
        {apiCategories.map((cat, idx) => (
          <Link to={cat.path} key={idx} className="feature-card" style={{ textDecoration: 'none' }}>
            <div className="feature-icon">{cat.icon}</div>
            <h3 className="feature-title">{cat.title}</h3>
            <p className="feature-description">{cat.description}</p>
            <div style={{ marginTop: '12px' }}>
              {cat.endpoints.map((ep, i) => (
                <div key={i} style={{ display: 'flex', gap: '8px', marginBottom: '4px', fontSize: '0.75rem' }}>
                  <span className={`method-badge ${ep.method.toLowerCase()}`}>{ep.method}</span>
                  <code style={{ color: 'var(--color-text-secondary)' }}>{ep.path}</code>
                </div>
              ))}
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
