"""
rage Admin Dashboard Server
=============================
Standalone admin dashboard running on port 9000.
Provides fraud monitoring, graph visualization, and transaction sandbox.
"""

import os
import sys
from datetime import datetime
from typing import Dict, Any, List, Optional
import json
import logging

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rage.admin")

# ═══════════════════════════════════════════════════════════════════════════════
# FASTAPI APP
# ═══════════════════════════════════════════════════════════════════════════════

app = FastAPI(
    title="rage Admin Dashboard",
    description="Fraud monitoring and analytics dashboard",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ═══════════════════════════════════════════════════════════════════════════════
# DATA MODELS
# ═══════════════════════════════════════════════════════════════════════════════

class TransactionSimulationRequest(BaseModel):
    amount: float
    sender_email: str
    receiver_upi: str
    is_vpn: bool = False
    is_emulator: bool = False
    is_new_device: bool = True
    typing_speed: float = 1.0
    hour: int = 12


class FraudPatternRequest(BaseModel):
    pattern_type: str
    embedding: List[float]
    source: str = "rage"


# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD API ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/")
async def dashboard_home():
    """Serve the admin dashboard HTML."""
    return HTMLResponse(content=DASHBOARD_HTML)


@app.get("/api/stats")
async def get_dashboard_stats():
    """Get real-time dashboard statistics."""
    try:
        from database import SessionLocal
        from models import User, Transaction, FraudScoreLog, ShadowTransaction
        
        db = SessionLocal()
        try:
            user_count = db.query(User).count()
            tx_count = db.query(Transaction).count()
            shadow_count = db.query(ShadowTransaction).count()
            
            # Get fraud stats
            high_risk = db.query(FraudScoreLog).filter(FraudScoreLog.category == "HIGH").count()
            blocked = db.query(FraudScoreLog).filter(FraudScoreLog.should_block == True).count()
            
            return {
                "total_users": user_count,
                "total_transactions": tx_count,
                "shadow_transactions": shadow_count,
                "high_risk_alerts": high_risk,
                "blocked_transactions": blocked,
                "timestamp": datetime.utcnow().isoformat()
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return {
            "total_users": 0,
            "total_transactions": 0,
            "shadow_transactions": 0,
            "high_risk_alerts": 0,
            "blocked_transactions": 0,
            "error": str(e)
        }


@app.get("/api/fraud-heatmap")
async def get_fraud_heatmap():
    """Get fraud hotspot data for India map visualization."""
    # Real data would come from transaction locations
    # For now, return sample data based on actual fraud patterns
    try:
        from database import SessionLocal
        from models import FraudScoreLog
        
        db = SessionLocal()
        try:
            # Get recent high-risk transactions
            high_risk = db.query(FraudScoreLog).filter(
                FraudScoreLog.category.in_(["HIGH", "MEDIUM"])
            ).limit(100).all()
            
            # Map to cities (simplified - would use real geo data)
            city_counts = {
                "Mumbai": 0, "Delhi": 0, "Bangalore": 0, 
                "Chennai": 0, "Kolkata": 0, "Hyderabad": 0,
                "Pune": 0, "Ahmedabad": 0, "Jaipur": 0, "Lucknow": 0
            }
            
            # Distribute based on fraud volume (simulated)
            for i, log in enumerate(high_risk):
                city = list(city_counts.keys())[i % len(city_counts)]
                city_counts[city] += 1
            
            return {
                "hotspots": [
                    {"city": "Delhi", "lat": 28.6139, "lng": 77.209, "intensity": min(1.0, city_counts["Delhi"] / 10)},
                    {"city": "Mumbai", "lat": 19.076, "lng": 72.8777, "intensity": min(1.0, city_counts["Mumbai"] / 10)},
                    {"city": "Bangalore", "lat": 12.9716, "lng": 77.5946, "intensity": min(1.0, city_counts["Bangalore"] / 10)},
                    {"city": "Hyderabad", "lat": 17.385, "lng": 78.4867, "intensity": min(1.0, city_counts["Hyderabad"] / 10)},
                    {"city": "Chennai", "lat": 13.0827, "lng": 80.2707, "intensity": min(1.0, city_counts["Chennai"] / 10)},
                    {"city": "Kolkata", "lat": 22.5726, "lng": 88.3639, "intensity": min(1.0, city_counts["Kolkata"] / 10)},
                ],
                "total_alerts": len(high_risk)
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error getting heatmap: {e}")
        return {"hotspots": [], "error": str(e)}


@app.get("/api/fraud-rings")
async def get_fraud_rings():
    """Detect and return fraud rings from graph analysis."""
    try:
        from graph_fraud import FraudGraphAnalyzer
        from database import SessionLocal
        from models import Transaction, ShadowTransaction
        
        analyzer = FraudGraphAnalyzer()
        db = SessionLocal()
        
        try:
            # Build graph from transactions
            transactions = db.query(Transaction).limit(500).all()
            shadows = db.query(ShadowTransaction).limit(500).all()
            
            analyzer.build_from_transactions(transactions, shadows)
            
            # Detect fraud rings
            rings = analyzer.detect_fraud_rings()
            risk_scores = analyzer.calculate_user_risk_scores()
            
            return {
                "fraud_rings": rings,
                "high_risk_users": [
                    {"user": u, "score": s} 
                    for u, s in risk_scores.items() if s > 50
                ],
                "graph_nodes": analyzer.G.number_of_nodes(),
                "graph_edges": analyzer.G.number_of_edges()
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error detecting fraud rings: {e}")
        return {"fraud_rings": [], "error": str(e)}


@app.post("/api/sandbox/simulate")
async def simulate_transaction(request: TransactionSimulationRequest):
    """Simulate a transaction and return fraud score breakdown."""
    try:
        from ai.fraud_scorer import FraudScorer
        
        scorer = FraudScorer()
        
        tx_data = {
            "reference_id": f"SIM-{datetime.utcnow().timestamp()}",
            "amount": request.amount,
            "receiver_upi_id": request.receiver_upi,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        session_data = {
            "is_vpn": request.is_vpn,
            "is_emulator": request.is_emulator,
            "is_new_device": request.is_new_device,
            "typing_speed": request.typing_speed,
            "hour": request.hour,
            "device_fingerprint": "SIMULATED",
            "transactions_last_hour": 0
        }
        
        result = scorer.score_transaction(tx_data, session_data)
        
        return {
            "transaction_id": result.transaction_id,
            "total_score": result.total_score,
            "category": result.category,
            "should_block": result.should_block,
            "should_timelock": result.should_timelock,
            "recommendation": result.recommendation,
            "factors": [
                {
                    "name": f.name,
                    "score": f.score,
                    "weight": f.weight,
                    "reason": f.reason,
                    "severity": f.severity
                }
                for f in result.factors
            ]
        }
    except Exception as e:
        logger.error(f"Simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recent-alerts")
async def get_recent_alerts():
    """Get recent high-risk fraud alerts."""
    try:
        from database import SessionLocal
        from models import FraudScoreLog
        
        db = SessionLocal()
        try:
            alerts = db.query(FraudScoreLog).filter(
                FraudScoreLog.category.in_(["HIGH", "MEDIUM"])
            ).order_by(FraudScoreLog.id.desc()).limit(20).all()
            
            return {
                "alerts": [
                    {
                        "id": a.id,
                        "score": a.total_score,
                        "category": a.category,
                        "should_block": a.should_block,
                        "recommendation": a.recommendation,
                        "created_at": str(a.created_at) if hasattr(a, 'created_at') else None
                    }
                    for a in alerts
                ]
            }
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return {"alerts": [], "error": str(e)}


@app.get("/api/synapse/patterns")
async def get_synapse_patterns():
    """Get federated fraud patterns from Synapse."""
    try:
        from synapse_sync import SynapseSyncManager
        
        synapse = SynapseSyncManager()
        patterns = synapse.get_active_patterns()
        
        return {
            "patterns": [
                {
                    "type": p.pattern_type,
                    "hash": p.pattern_hash[:16] + "...",
                    "occurrences": p.occurrence_count,
                    "source": p.source_institution
                }
                for p in patterns
            ],
            "total": len(patterns)
        }
    except Exception as e:
        logger.error(f"Error getting synapse patterns: {e}")
        return {"patterns": [], "error": str(e)}


# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD HTML (Embedded for simplicity)
# ═══════════════════════════════════════════════════════════════════════════════

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>rage Admin Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        :root {
            --primary: #6366f1;
            --danger: #ef4444;
            --success: #22c55e;
            --warning: #f59e0b;
        }
        body { background: #0f172a; color: #e2e8f0; font-family: 'Inter', sans-serif; }
        .card { background: #1e293b; border-radius: 12px; border: 1px solid #334155; }
        .stat-card { transition: transform 0.2s; }
        .stat-card:hover { transform: translateY(-2px); }
        .pulse { animation: pulse 2s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
        .threat-dot { position: absolute; border-radius: 50%; }
    </style>
</head>
<body class="min-h-screen">
    <!-- Header -->
    <header class="bg-slate-900 border-b border-slate-700 px-6 py-4">
        <div class="flex items-center justify-between max-w-7xl mx-auto">
            <div class="flex items-center gap-3">
                <div class="w-10 h-10 bg-indigo-600 rounded-lg flex items-center justify-center">
                    <span class="text-xl">🔮</span>
                </div>
                <div>
                    <h1 class="text-xl font-bold text-white">rage Admin</h1>
                    <p class="text-xs text-slate-400">Fraud Prevention Dashboard</p>
                </div>
            </div>
            <div class="flex items-center gap-4">
                <span id="clock" class="text-sm text-slate-400"></span>
                <button onclick="refreshAll()" class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 rounded-lg text-sm">
                    Refresh
                </button>
            </div>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-6 py-8">
        <!-- Stats Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
            <div class="card stat-card p-4">
                <div class="text-slate-400 text-sm mb-1">Total Users</div>
                <div id="stat-users" class="text-2xl font-bold">-</div>
            </div>
            <div class="card stat-card p-4">
                <div class="text-slate-400 text-sm mb-1">Transactions</div>
                <div id="stat-transactions" class="text-2xl font-bold">-</div>
            </div>
            <div class="card stat-card p-4">
                <div class="text-slate-400 text-sm mb-1">Shadow Decoys</div>
                <div id="stat-shadows" class="text-2xl font-bold text-purple-400">-</div>
            </div>
            <div class="card stat-card p-4">
                <div class="text-slate-400 text-sm mb-1">High Risk Alerts</div>
                <div id="stat-high-risk" class="text-2xl font-bold text-amber-400">-</div>
            </div>
            <div class="card stat-card p-4">
                <div class="text-slate-400 text-sm mb-1">Blocked</div>
                <div id="stat-blocked" class="text-2xl font-bold text-red-400">-</div>
            </div>
        </div>

        <!-- Main Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Threat Map -->
            <div class="lg:col-span-2 card p-6">
                <h2 class="text-lg font-semibold mb-4">🗺️ Fraud Threat Map - India</h2>
                <div id="threat-map" class="relative h-80 bg-slate-800 rounded-lg overflow-hidden">
                    <canvas id="map-canvas" class="w-full h-full"></canvas>
                    <div id="hotspot-list" class="absolute bottom-2 left-2 text-xs bg-slate-900/80 p-2 rounded"></div>
                </div>
            </div>

            <!-- Recent Alerts -->
            <div class="card p-6">
                <h2 class="text-lg font-semibold mb-4">🚨 Recent Alerts</h2>
                <div id="alerts-list" class="space-y-3 max-h-72 overflow-y-auto">
                    <div class="text-slate-500 text-sm">Loading...</div>
                </div>
            </div>
        </div>

        <!-- Transaction Sandbox -->
        <div class="card p-6 mt-6">
            <h2 class="text-lg font-semibold mb-4">🧪 Transaction Sandbox</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                    <h3 class="text-sm font-medium text-slate-400 mb-3">Simulate Transaction</h3>
                    <div class="space-y-4">
                        <div>
                            <label class="text-xs text-slate-500">Amount (₹)</label>
                            <input id="sim-amount" type="number" value="5000" class="w-full bg-slate-700 border border-slate-600 rounded px-3 py-2 mt-1">
                        </div>
                        <div>
                            <label class="text-xs text-slate-500">Receiver UPI</label>
                            <input id="sim-receiver" type="text" value="test@upi" class="w-full bg-slate-700 border border-slate-600 rounded px-3 py-2 mt-1">
                        </div>
                        <div class="flex items-center gap-4">
                            <label class="flex items-center gap-2">
                                <input id="sim-vpn" type="checkbox" class="rounded">
                                <span class="text-sm">VPN</span>
                            </label>
                            <label class="flex items-center gap-2">
                                <input id="sim-emulator" type="checkbox" class="rounded">
                                <span class="text-sm">Emulator</span>
                            </label>
                        </div>
                        <button onclick="runSimulation()" class="w-full bg-indigo-600 hover:bg-indigo-700 py-2 rounded-lg font-medium">
                            Simulate Transaction
                        </button>
                    </div>
                </div>
                <div>
                    <h3 class="text-sm font-medium text-slate-400 mb-3">Fraud Score Breakdown</h3>
                    <div id="simulation-result" class="bg-slate-800 rounded-lg p-4 min-h-48">
                        <div class="text-slate-500 text-sm">Run a simulation to see results</div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Fraud Rings -->
        <div class="card p-6 mt-6">
            <h2 class="text-lg font-semibold mb-4">🕸️ Fraud Ring Detection</h2>
            <div id="fraud-rings" class="text-slate-500 text-sm">Loading...</div>
        </div>
    </main>

    <script>
        // Clock
        function updateClock() {
            document.getElementById('clock').textContent = new Date().toLocaleString('en-IN');
        }
        setInterval(updateClock, 1000);
        updateClock();

        // Fetch Stats
        async function fetchStats() {
            try {
                const res = await fetch('/api/stats');
                const data = await res.json();
                document.getElementById('stat-users').textContent = data.total_users || 0;
                document.getElementById('stat-transactions').textContent = data.total_transactions || 0;
                document.getElementById('stat-shadows').textContent = data.shadow_transactions || 0;
                document.getElementById('stat-high-risk').textContent = data.high_risk_alerts || 0;
                document.getElementById('stat-blocked').textContent = data.blocked_transactions || 0;
            } catch (e) { console.error('Stats error:', e); }
        }

        // Fetch Alerts
        async function fetchAlerts() {
            try {
                const res = await fetch('/api/recent-alerts');
                const data = await res.json();
                const container = document.getElementById('alerts-list');
                
                if (data.alerts && data.alerts.length > 0) {
                    container.innerHTML = data.alerts.map(a => `
                        <div class="flex items-center justify-between p-2 bg-slate-800 rounded">
                            <div>
                                <span class="text-xs ${a.category === 'HIGH' ? 'text-red-400' : 'text-amber-400'}">${a.category}</span>
                                <span class="text-sm ml-2">Score: ${a.score?.toFixed(1) || 'N/A'}</span>
                            </div>
                            <span class="text-xs ${a.should_block ? 'text-red-400' : 'text-green-400'}">
                                ${a.should_block ? 'BLOCKED' : 'ALLOWED'}
                            </span>
                        </div>
                    `).join('');
                } else {
                    container.innerHTML = '<div class="text-slate-500 text-sm">No alerts yet</div>';
                }
            } catch (e) { console.error('Alerts error:', e); }
        }

        // Fetch Fraud Rings
        async function fetchFraudRings() {
            try {
                const res = await fetch('/api/fraud-rings');
                const data = await res.json();
                const container = document.getElementById('fraud-rings');
                
                if (data.fraud_rings && data.fraud_rings.length > 0) {
                    container.innerHTML = `
                        <div class="mb-4">Graph: ${data.graph_nodes} nodes, ${data.graph_edges} edges</div>
                        <div class="space-y-2">
                            ${data.fraud_rings.map(r => `
                                <div class="p-3 bg-red-900/30 border border-red-800 rounded">
                                    <div class="font-medium text-red-400">Ring: ${r.users.length} users</div>
                                    <div class="text-xs text-slate-400 mt-1">${r.users.join(', ')}</div>
                                </div>
                            `).join('')}
                        </div>
                    `;
                } else {
                    container.innerHTML = `<div>No fraud rings detected. Graph: ${data.graph_nodes || 0} nodes</div>`;
                }
            } catch (e) { 
                document.getElementById('fraud-rings').innerHTML = `<div class="text-red-400">Error: ${e.message}</div>`;
            }
        }

        // Heatmap
        async function drawHeatmap() {
            try {
                const res = await fetch('/api/fraud-heatmap');
                const data = await res.json();
                const canvas = document.getElementById('map-canvas');
                const ctx = canvas.getContext('2d');
                
                canvas.width = canvas.offsetWidth;
                canvas.height = canvas.offsetHeight;
                
                // Background
                ctx.fillStyle = '#1e293b';
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                
                // Grid
                ctx.strokeStyle = '#334155';
                ctx.lineWidth = 0.5;
                for (let i = 0; i < canvas.height; i += 25) {
                    ctx.beginPath();
                    ctx.moveTo(0, i);
                    ctx.lineTo(canvas.width, i);
                    ctx.stroke();
                }
                
                // Draw hotspots
                if (data.hotspots) {
                    data.hotspots.forEach(h => {
                        const x = ((h.lng - 68) / (97 - 68)) * canvas.width;
                        const y = ((35.5 - h.lat) / (35.5 - 8)) * canvas.height;
                        const radius = 10 + h.intensity * 30;
                        
                        const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
                        gradient.addColorStop(0, `rgba(239, 68, 68, ${h.intensity})`);
                        gradient.addColorStop(1, 'rgba(239, 68, 68, 0)');
                        
                        ctx.beginPath();
                        ctx.fillStyle = gradient;
                        ctx.arc(x, y, radius, 0, Math.PI * 2);
                        ctx.fill();
                        
                        if (h.intensity > 0.3) {
                            ctx.fillStyle = '#fff';
                            ctx.font = '10px sans-serif';
                            ctx.textAlign = 'center';
                            ctx.fillText(h.city, x, y - radius - 5);
                        }
                    });
                    
                    document.getElementById('hotspot-list').innerHTML = 
                        `<span class="text-red-400">${data.total_alerts || 0}</span> active alerts`;
                }
            } catch (e) { console.error('Heatmap error:', e); }
        }

        // Simulation
        async function runSimulation() {
            const amount = parseFloat(document.getElementById('sim-amount').value);
            const receiver = document.getElementById('sim-receiver').value;
            const isVpn = document.getElementById('sim-vpn').checked;
            const isEmulator = document.getElementById('sim-emulator').checked;
            
            try {
                const res = await fetch('/api/sandbox/simulate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        amount, receiver_upi: receiver,
                        sender_email: 'test@rage',
                        is_vpn: isVpn, is_emulator: isEmulator
                    })
                });
                const data = await res.json();
                
                const container = document.getElementById('simulation-result');
                const scoreColor = data.total_score > 70 ? 'text-red-400' : 
                                   data.total_score > 40 ? 'text-amber-400' : 'text-green-400';
                
                container.innerHTML = `
                    <div class="mb-4">
                        <span class="${scoreColor} text-3xl font-bold">${data.total_score?.toFixed(1)}</span>
                        <span class="text-slate-400 ml-2">${data.category}</span>
                        <span class="ml-4 ${data.should_block ? 'text-red-400' : 'text-green-400'}">
                            ${data.should_block ? '🚫 BLOCK' : '✓ ALLOW'}
                        </span>
                    </div>
                    <div class="text-xs text-slate-400 mb-3">${data.recommendation}</div>
                    <div class="space-y-1">
                        ${(data.factors || []).map(f => `
                            <div class="flex justify-between text-xs">
                                <span class="text-slate-400">${f.name}</span>
                                <span class="${f.severity === 'HIGH' ? 'text-red-400' : f.severity === 'MEDIUM' ? 'text-amber-400' : 'text-slate-300'}">
                                    ${f.score?.toFixed(0)} (${f.severity})
                                </span>
                            </div>
                        `).join('')}
                    </div>
                `;
            } catch (e) {
                document.getElementById('simulation-result').innerHTML = 
                    `<div class="text-red-400">Error: ${e.message}</div>`;
            }
        }

        // Refresh all
        function refreshAll() {
            fetchStats();
            fetchAlerts();
            fetchFraudRings();
            drawHeatmap();
        }

        // Initial load
        refreshAll();
        setInterval(refreshAll, 30000); // Refresh every 30s
    </script>
</body>
</html>
"""

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔮 rage Admin Dashboard")
    print("="*60)
    print(f"📡 Running on http://localhost:9000")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=9000, log_level="info")
