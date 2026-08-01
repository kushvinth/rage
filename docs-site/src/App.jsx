import { useState, useEffect } from 'react'
import { Routes, Route, NavLink, useLocation } from 'react-router-dom'

// Pages
import Home from './pages/Home'
import GettingStarted from './pages/GettingStarted'
import Authentication from './pages/Authentication'
import ApiOverview from './pages/ApiOverview'
import Transactions from './pages/api/Transactions'
import Scoring from './pages/api/Scoring'
import Shadow from './pages/api/Shadow'
import Poisoning from './pages/api/Poisoning'
import Synapse from './pages/api/Synapse'
import Graph from './pages/api/Graph'
import SdkOverview from './pages/sdk/SdkOverview'

function App() {
  const [theme, setTheme] = useState('light')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
  }, [theme])

  useEffect(() => {
    setSidebarOpen(false)
  }, [location])

  const toggleTheme = () => {
    setTheme(prev => prev === 'light' ? 'dark' : 'light')
  }

  return (
    <div className="app-layout">
      {/* Sidebar Overlay for Mobile */}
      <div 
        className={`sidebar-overlay ${sidebarOpen ? 'open' : ''}`} 
        onClick={() => setSidebarOpen(false)}
      />

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <span className="sidebar-logo">🛡️ rage</span>
          <span className="sidebar-version">v1.0</span>
        </div>
        
        <nav className="sidebar-nav">
          <div className="nav-section">
            <div className="nav-section-title">Getting Started</div>
            <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              📖 Introduction
            </NavLink>
            <NavLink to="/getting-started" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🚀 Quick Start
            </NavLink>
            <NavLink to="/authentication" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🔐 Authentication
            </NavLink>
          </div>

          <div className="nav-section">
            <div className="nav-section-title">API Reference</div>
            <NavLink to="/api" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              📚 API Overview
            </NavLink>
            <NavLink to="/api/transactions" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              💸 Transactions
            </NavLink>
            <NavLink to="/api/scoring" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🎯 Fraud Scoring
            </NavLink>
            <NavLink to="/api/shadow" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              👻 Shadow Transactions
            </NavLink>
            <NavLink to="/api/poisoning" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🍯 Credential Poisoning
            </NavLink>
            <NavLink to="/api/synapse" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🔗 Synapse Network
            </NavLink>
            <NavLink to="/api/graph" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              🕸️ Graph Analysis
            </NavLink>
          </div>

          <div className="nav-section">
            <div className="nav-section-title">SDK</div>
            <NavLink to="/sdk" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              📦 rageGuard SDK
            </NavLink>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        <header className="content-header">
          <button 
            className="mobile-menu-toggle" 
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label="Toggle menu"
          >
            {sidebarOpen ? '✕' : '☰'}
          </button>
          <div className="search-box">
            <span>🔍</span>
            <input type="text" placeholder="Search documentation..." />
          </div>
          <button className="theme-toggle" onClick={toggleTheme}>
            {theme === 'light' ? '🌙 Dark' : '☀️ Light'}
          </button>
        </header>

        <div className="page-content">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/getting-started" element={<GettingStarted />} />
            <Route path="/authentication" element={<Authentication />} />
            <Route path="/api" element={<ApiOverview />} />
            <Route path="/api/transactions" element={<Transactions />} />
            <Route path="/api/scoring" element={<Scoring />} />
            <Route path="/api/shadow" element={<Shadow />} />
            <Route path="/api/poisoning" element={<Poisoning />} />
            <Route path="/api/synapse" element={<Synapse />} />
            <Route path="/api/graph" element={<Graph />} />
            <Route path="/sdk" element={<SdkOverview />} />
          </Routes>
        </div>
      </main>
    </div>
  )
}

export default App
