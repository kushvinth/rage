import { useState } from 'react'
import Prism from 'prismjs'
import 'prismjs/components/prism-bash'
import 'prismjs/components/prism-python'
import 'prismjs/components/prism-javascript'
import 'prismjs/components/prism-json'

const codeExamples = {
  curl: (endpoint, method, body) => `curl -X ${method} \\
  "https://api.rage.dev${endpoint}" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json"${body ? ` \\
  -d '${JSON.stringify(body, null, 2)}'` : ''}`,
  
  python: (endpoint, method, body) => `import requests

url = "https://api.rage.dev${endpoint}"
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}
${body ? `
payload = ${JSON.stringify(body, null, 4)}

response = requests.${method.toLowerCase()}(url, json=payload, headers=headers)` : `
response = requests.${method.toLowerCase()}(url, headers=headers)`}
print(response.json())`,

  javascript: (endpoint, method, body) => `const response = await fetch("https://api.rage.dev${endpoint}", {
  method: "${method}",
  headers: {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
  }${body ? `,
  body: JSON.stringify(${JSON.stringify(body, null, 4)})` : ''}
});

const data = await response.json();
console.log(data);`,

  nodejs: (endpoint, method, body) => `const axios = require('axios');

const config = {
  method: '${method.toLowerCase()}',
  url: 'https://api.rage.dev${endpoint}',
  headers: {
    'Authorization': 'Bearer YOUR_API_KEY',
    'Content-Type': 'application/json'
  }${body ? `,
  data: ${JSON.stringify(body, null, 4)}` : ''}
};

axios(config)
  .then(response => console.log(response.data))
  .catch(error => console.error(error));`,

  go: (endpoint, method, body) => `package main

import (
    "fmt"
    "net/http"
    "io/ioutil"
    ${body ? '"bytes"\n    "encoding/json"' : ''}
)

func main() {
    ${body ? `payload, _ := json.Marshal(map[string]interface{}{
        // Add your payload here
    })
    req, _ := http.NewRequest("${method}", "https://api.rage.dev${endpoint}", bytes.NewBuffer(payload))` : `req, _ := http.NewRequest("${method}", "https://api.rage.dev${endpoint}", nil)`}
    
    req.Header.Set("Authorization", "Bearer YOUR_API_KEY")
    req.Header.Set("Content-Type", "application/json")
    
    client := &http.Client{}
    resp, _ := client.Do(req)
    defer resp.Body.Close()
    
    body, _ := ioutil.ReadAll(resp.Body)
    fmt.Println(string(body))
}`
}

export function CodeBlock({ endpoint, method = 'GET', body = null, code = null }) {
  const [activeTab, setActiveTab] = useState('curl')
  const [copied, setCopied] = useState(false)
  
  const languages = ['curl', 'python', 'javascript', 'nodejs', 'go']
  
  const getCode = () => {
    if (code) return code
    return codeExamples[activeTab](endpoint, method, body)
  }
  
  const copyToClipboard = () => {
    navigator.clipboard.writeText(getCode())
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }
  
  return (
    <div className="code-block">
      <div className="code-block-header">
        <div className="code-tabs">
          {languages.map(lang => (
            <button
              key={lang}
              className={`code-tab ${activeTab === lang ? 'active' : ''}`}
              onClick={() => setActiveTab(lang)}
            >
              {lang === 'nodejs' ? 'Node.js' : lang.charAt(0).toUpperCase() + lang.slice(1)}
            </button>
          ))}
        </div>
        <button className={`copy-btn ${copied ? 'copied' : ''}`} onClick={copyToClipboard}>
          {copied ? '✓ Copied!' : '📋 Copy'}
        </button>
      </div>
      <div className="code-content">
        <pre><code>{getCode()}</code></pre>
      </div>
    </div>
  )
}

export function SimpleCodeBlock({ code, language = 'json' }) {
  const [copied, setCopied] = useState(false)
  
  const copyToClipboard = () => {
    navigator.clipboard.writeText(code)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }
  
  return (
    <div className="code-block">
      <div className="code-block-header">
        <span style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>{language.toUpperCase()}</span>
        <button className={`copy-btn ${copied ? 'copied' : ''}`} onClick={copyToClipboard}>
          {copied ? '✓ Copied!' : '📋 Copy'}
        </button>
      </div>
      <div className="code-content">
        <pre><code>{code}</code></pre>
      </div>
    </div>
  )
}
