import { useState, useEffect, useRef } from 'react'

const API_BASE = 'http://localhost:8000'

export default function FraudRings() {
    const [data, setData] = useState({ fraud_rings: [], high_risk_users: [], graph_nodes: 0, graph_edges: 0, graph_viz: { nodes: [], links: [] } })
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchRings()
    }, [])

    async function fetchRings() {
        try {
            const res = await fetch(`${API_BASE}/admin/fraud-rings`)
            if (res.ok) {
                const result = await res.json()
                setData(result)
            }
        } catch (e) {
            console.error('Fraud rings fetch error:', e)
        } finally {
            setLoading(false)
        }
    }

    const rings = data.fraud_rings || []
    const highRiskUsers = data.high_risk_users || []

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold">Fraud Ring Detection</h2>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="card">
                    <div className="text-neutral-500 text-sm">Graph Nodes</div>
                    <div className="text-3xl font-bold text-orange-500">{data.graph_nodes || 0}</div>
                </div>
                <div className="card">
                    <div className="text-neutral-500 text-sm">Graph Edges</div>
                    <div className="text-3xl font-bold text-orange-500">{data.graph_edges || 0}</div>
                </div>
                <div className="card">
                    <div className="text-neutral-500 text-sm">Detected Rings</div>
                    <div className="text-3xl font-bold text-red-500">{rings.length}</div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Visual Graph */}
                <div className="lg:col-span-2 card h-[500px] flex flex-col">
                    <h3 className="text-lg font-semibold mb-4">Network Visualization</h3>
                    <div className="flex-1 bg-black/20 rounded-lg overflow-hidden border border-neutral-800 relative">
                        {loading ? (
                            <div className="absolute inset-0 flex items-center justify-center text-neutral-500">Loading Network...</div>
                        ) : data.graph_viz?.nodes?.length > 0 ? (
                            <ForceGraph nodes={data.graph_viz.nodes} links={data.graph_viz.links} />
                        ) : (
                            <div className="absolute inset-0 flex items-center justify-center text-neutral-500">No graph data available</div>
                        )}
                    </div>
                </div>

                {/* Ring List */}
                <div className="card h-[500px] overflow-y-auto">
                    <h3 className="text-lg font-semibold mb-4 sticky top-0 bg-[#0A0A0A] pb-2 z-10 border-b border-neutral-800">Detected Rings</h3>
                    {rings.length === 0 ? (
                        <div className="text-neutral-600 py-4">No fraud rings detected</div>
                    ) : (
                        <div className="space-y-3">
                            {rings.map((ring, i) => (
                                <div key={i} className="bg-neutral-900 rounded-lg p-4 border border-neutral-800">
                                    <div className="flex items-center justify-between mb-2">
                                        <span className="badge badge-high">Ring {i + 1}</span>
                                        <span className="text-sm text-neutral-500">{ring.size} users</span>
                                    </div>
                                    <div className="text-xs text-neutral-400 mb-2 font-mono">
                                        {ring.device || 'Shared Identifier'}
                                    </div>
                                    <div className="flex flex-wrap gap-2">
                                        {(ring.users || []).map((u, j) => (
                                            <span key={j} className="text-xs bg-neutral-800 px-2 py-1 rounded border border-neutral-700 text-neutral-300">
                                                {u.slice(0, 8)}...
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            {/* High Risk Users Table */}
            <div className="card">
                <h3 className="text-lg font-semibold mb-4">High Risk Entities</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                    {highRiskUsers.map((u, i) => (
                        <div key={i} className="bg-neutral-900 rounded-lg p-3 border border-neutral-800 flex justify-between items-center group hover:border-red-900/50 transition">
                            <span className="text-neutral-300 text-sm font-mono truncate mr-2" title={u.user_id}>{u.user_id}</span>
                            <span className="text-red-500 font-bold text-sm bg-red-900/20 px-2 py-0.5 rounded">{u.risk_score.toFixed(0)}</span>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}

function ForceGraph({ nodes, links }) {
    // Simple force simulation logic
    const svgRef = useRef(null)
    const [layoutNodes, setLayoutNodes] = useState([])

    useEffect(() => {
        if (!nodes.length) return

        // 1. Initialize positions
        const width = 600
        const height = 400
        const initialNodes = nodes.map(n => ({
            ...n,
            x: Math.random() * width,
            y: Math.random() * height,
            vx: 0, vy: 0
        }))

        // 2. Run simulation (offline)
        // Simple attraction/repulsion
        for (let i = 0; i < 150; i++) {
            // Repulsion
            for (let a of initialNodes) {
                for (let b of initialNodes) {
                    if (a === b) continue
                    const dx = a.x - b.x
                    const dy = a.y - b.y
                    const dist = Math.sqrt(dx * dx + dy * dy) || 1
                    if (dist < 50) {
                        const force = 100 / (dist * dist)
                        a.vx += (dx / dist) * force
                        a.vy += (dy / dist) * force
                    }
                }
            }

            // Attraction (Links)
            links.forEach(link => {
                const source = initialNodes.find(n => n.id === link.source)
                const target = initialNodes.find(n => n.id === link.target)
                if (source && target) {
                    const dx = target.x - source.x
                    const dy = target.y - source.y
                    const dist = Math.sqrt(dx * dx + dy * dy) || 1
                    const force = (dist - 100) * 0.05
                    source.vx += (dx / dist) * force
                    source.vy += (dy / dist) * force
                    target.vx -= (dx / dist) * force
                    target.vy -= (dy / dist) * force
                }
            })

            // Center gravity
            initialNodes.forEach(n => {
                n.vx += (width / 2 - n.x) * 0.01
                n.vy += (height / 2 - n.y) * 0.01
                n.x += n.vx
                n.y += n.vy
                n.vx *= 0.5 // friction
                n.vy *= 0.5
            })
        }

        setLayoutNodes(initialNodes)
    }, [nodes, links])

    return (
        <svg ref={svgRef} width="100%" height="100%" viewBox="0 0 600 400" className="w-full h-full">
            <defs>
                <marker id="arrow" viewBox="0 -5 10 10" refX="15" refY="0" markerWidth="6" markerHeight="6" orient="auto">
                    <path d="M0,-5L10,0L0,5" fill="#525252" />
                </marker>
            </defs>
            {/* Links */}
            {links.map((link, i) => {
                const s = layoutNodes.find(n => n.id === link.source)
                const t = layoutNodes.find(n => n.id === link.target)
                if (!s || !t) return null
                return (
                    <line
                        key={i}
                        x1={s.x} y1={s.y}
                        x2={t.x} y2={t.y}
                        stroke="#525252"
                        strokeWidth="1"
                        markerEnd="url(#arrow)"
                    />
                )
            })}

            {/* Nodes */}
            {layoutNodes.map((node, i) => (
                <g key={i} transform={`translate(${node.x},${node.y})`}>
                    <circle
                        r={node.risk > 50 ? 8 : 5}
                        fill={node.risk > 50 ? "#EF4444" : "#A3A3A3"}
                        stroke="#171717"
                        strokeWidth="2"
                    />
                    <title>{node.id} (Risk: {node.risk})</title>
                </g>
            ))}
        </svg>
    )
}
