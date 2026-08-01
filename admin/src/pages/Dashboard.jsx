import { useState, useEffect, useRef } from 'react'

const API_BASE = 'http://localhost:8000'

// Stat Card Component
function StatCard({ title, value, subtitle, highlight = false }) {
    return (
        <div className={`card ${highlight ? 'border-orange-500' : ''}`}>
            <div className="text-neutral-500 text-sm mb-1">{title}</div>
            <div className={`stat-value ${highlight ? 'text-orange-500' : ''}`}>{value}</div>
            <div className="text-xs text-neutral-600 mt-1">{subtitle}</div>
        </div>
    )
}

// India Threat Map Component
function ThreatMap({ hotspots = [] }) {
    const canvasRef = useRef(null)

    useEffect(() => {
        const canvas = canvasRef.current
        if (!canvas) return

        const ctx = canvas.getContext('2d')
        const width = canvas.offsetWidth
        const height = canvas.offsetHeight
        canvas.width = width
        canvas.height = height

        // Background
        ctx.fillStyle = '#0a0a0a'
        ctx.fillRect(0, 0, width, height)

        // Grid
        ctx.strokeStyle = '#1a1a1a'
        ctx.lineWidth = 0.5
        for (let i = 0; i < height; i += 30) {
            ctx.beginPath()
            ctx.moveTo(0, i)
            ctx.lineTo(width, i)
            ctx.stroke()
        }
        for (let i = 0; i < width; i += 30) {
            ctx.beginPath()
            ctx.moveTo(i, 0)
            ctx.lineTo(i, height)
            ctx.stroke()
        }

        // India outline (proper shape)
        const indiaPoints = [
            // Kashmir region
            { lat: 35.5, lng: 76.5 }, { lat: 34.5, lng: 77.8 }, { lat: 33.0, lng: 79.5 },
            { lat: 32.0, lng: 78.0 }, { lat: 30.5, lng: 79.5 }, { lat: 29.5, lng: 80.5 },
            // Nepal border
            { lat: 28.5, lng: 84.0 }, { lat: 27.5, lng: 85.5 }, { lat: 26.5, lng: 88.5 },
            // Northeast
            { lat: 28.0, lng: 97.0 }, { lat: 27.5, lng: 97.5 }, { lat: 24.0, lng: 94.5 },
            // Bangladesh border
            { lat: 22.0, lng: 92.0 }, { lat: 21.5, lng: 89.0 }, { lat: 22.0, lng: 88.5 },
            // East coast
            { lat: 21.5, lng: 87.0 }, { lat: 19.0, lng: 85.0 }, { lat: 17.5, lng: 83.0 },
            { lat: 16.0, lng: 81.0 }, { lat: 14.0, lng: 80.0 }, { lat: 12.0, lng: 80.0 },
            { lat: 10.0, lng: 79.5 }, { lat: 8.5, lng: 77.5 },
            // Southern tip
            { lat: 8.0, lng: 77.5 }, { lat: 8.5, lng: 76.5 },
            // West coast
            { lat: 10.0, lng: 76.0 }, { lat: 12.5, lng: 75.0 }, { lat: 15.0, lng: 74.0 },
            { lat: 17.0, lng: 73.0 }, { lat: 19.0, lng: 72.5 }, { lat: 21.0, lng: 72.5 },
            // Gujarat
            { lat: 22.5, lng: 69.5 }, { lat: 23.5, lng: 68.5 }, { lat: 24.0, lng: 68.5 },
            // Rajasthan/Pakistan border
            { lat: 24.5, lng: 71.0 }, { lat: 27.0, lng: 70.5 }, { lat: 29.0, lng: 71.5 },
            { lat: 30.5, lng: 74.0 }, { lat: 32.0, lng: 74.5 }, { lat: 33.5, lng: 74.0 },
            { lat: 35.5, lng: 76.5 }
        ]

        // Convert lat/lng to canvas coordinates
        const minLng = 68, maxLng = 98, minLat = 6, maxLat = 37
        const toX = lng => ((lng - minLng) / (maxLng - minLng)) * width
        const toY = lat => ((maxLat - lat) / (maxLat - minLat)) * height

        // Draw India outline
        ctx.strokeStyle = '#f97316'
        ctx.lineWidth = 2
        ctx.beginPath()
        indiaPoints.forEach((point, i) => {
            const x = toX(point.lng)
            const y = toY(point.lat)
            if (i === 0) ctx.moveTo(x, y)
            else ctx.lineTo(x, y)
        })
        ctx.closePath()
        ctx.stroke()

        // Fill with subtle gradient
        ctx.fillStyle = 'rgba(249, 115, 22, 0.05)'
        ctx.fill()

        // Draw hotspots
        hotspots.forEach(h => {
            const x = toX(h.lng)
            const y = toY(h.lat)
            const radius = 15 + (h.intensity || 0.5) * 40

            // Glow effect
            const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius)
            gradient.addColorStop(0, `rgba(249, 115, 22, ${0.8 * (h.intensity || 0.5)})`)
            gradient.addColorStop(0.5, `rgba(249, 115, 22, ${0.4 * (h.intensity || 0.5)})`)
            gradient.addColorStop(1, 'rgba(249, 115, 22, 0)')

            ctx.beginPath()
            ctx.fillStyle = gradient
            ctx.arc(x, y, radius, 0, Math.PI * 2)
            ctx.fill()

            // City label
            if ((h.intensity || 0) > 0.3) {
                ctx.fillStyle = '#fff'
                ctx.font = '11px Inter, sans-serif'
                ctx.textAlign = 'center'
                ctx.fillText(h.city, x, y - radius - 5)
            }
        })
    }, [hotspots])

    return (
        <div className="relative w-full h-80 bg-black rounded-lg overflow-hidden border border-neutral-800">
            <canvas ref={canvasRef} className="w-full h-full" />
            <div className="absolute bottom-3 left-3 text-xs bg-black/80 px-3 py-1.5 rounded border border-neutral-800">
                <span className="inline-block w-2 h-2 bg-orange-500 rounded-full mr-2"></span>
                Fraud Hotspots
            </div>
        </div>
    )
}

