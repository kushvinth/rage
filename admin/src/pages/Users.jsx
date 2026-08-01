import { useState, useEffect } from 'react'

const API_BASE = 'http://localhost:8000'

export default function Users() {
    const [users, setUsers] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchUsers()
    }, [])

    async function fetchUsers() {
        try {
            const res = await fetch(`${API_BASE}/admin/users`)
            if (res.ok) {
                const data = await res.json()
                setUsers(data.users || [])
            }
        } catch (e) {
            console.error('Users fetch error:', e)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h2 className="text-2xl font-bold">Users ({users.length})</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {loading ? (
                    <div className="col-span-3 text-center text-neutral-600 py-8">Loading...</div>
                ) : (
                    users.map((user, i) => (
                        <div key={i} className="card hover:border-orange-500 transition-colors">
                            <div className="flex items-center gap-3 mb-3">
                                <div className="w-10 h-10 bg-orange-500 rounded-full flex items-center justify-center text-black font-bold">
                                    {user.full_name?.charAt(0) || '?'}
                                </div>
                                <div>
                                    <div className="font-medium">{user.full_name}</div>
                                    <div className="text-xs text-neutral-500">{user.email}</div>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-2 text-sm">
                                <div>
                                    <span className="text-neutral-600">UPI: </span>
                                    <span className="text-orange-400">{user.upi_id}</span>
                                </div>
                                <div>
                                    <span className="text-neutral-600">Balance: </span>
                                    <span className="text-green-400">Rs. {user.balance?.toLocaleString()}</span>
                                </div>
                                <div>
                                    <span className="text-neutral-600">Limit: </span>
                                    <span className="text-neutral-300">Rs. {user.limit?.toLocaleString()}</span>
                                </div>
                                <div>
                                    <span className="text-neutral-600">Risk: </span>
                                    <span className={`font-medium ${user.risk_score > 70 ? 'text-red-500' :
                                            user.risk_score > 40 ? 'text-orange-500' : 'text-green-500'
                                        }`}>
                                        {user.risk_score?.toFixed(0) || 0}
                                    </span>
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    )
}
