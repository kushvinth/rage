import { CodeBlock, SimpleCodeBlock } from './CodeBlock'

export function Endpoint({ 
  method, 
  path, 
  description, 
  parameters = [], 
  requestBody = null,
  responses = [],
  example = null
}) {
  return (
    <div className="endpoint-card">
      <div className="endpoint-header">
        <span className={`method-badge ${method.toLowerCase()}`}>{method}</span>
        <span className="endpoint-url">{path}</span>
      </div>
      
      <div className="endpoint-body">
        <p className="endpoint-description">{description}</p>
        
        {parameters.length > 0 && (
          <>
            <h4>Parameters</h4>
            <table className="params-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Type</th>
                  <th>Required</th>
                  <th>Description</th>
                </tr>
              </thead>
              <tbody>
                {parameters.map((param, idx) => (
                  <tr key={idx}>
                    <td><span className="param-name">{param.name}</span></td>
                    <td><span className="param-type">{param.type}</span></td>
                    <td>{param.required && <span className="param-required">Required</span>}</td>
                    <td>{param.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
        
        {requestBody && (
          <>
            <h4>Request Body</h4>
            <table className="params-table">
              <thead>
                <tr>
                  <th>Field</th>
                  <th>Type</th>
                  <th>Required</th>
                  <th>Description</th>
                </tr>
              </thead>
              <tbody>
                {requestBody.fields.map((field, idx) => (
                  <tr key={idx}>
                    <td><span className="param-name">{field.name}</span></td>
                    <td><span className="param-type">{field.type}</span></td>
                    <td>{field.required && <span className="param-required">Required</span>}</td>
                    <td>{field.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
        
        {example && (
          <>
            <h4>Example Request</h4>
            <CodeBlock 
              endpoint={path} 
              method={method} 
              body={example.body}
            />
          </>
        )}
        
        {responses.length > 0 && (
          <>
            <h4>Responses</h4>
            {responses.map((resp, idx) => (
              <div key={idx} className="response-panel">
                <div className="response-header">
                  <span className={`status-code ${resp.status < 400 ? 'success' : 'error'}`}>
                    {resp.status}
                  </span>
                  <span>{resp.description}</span>
                </div>
                <div className="code-content">
                  <pre><code>{JSON.stringify(resp.example, null, 2)}</code></pre>
                </div>
              </div>
            ))}
          </>
        )}
      </div>
    </div>
  )
}

export function Alert({ type = 'info', title, children }) {
  const icons = {
    info: 'ℹ️',
    warning: '⚠️',
    danger: '🚫',
    success: '✅'
  }
  
  return (
    <div className={`alert alert-${type}`}>
      <div className="alert-title">{icons[type]} {title}</div>
      <div className="alert-text">{children}</div>
    </div>
  )
}