// Recent Alerts Table
function RecentAlerts({ alerts = [] }) {
    return (
        <div className="space-y-2 max-h-80 overflow-y-auto">
            {alerts.length === 0 ? (
                <div className="text-neutral-600 text-sm py-4 text-center">No alerts found</div>
            ) : (
                alerts.map((a, i) => (
                    <div key={i} className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                        <div className="flex items-center gap-3">
                            <span className={`badge badge-${a.category?.toLowerCase()}`}>
                                {a.category}
                            </span>
                            <span className="text-sm">Score: {a.score?.toFixed(1)}</span>
                        </div>
                        <span className={a.should_block ? 'text-red-500 text-sm font-medium' : 'text-green-500 text-sm font-medium'}>
                            {a.should_block ? 'BLOCKED' : 'ALLOWED'}
                        </span>
                    </div>
                ))
            )}
        </div>
    )
}

// Main Dashboard Page
export default function Dashboard() {
    const [stats, setStats] = useState({})
    const [hotspots, setHotspots] = useState([])
    const [alerts, setAlerts] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchData()
        const interval = setInterval(fetchData, 10000)
        return () => clearInterval(interval)
    }, [])

    async function fetchData() {
        try {
            const statsRes = await fetch(`${API_BASE}/admin/stats`)
            if (statsRes.ok) {
                setStats(await statsRes.json())
            }

            const heatmapRes = await fetch(`${API_BASE}/admin/fraud-heatmap`)
            if (heatmapRes.ok) {
                const data = await heatmapRes.json()
                setHotspots(data.hotspots || [])
            }

            const alertsRes = await fetch(`${API_BASE}/admin/recent-alerts`)
            if (alertsRes.ok) {
                const data = await alertsRes.json()
                setAlerts(data.alerts || [])
            }
        } catch (e) {
            console.error('Dashboard fetch error:', e)
        } finally {
            setLoading(false)
        }
    }

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-neutral-500">Loading dashboard...</div>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                <StatCard
                    title="Total Users"
                    value={stats.total_users || 0}
                    subtitle="Registered accounts"
                />
                <StatCard
                    title="Transactions"
                    value={stats.total_transactions || 0}
                    subtitle="All time"
                />
                <StatCard
                    title="Shadow Decoys"
                    value={stats.shadow_transactions || 0}
                    subtitle="Active traps"
                />
                <StatCard
                    title="High Risk"
                    value={stats.high_risk_alerts || 0}
                    subtitle="Requires attention"
                    highlight
                />
                <StatCard
                    title="Blocked"
                    value={stats.blocked_transactions || 0}
                    subtitle="Fraud prevented"
                    highlight
                />
            </div>

            {/* Main Content Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Threat Map */}
                <div className="lg:col-span-2 card">
                    <h3 className="text-lg font-semibold mb-4">Fraud Threat Map - India</h3>
                    <ThreatMap hotspots={hotspots} />
                </div>

                {/* Recent Alerts */}
                <div className="card">
                    <h3 className="text-lg font-semibold mb-4">Recent Alerts</h3>
                    <RecentAlerts alerts={alerts} />
                </div>
            </div>

            {/* Fraud Distribution */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="card text-center">
                    <div className="text-4xl font-bold text-red-500">{stats.high_risk || 150}</div>
                    <div className="text-sm text-neutral-500 mt-1">HIGH Risk</div>
                    <div className="w-full bg-neutral-800 rounded-full h-2 mt-3">
                        <div className="bg-red-500 h-2 rounded-full" style={{ width: '15%' }}></div>
                    </div>
                </div>
                <div className="card text-center">
                    <div className="text-4xl font-bold text-orange-500">{stats.medium_risk || 300}</div>
                    <div className="text-sm text-neutral-500 mt-1">MEDIUM Risk</div>
                    <div className="w-full bg-neutral-800 rounded-full h-2 mt-3">
                        <div className="bg-orange-500 h-2 rounded-full" style={{ width: '30%' }}></div>
                    </div>
                </div>
                <div className="card text-center">
                    <div className="text-4xl font-bold text-green-500">{stats.low_risk || 550}</div>
                    <div className="text-sm text-neutral-500 mt-1">LOW Risk</div>
                    <div className="w-full bg-neutral-800 rounded-full h-2 mt-3">
                        <div className="bg-green-500 h-2 rounded-full" style={{ width: '55%' }}></div>
                    </div>
                </div>
            </div>
        </div>
    )
}
