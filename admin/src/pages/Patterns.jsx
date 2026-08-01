import { useState, useEffect } from 'react'

const API_BASE = 'http://localhost:8000'

export default function Patterns() {
    const [patterns, setPatterns] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchPatterns()
    }, [])

    async function fetchPatterns() {
        try {
            const res = await fetch(`${API_BASE}/admin/patterns`)
            if (res.ok) {
                const data = await res.json()
                setPatterns(data.patterns || [])
            }
        } catch (e) {
            console.error('Patterns fetch error:', e)
        } finally {
            setLoading(false)
        }
    }

    const getSeverityClass = (severity) => {
        switch (severity?.toUpperCase()) {
            case 'CRITICAL': return 'badge-high'
            case 'HIGH': return 'badge-high'
            case 'MEDIUM': return 'badge-medium'
            default: return 'badge-low'
        }
    }

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold">Synapse Fraud Patterns</h2>
            <p className="text-neutral-500">Fraud patterns from the federated learning network</p>

            {/* Info Card */}
            <div className="card border-orange-500">
                <h3 className="text-lg font-semibold mb-2">About Synapse</h3>
                <p className="text-sm text-neutral-400 mb-3">
                    Synapse is rage's federated learning system that shares fraud patterns across institutions
                    without exposing sensitive transaction data.
                </p>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                    <div className="bg-neutral-900 rounded p-3 border border-neutral-800">
                        <div className="font-medium text-orange-400">gRPC Transport</div>
                        <div className="text-neutral-500">Secure peer-to-peer communication</div>
                    </div>
                    <div className="bg-neutral-900 rounded p-3 border border-neutral-800">
                        <div className="font-medium text-orange-400">PyTorch Models</div>
                        <div className="text-neutral-500">Delta updates without raw data</div>
                    </div>
                    <div className="bg-neutral-900 rounded p-3 border border-neutral-800">
                        <div className="font-medium text-orange-400">HMAC Validation</div>
                        <div className="text-neutral-500">Pattern integrity verification</div>
                    </div>
                </div>
            </div>

            {/* Patterns Table */}
            <div className="card overflow-hidden p-0">
                <table>
                    <thead>
                        <tr>
                            <th>Type</th>
                            <th>Severity</th>
                            <th>Hash</th>
                            <th>Occurrences</th>
                            <th>Source</th>
                        </tr>
                    </thead>
                    <tbody>
                        {loading ? (
                            <tr><td colSpan={5} className="text-center text-neutral-600 py-8">Loading...</td></tr>
                        ) : patterns.length === 0 ? (
                            <tr><td colSpan={5} className="text-center text-neutral-600 py-8">No patterns found</td></tr>
                        ) : (
                            patterns.map((p, i) => (
                                <tr key={i}>
                                    <td className="font-medium text-neutral-300">{p.pattern_type}</td>
                                    <td>
                                        <span className={`badge ${getSeverityClass(p.severity)}`}>
                                            {p.severity}
                                        </span>
                                    </td>
                                    <td className="font-mono text-xs text-neutral-500">{p.pattern_hash?.slice(0, 16)}...</td>
                                    <td className="text-orange-400">{p.occurrence_count}</td>
                                    <td className="font-mono text-xs text-neutral-500">{p.source?.slice(0, 12)}...</td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    )
}
