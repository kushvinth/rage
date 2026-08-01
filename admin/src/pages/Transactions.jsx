import { useState, useEffect } from 'react'
import { ChevronDown, ChevronUp, AlertTriangle } from 'lucide-react'

const API_BASE = 'http://localhost:8000'

export default function Transactions() {
    const [transactions, setTransactions] = useState([])
    const [loading, setLoading] = useState(true)
    const [filter, setFilter] = useState('all')
    const [expandedIds, setExpandedIds] = useState(new Set())

    useEffect(() => {
        fetchTransactions()
    }, [filter])

    async function fetchTransactions() {
        try {
            const res = await fetch(`${API_BASE}/admin/transactions?filter=${filter}&limit=50`)
            if (res.ok) {
                const data = await res.json()
                setTransactions(data.transactions || [])
            }
        } catch (e) {
            console.error('Transactions fetch error:', e)
        } finally {
            setLoading(false)
        }
    }

    const toggleExpand = (id) => {
        setExpandedIds(prev => {
            const next = new Set(prev)
            if (next.has(id)) next.delete(id)
            else next.add(id)
            return next
        })
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h2 className="text-2xl font-bold">Transactions</h2>
                <div className="flex gap-2">
                    {['all', 'high', 'medium', 'blocked'].map(f => (
                        <button
                            key={f}
                            onClick={() => setFilter(f)}
                            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${filter === f
                                ? 'bg-orange-500 text-black'
                                : 'bg-neutral-900 text-neutral-400 hover:bg-neutral-800 border border-neutral-800'
                                }`}
                        >
                            {f.toUpperCase()}
                        </button>
                    ))}
                </div>
            </div>

            <div className="card overflow-hidden p-0">
                <table className="w-full text-left border-collapse">
                    <thead className="bg-neutral-900 text-neutral-400 text-sm">
                        <tr>
                            <th className="p-4">Reference</th>
                            <th className="p-4">Amount</th>
                            <th className="p-4">Status</th>
                            <th className="p-4">Risk</th>
                            <th className="p-4">Score</th>
                            <th className="p-4">Time</th>
                            <th className="p-4"></th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-neutral-800">
                        {loading ? (
                            <tr><td colSpan={7} className="text-center text-neutral-600 py-8">Loading...</td></tr>
                        ) : transactions.length === 0 ? (
                            <tr><td colSpan={7} className="text-center text-neutral-600 py-8">No transactions found</td></tr>
                        ) : (
                            transactions.map((tx, i) => (
                                <TransactionRow
                                    key={i}
                                    tx={tx}
                                    expanded={expandedIds.has(tx.reference_id)}
                                    onToggle={() => toggleExpand(tx.reference_id)}
                                />
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    )
}

function TransactionRow({ tx, expanded, onToggle }) {
    const isHighRisk = (tx.category === 'HIGH' || tx.should_block)

    return (
        <>
            <tr className={`hover:bg-neutral-900/50 transition cursor-pointer ${expanded ? 'bg-neutral-900/30' : ''}`} onClick={onToggle}>
                <td className="p-4 font-mono text-neutral-300 text-sm">
                    {expanded ? <ChevronUp size={16} className="inline mr-2 text-neutral-500" /> : <ChevronDown size={16} className="inline mr-2 text-neutral-500" />}
                    {tx.reference_id}
                </td>
                <td className="p-4 text-orange-500 font-medium">Rs. {tx.amount?.toLocaleString()}</td>
                <td className="p-4">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${tx.status === 'BLOCKED' ? 'bg-red-900/30 text-red-500 border border-red-900' :
                            tx.status === 'TIMELOCKED' ? 'bg-yellow-900/30 text-yellow-500 border border-yellow-900' :
                                'bg-green-900/30 text-green-500 border border-green-900'
                        }`}>
                        {tx.status}
                    </span>
                </td>
                <td className="p-4">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${tx.category === 'HIGH' ? 'text-red-500' :
                            tx.category === 'MEDIUM' ? 'text-yellow-500' : 'text-green-500'
                        }`}>
                        {tx.category}
                    </span>
                </td>
                <td className="p-4 font-mono text-neutral-400">{tx.score?.toFixed(1)}</td>
                <td className="p-4 text-xs text-neutral-500">{new Date(tx.timestamp).toLocaleString()}</td>
                <td className="p-4">
                    {isHighRisk && <AlertTriangle size={16} className="text-red-500" />}
                </td>
            </tr>
            {expanded && (
                <tr className="bg-neutral-900/30">
                    <td colSpan={7} className="p-4 pl-12">
                        <div className="space-y-4">
                            {/* Recommendation */}
                            <div className="flex items-start gap-3">
                                <div className={`p-2 rounded-lg ${isHighRisk ? 'bg-red-500/10' : 'bg-green-500/10'}`}>
                                    <AlertTriangle size={20} className={isHighRisk ? 'text-red-500' : 'text-green-500'} />
                                </div>
                                <div>
                                    <h4 className="text-sm font-semibold text-neutral-200">System Recommendation</h4>
                                    <p className="text-sm text-neutral-400 mt-1">{tx.recommendation}</p>
                                </div>
                            </div>

                            {/* Scoring Factors */}
                            <div>
                                <h4 className="text-xs font-semibold text-neutral-500 uppercase tracking-wider mb-2">Risk Factors & Explanations</h4>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                                    {(tx.factors || []).map((factor, idx) => (
                                        <div key={idx} className="bg-black/40 border border-neutral-800 p-3 rounded-lg">
                                            <div className="flex justify-between items-start mb-1">
                                                <span className="text-sm font-medium text-neutral-300 capitalize">{factor.name}</span>
                                                <span className={`text-xs font-bold px-1.5 py-0.5 rounded ${factor.severity === 'HIGH' ? 'bg-red-900/50 text-red-500' :
                                                        factor.severity === 'MEDIUM' ? 'bg-yellow-900/50 text-yellow-500' : 'bg-green-900/50 text-green-500'
                                                    }`}>
                                                    {factor.score}
                                                </span>
                                            </div>
                                            <p className="text-xs text-neutral-400">{factor.reason}</p>
                                        </div>
                                    ))}
                                    {(!tx.factors || tx.factors.length === 0) && (
                                        <div className="text-sm text-neutral-500 italic">No specific risk factors logged for this transaction.</div>
                                    )}
                                </div>
                            </div>
                        </div>
                    </td>
                </tr>
            )}
        </>
    )
}
