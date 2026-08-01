import { useState, useEffect } from 'react'
import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Transactions from './pages/Transactions'
import Users from './pages/Users'
import FraudRings from './pages/FraudRings'
import Sandbox from './pages/Sandbox'
import Patterns from './pages/Patterns'

// Sidebar Navigation
function Sidebar() {
  const location = useLocation()

  const navItems = [
    { path: '/', label: 'Dashboard' },
    { path: '/transactions', label: 'Transactions' },
    { path: '/users', label: 'Users' },
    { path: '/fraud-rings', label: 'Fraud Rings' },
    { path: '/sandbox', label: 'Sandbox' },
    { path: '/patterns', label: 'Patterns' },
  ]

  return (
    <aside className="sidebar w-64 min-h-screen p-4 fixed left-0 top-0">
      <div className="flex items-center gap-3 mb-8 px-2">
        <div className="w-10 h-10 bg-orange-500 rounded-lg flex items-center justify-center">
          <span className="text-black font-bold text-xl">M</span>
        </div>
        <div>
          <h1 className="text-lg font-bold text-white">rage</h1>
          <p className="text-xs text-neutral-500">Admin Dashboard</p>
        </div>
      </div>

      <nav className="space-y-1">
        {navItems.map(item => (
          <Link
            key={item.path}
            to={item.path}
            className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
          >
            <span className="font-medium">{item.label}</span>
          </Link>
        ))}
      </nav>

      <div className="absolute bottom-4 left-4 right-4">
        <div className="bg-neutral-900 rounded-lg p-3 text-xs text-neutral-500 border border-neutral-800">
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2 h-2 bg-green-500 rounded-full pulse"></span>
            <span>System Online</span>
          </div>
          <div>v1.0.0 | Port 9000</div>
        </div>
      </div>
    </aside>
  )
}

// Header with live clock and refresh
function Header({ onRefresh }) {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  return (
    <header className="bg-neutral-900 border-b border-neutral-800 px-6 py-4 flex items-center justify-between">
      <div>
        <h2 className="text-xl font-semibold text-white">Fraud Prevention Dashboard</h2>
        <p className="text-sm text-neutral-500">Real-time monitoring and analytics</p>
      </div>
      <div className="flex items-center gap-4">
        <div className="text-right">
          <div className="text-sm font-medium text-white">{time.toLocaleTimeString('en-IN')}</div>
          <div className="text-xs text-neutral-500">{time.toLocaleDateString('en-IN')}</div>
        </div>
        <button onClick={onRefresh} className="btn-primary">
          Refresh
        </button>
      </div>
    </header>
  )
}

// Main App
function App() {
  const [refreshKey, setRefreshKey] = useState(0)

  const handleRefresh = () => setRefreshKey(k => k + 1)

  return (
    <BrowserRouter>
      <div className="flex min-h-screen bg-black">
        <Sidebar />
        <div className="flex-1 ml-64">
          <Header onRefresh={handleRefresh} />
          <main className="p-6">
            <Routes>
              <Route path="/" element={<Dashboard key={refreshKey} />} />
              <Route path="/transactions" element={<Transactions key={refreshKey} />} />
              <Route path="/users" element={<Users key={refreshKey} />} />
              <Route path="/fraud-rings" element={<FraudRings key={refreshKey} />} />
              <Route path="/sandbox" element={<Sandbox key={refreshKey} />} />
              <Route path="/patterns" element={<Patterns key={refreshKey} />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}

export default App
