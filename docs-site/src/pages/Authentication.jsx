import { Endpoint, Alert } from '../components/Endpoint'
import { SimpleCodeBlock } from '../components/CodeBlock'

export default function Authentication() {
  return (
    <div>
      <h1>🔐 Authentication</h1>
      <p>
        rage uses JWT (JSON Web Tokens) for authentication. All API requests must include 
        a valid token in the Authorization header.
      </p>

      <h2>Authentication Flow</h2>
      <ol>
        <li>Obtain an access token using your credentials or API key</li>
        <li>Include the token in the <code>Authorization</code> header of all requests</li>
        <li>Refresh the token before it expires</li>
      </ol>

      <h2>API Keys vs JWT Tokens</h2>
      <table>
        <thead>
          <tr>
            <th>Method</th>
            <th>Use Case</th>
            <th>Expiry</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>API Key</strong></td>
            <td>Server-to-server communication</td>
            <td>Never (until revoked)</td>
          </tr>
          <tr>
            <td><strong>JWT Token</strong></td>
            <td>User authentication</td>
            <td>30 minutes</td>
          </tr>
        </tbody>
      </table>

      <h2>Using API Keys</h2>
      <p>For server-side integrations, use your API key directly:</p>
      
      <SimpleCodeBlock 
        language="bash"
        code={`curl -X GET "https://api.rage.dev/transactions/history" \\
  -H "Authorization: Bearer sk_live_your_api_key_here" \\
  -H "Content-Type: application/json"`}
      />

      <Alert type="warning" title="Security Warning">
        Never expose API keys in client-side code. Use environment variables and 
        server-side proxies for frontend applications.
      </Alert>

      <h2>Obtaining JWT Tokens</h2>
      <p>For user-facing applications, obtain a JWT token via login:</p>

      <Endpoint
        method="POST"
        path="/auth/token"
        description="Exchange credentials for a JWT access token. The token is valid for 30 minutes."
        requestBody={{
          fields: [
            { name: 'username', type: 'string', required: true, description: 'User email address' },
            { name: 'password', type: 'string', required: true, description: 'User password' }
          ]
        }}
        example={{
          body: {
            username: 'user@example.com',
            password: 'your_password'
          }
        }}
        responses={[
          {
            status: 200,
            description: 'Authentication successful',
            example: {
              access_token: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
              token_type: 'bearer'
            }
          },
          {
            status: 401,
            description: 'Invalid credentials',
            example: {
              detail: 'Incorrect username or password'
            }
          }
        ]}
      />

      <h2>Token Expiration</h2>
      <p>
        JWT tokens expire after 30 minutes. Monitor the <code>exp</code> claim in your token 
        and refresh before expiry to maintain uninterrupted access.
      </p>

      <SimpleCodeBlock 
        language="javascript"
        code={`// Decode token to check expiry
const payload = JSON.parse(atob(token.split('.')[1]));
const expiresAt = new Date(payload.exp * 1000);

// Refresh 5 minutes before expiry
if (Date.now() > expiresAt - (5 * 60 * 1000)) {
  const newToken = await refreshToken();
  setAuthToken(newToken);
}`}
      />

      <h2>UPI PIN Verification</h2>
      <p>High-risk transactions require PIN verification:</p>

      <Endpoint
        method="POST"
        path="/auth/verify-pin"
        description="Verify the user's UPI PIN for transaction authorization."
        requestBody={{
          fields: [
            { name: 'pin', type: 'string', required: true, description: 'UPI PIN (4-6 digits)' }
          ]
        }}
        example={{
          body: { pin: '1234' }
        }}
        responses={[
          {
            status: 200,
            description: 'PIN verified',
            example: {
              valid: true,
              message: 'PIN verified successfully'
            }
          },
          {
            status: 401,
            description: 'Invalid PIN',
            example: {
              valid: false,
              message: 'Invalid PIN. 2 attempts remaining.'
            }
          }
        ]}
      />

      <h2>Error Handling</h2>
      <p>Authentication errors return standard HTTP status codes:</p>

      <table>
        <thead>
          <tr>
            <th>Status</th>
            <th>Meaning</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>401</code></td>
            <td>Unauthorized</td>
            <td>Invalid or expired token. Re-authenticate.</td>
          </tr>
          <tr>
            <td><code>403</code></td>
            <td>Forbidden</td>
            <td>Valid token but insufficient permissions.</td>
          </tr>
          <tr>
            <td><code>429</code></td>
            <td>Rate Limited</td>
            <td>Too many requests. Wait before retrying.</td>
          </tr>
        </tbody>
      </table>
    </div>
  )
}
