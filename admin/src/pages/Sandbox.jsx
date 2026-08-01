import { useState } from 'react'

const API_BASE = 'http://localhost:8000'

export default function Sandbox() {
    const [params, setParams] = useState({
        amount: 5000,
        receiver_upi: 'test@okicici',
        is_vpn: false,
        is_emulator: false,
        is_new_device: false,
        hour_of_day: new Date().getHours()
    })
    const [result, setResult] = useState(null)
    const [loading, setLoading] = useState(false)

    async function runSimulation() {
        setLoading(true)
        try {
            const res = await fetch(`${API_BASE}/admin/sandbox/simulate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(params)
            })
            if (res.ok) {
                setResult(await res.json())
            }
        } catch (e) {
            console.error('Simulation error:', e)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold">Transaction Sandbox</h2>
            <p className="text-neutral-500">Test the fraud scoring system with custom parameters</p>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Parameters */}
                <div className="card">
                    <h3 className="text-lg font-semibold mb-4">Simulation Parameters</h3>
                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm text-neutral-500 mb-1">Amount (Rs.)</label>
                            <input
                                type="number"
                                value={params.amount}
                                onChange={e => setParams({ ...params, amount: Number(e.target.value) })}
                            />
                        </div>
                        <div>
                            <label className="block text-sm text-neutral-500 mb-1">Receiver UPI</label>
                            <input
                                type="text"
                                value={params.receiver_upi}
                                onChange={e => setParams({ ...params, receiver_upi: e.target.value })}
                            />
                        </div>
                        <div>
                            <label className="block text-sm text-neutral-500 mb-1">Hour of Day</label>
                            <input
                                type="number"
                                min="0"
                                max="23"
                                value={params.hour_of_day}
                                onChange={e => setParams({ ...params, hour_of_day: Number(e.target.value) })}
                            />
                        </div>
                        <div className="grid grid-cols-3 gap-4">
                            <label className="flex items-center gap-2 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={params.is_vpn}
                                    onChange={e => setParams({ ...params, is_vpn: e.target.checked })}
                                    className="w-4 h-4"
                                />
                                <span className="text-sm">VPN</span>
                            </label>
                            <label className="flex items-center gap-2 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={params.is_emulator}
                                    onChange={e => setParams({ ...params, is_emulator: e.target.checked })}
                                    className="w-4 h-4"
                                />
                                <span className="text-sm">Emulator</span>
                            </label>
                            <label className="flex items-center gap-2 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={params.is_new_device}
                                    onChange={e => setParams({ ...params, is_new_device: e.target.checked })}
                                    className="w-4 h-4"
                                />
                                <span className="text-sm">New Device</span>
                            </label>
                        </div>
                        <button onClick={runSimulation} className="btn-primary w-full" disabled={loading}>
                            {loading ? 'Simulating...' : 'Run Simulation'}
                        </button>
                    </div>
                </div>

                {/* Results */}
                <div className="card">
                    <h3 className="text-lg font-semibold mb-4">Scoring Result</h3>
                    {!result ? (
                        <div className="text-neutral-600 py-8 text-center">Run a simulation to see results</div>
                    ) : (
                        <div className="space-y-4">
                            <div className="text-center py-4">
                                <div className={`text-5xl font-bold ${result.category === 'HIGH' ? 'text-red-500' :
                                        result.category === 'MEDIUM' ? 'text-orange-500' : 'text-green-500'
                                    }`}>
                                    {result.total_score?.toFixed(1)}
                                </div>
                                <div className="mt-2">
                                    <span className={`badge badge-${result.category?.toLowerCase()}`}>
                                        {result.category}
                                    </span>
                                </div>
                            </div>

                            <div className="text-sm text-neutral-400 text-center mb-4">
                                {result.recommendation}
                            </div>

                            <div className="border-t border-neutral-800 pt-4">
                                <h4 className="text-sm font-semibold mb-3">Factor Breakdown</h4>
                                <div className="space-y-2 max-h-64 overflow-y-auto">
                                    {result.factors?.map((f, i) => (
                                        <div key={i} className="flex items-center justify-between text-sm bg-neutral-900 rounded p-2">
                                            <span className="text-neutral-400">{f.name}</span>
                                            <span className={`font-medium ${f.score > 70 ? 'text-red-500' :
                                                    f.score > 40 ? 'text-orange-500' : 'text-green-500'
                                                }`}>
                                                {f.score?.toFixed(0)}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
