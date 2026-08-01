import React, { useState, useEffect, useCallback } from 'react';
import {
    Shield,
    AlertTriangle,
    TrendingUp,
    Activity,
    Clock,
    Lock,
    Unlock,
    Ban,
    CheckCircle,
    XCircle,
    Users,
    Zap,
    Eye,
    RefreshCw,
    ArrowLeft,
    ChevronDown,
    ChevronUp
} from 'lucide-react';
import * as authService from '../../utils/authService';

// ═══════════════════════════════════════════════════════════════════════════════
// FRAUD DASHBOARD - Real-time Fraud Monitoring
// ═══════════════════════════════════════════════════════════════════════════════

const FraudDashboard = ({ onBack }) => {
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [refreshing, setRefreshing] = useState(false);

    // Dashboard data
    const [stats, setStats] = useState({
        totalScore: 0,
        blockedToday: 0,
        timelocksActive: 0,
        shadowsTriggered: 0,
        spendRemaining: 0
    });

    const [recentScores, setRecentScores] = useState([]);
    const [networkStats, setNetworkStats] = useState(null);

    const fetchDashboardData = useCallback(async () => {
        try {
            const token = localStorage.getItem('token');
            const headers = { Authorization: `Bearer ${token}` };
            const apiBase = import.meta.env.VITE_API_BACKEND || 'http://localhost:8000';

            const [
                spendStatus,
                scoreHistory,
                shadowStats,
                synapseStats
            ] = await Promise.all([
                fetch(`${apiBase}/spend/limit`, { headers }).then(r => r.json()).catch(() => ({})),
                fetch(`${apiBase}/scoring/history?limit=10`, { headers }).then(r => r.json()).catch(() => []),
                fetch(`${apiBase}/shadow/stats`, { headers }).then(r => r.json()).catch(() => ({})),
                fetch(`${apiBase}/synapse/stats`, { headers }).then(r => r.json()).catch(() => null)
            ]);

            const blockedCount = (scoreHistory || []).filter(s => s.should_block).length;
            const avgScore = (scoreHistory || []).length > 0
                ? (scoreHistory || []).reduce((acc, s) => acc + s.total_score, 0) / scoreHistory.length
                : 0;

            setStats({
                totalScore: avgScore,
                blockedToday: blockedCount,
                timelocksActive: 0,
                shadowsTriggered: shadowStats?.attacks_detected || 0,
                spendRemaining: spendStatus?.remaining || 50000
            });

            setRecentScores(scoreHistory || []);
            setNetworkStats(synapseStats);

            setError(null);
        } catch (err) {
            console.error('Dashboard fetch error:', err);
            setError('Failed to load real-time protection data');
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    }, []);

    useEffect(() => {
        fetchDashboardData();
        const interval = setInterval(fetchDashboardData, 30000);
        return () => clearInterval(interval);
    }, [fetchDashboardData]);

    const handleRefresh = () => {
        setRefreshing(true);
        fetchDashboardData();
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-rage-black flex items-center justify-center">
                <div className="text-center relative">
                    <div className="absolute inset-0 bg-rage-orange/20 blur-[100px] rounded-full animate-pulse" />
                    <Shield className="w-16 h-16 text-rage-orange mx-auto mb-6 relative z-10 animate-bounce" />
                    <p className="text-white font-display font-bold text-xl relative z-10 tracking-tight">Initializing rage Secure™</p>
                    <p className="text-rage-gray text-sm mt-2 font-medium">Scanning for active threats...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-rage-black text-white slide-up pb-24 relative overflow-hidden">
            {/* Ambient Background Glows */}
            <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-rage-orange/5 blur-[120px] rounded-full pointer-events-none" />
            <div className="absolute bottom-0 left-0 w-[500px] h-[500px] bg-rage-success/5 blur-[120px] rounded-full pointer-events-none" />

            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 z-50">
                <div className="max-w-6xl mx-auto flex items-center justify-between">
                    <div className="flex items-center gap-4">
                        <button
                            onClick={onBack}
                            className="p-2 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all"
                        >
                            <ArrowLeft className="w-6 h-6 text-white" />
                        </button>
                        <div>
                            <h1 className="text-xl font-display font-bold text-white flex items-center gap-2 tracking-tight">
                                <Shield className="w-6 h-6 text-rage-orange" />
                                Fraud Center
                            </h1>
                        </div>
                    </div>
                    <button
                        onClick={handleRefresh}
                        disabled={refreshing}
                        className="p-2 rounded-xl bg-white/5 border border-white/10 hover:bg-white/10 transition-all flex items-center gap-2 disabled:opacity-50"
                    >
                        <RefreshCw className={`w-5 h-5 text-rage-orange ${refreshing ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            <div className="max-w-6xl mx-auto p-5 space-y-8 relative z-10">
                {/* Error Banner */}
                {error && (
                    <div className="bg-rage-error/10 border border-rage-error/20 rounded-2xl p-4 flex items-center gap-4 shadow-glow-error animate-shake">
                        <AlertTriangle className="w-6 h-6 text-rage-error" />
                        <span className="text-rage-error font-bold text-sm tracking-tight">{error}</span>
                    </div>
                )}

                {/* Stats Grid */}
                <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                    <StatCard
                        icon={<TrendingUp />}
                        label="Risk Score"
                        value={stats.totalScore.toFixed(0)}
                        suffix="/100"
                        color={stats.totalScore <= 30 ? 'success' : stats.totalScore <= 70 ? 'orange' : 'error'}
                    />
                    <StatCard
                        icon={<Ban />}
                        label="Blocked"
                        value={stats.blockedToday}
                        color="error"
                    />
                    <StatCard
                        icon={<Eye />}
                        label="Attacks"
                        value={stats.shadowsTriggered}
                        color="orange"
                    />
                    <StatCard
                        icon={<Clock />}
                        label="Holds"
                        value={stats.timelocksActive}
                        color="orange"
                    />
                    <StatCard
                        icon={<Zap />}
                        label="Limit"
                        value={`₹${(stats.spendRemaining / 1000).toFixed(0)}K`}
                        color="success"
                    />
                </div>

                {/* Main Content Grid */}
                <div className="grid md:grid-cols-2 gap-6">
                    {/* Recent Scores */}
                    <div className="glass-card rounded-2xl p-6 border border-white/5 overflow-hidden relative">
                        <div className="absolute top-0 right-0 w-32 h-32 bg-rage-orange/5 blur-2xl rounded-full" />
                        <h2 className="text-sm font-bold text-white mb-6 flex items-center gap-3 uppercase tracking-[0.2em]">
                            <Activity className="w-4 h-4 text-rage-orange" />
                            Live Risk Monitor
                        </h2>
                        {recentScores.length === 0 ? (
                            <div className="text-center py-12 text-rage-gray/30">
                                <CheckCircle className="w-12 h-12 mx-auto mb-3 opacity-20" />
                                <p className="font-bold text-sm">No recent activity detected.</p>
                                <p className="text-[10px] mt-1 font-medium">All systems normal.</p>
                            </div>
                        ) : (
                            <div className="space-y-3">
                                {recentScores.slice(0, 5).map((score, idx) => (
                                    <div
                                        key={idx}
                                        className="flex items-center justify-between p-4 bg-white/5 border border-white/5 rounded-2xl group hover:bg-white/10 transition-all cursor-pointer"
                                    >
                                        <div className="flex items-center gap-4">
                                            <div className={`w-1 h-8 rounded-full shadow-glow ${score.total_score <= 30 ? 'bg-rage-success' : score.total_score <= 70 ? 'bg-rage-orange' : 'bg-rage-error'}`} />
                                            <div>
                                                <p className="text-xs font-bold text-white truncate max-w-[140px] font-display uppercase tracking-wider">
                                                    ID: {score.transaction_id.substring(score.transaction_id.length - 8)}
                                                </p>
                                                <p className="text-[10px] text-rage-gray font-medium mt-0.5">{score.recommendation?.substring(0, 30)}...</p>
                                            </div>
                                        </div>
                                        <div className="text-right">
                                            <span className={`text-xl font-display font-bold ${score.total_score <= 30 ? 'text-rage-success' : score.total_score <= 70 ? 'text-rage-orange' : 'text-rage-error'}`}>
                                                {score.total_score.toFixed(0)}
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* Federated Network */}
                    <div className="glass-card rounded-2xl p-6 border border-white/5 relative overflow-hidden">
                        <div className="absolute top-0 right-0 w-32 h-32 bg-rage-success/5 blur-2xl rounded-full" />
                        <h2 className="text-sm font-bold text-white mb-6 flex items-center gap-3 uppercase tracking-[0.2em]">
                            <Users className="w-4 h-4 text-rage-success" />
                            SynapseSync™ Network
                        </h2>
                        {networkStats ? (
                            <div className="space-y-6">
                                <div className="flex items-center justify-between p-4 bg-white/5 border border-white/5 rounded-2xl">
                                    <span className="text-xs font-bold text-white tracking-tight uppercase">Network Status</span>
                                    <span className={`flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest ${networkStats.network_status === 'connected' ? 'text-rage-success' : 'text-rage-error'}`}>
                                        <span className="w-2 h-2 rounded-full bg-current animate-pulse shadow-glow" />
                                        {networkStats.network_status}
                                    </span>
                                </div>
                                <div className="grid grid-cols-2 gap-3">
                                    <NetworkNode label="Local Patterns" value={networkStats.local_patterns} color="text-rage-orange" />
                                    <NetworkNode label="Synced Signatures" value={networkStats.received_patterns} color="text-rage-success" />
                                    <NetworkNode label="Secure Nodes" value={networkStats.connected_institutions} color="text-blue-400" />
                                    <NetworkNode label="Propagations" value={networkStats.propagations} color="text-purple-400" />
                                </div>
                            </div>
                        ) : (
                            <div className="text-center py-12 text-rage-gray/30">
                                <Users className="w-12 h-12 mx-auto mb-3 opacity-20" />
                                <p className="font-bold text-sm">Synchronizing network...</p>
                            </div>
                        )}
                    </div>
                </div>

                {/* Protection Features */}
                <div className="glass-card rounded-2xl p-6 border border-white/5">
                    <h2 className="text-xs font-bold text-white mb-6 flex items-center gap-3 uppercase tracking-[0.2em]">
                        <Shield className="w-4 h-4 text-rage-orange" />
                        Core Protection Layers
                    </h2>
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                        <FeatureCard
                            icon={<Eye />}
                            name="Phantom™ Detector"
                            status="active"
                            description="Decoy transactions for MITM detection"
                        />
                        <FeatureCard
                            icon={<Activity />}
                            name="Shadow Verification"
                            status="active"
                            description="Real-time multi-path verification"
                        />
                        <FeatureCard
                            icon={<Lock />}
                            name="IntelliLock™"
                            status="active"
                            description="Dynamic risk-based escrow holds"
                        />
                        <FeatureCard
                            icon={<TrendingUp />}
                            name="8-Factor Analysis"
                            status="active"
                            description="Deep behavior biometric scoring"
                        />
                    </div>
                </div>

                {/* Risk Factor Legend */}
                <div className="glass-card rounded-2xl p-6 border border-white/5">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="p-1.5 bg-rage-orange/10 rounded-lg">
                            <Activity className="w-4 h-4 text-rage-orange" />
                        </div>
                        <h2 className="text-sm font-bold text-white uppercase tracking-widest">Risk Factor Parameters</h2>
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        {[
                            { name: 'Velocity', weight: '20%', desc: 'Frequency limits' },
                            { name: 'Biometrics', weight: '18%', desc: 'Behavioral typing' },
                            { name: 'Geospacial', weight: '15%', desc: 'Travel anomalies' },
                            { name: 'Device Trust', weight: '15%', desc: 'TEE verification' },
                            { name: 'Amount Delta', weight: '12%', desc: 'Spending shifts' },
                            { name: 'Network', weight: '10%', desc: 'IP integrity' },
                            { name: 'Graph Sync', weight: '5%', desc: 'Federated data' },
                            { name: 'Recipient', weight: '5%', desc: 'KYC validation' }
                        ].map((factor, idx) => (
                            <div key={idx} className="p-4 bg-white/5 border border-white/5 rounded-2xl group hover:bg-white/10 transition-all">
                                <div className="flex items-center justify-between mb-2">
                                    <span className="text-[11px] font-bold text-white uppercase tracking-tight">{factor.name}</span>
                                    <span className="text-[10px] text-rage-orange font-bold">{factor.weight}</span>
                                </div>
                                <p className="text-[10px] text-rage-gray leading-tight font-medium opacity-60">{factor.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
};

// ═══════════════════════════════════════════════════════════════════════════════
// SUB-COMPONENTS
// ═══════════════════════════════════════════════════════════════════════════════

const StatCard = ({ icon, label, value, suffix = '', color = 'orange' }) => {
    const colorStyles = {
        orange: 'text-rage-orange bg-rage-orange/5 border-rage-orange/10 shadow-glow-orange',
        success: 'text-rage-success bg-rage-success/5 border-rage-success/10 shadow-glow-success',
        error: 'text-rage-error bg-rage-error/5 border-rage-error/10 shadow-glow-error',
        blue: 'text-blue-400 bg-blue-400/5 border-blue-400/10'
    };

    return (
        <div className={`glass-card rounded-2xl p-4 border ${colorStyles[color]} group hover:bg-white/5 transition-all`}>
            <div className="flex items-center gap-2 mb-3">
                {React.cloneElement(icon, { className: 'w-3.5 h-3.5' })}
                <span className="text-[10px] font-bold uppercase tracking-widest text-rage-gray/70 group-hover:text-white transition-colors">{label}</span>
            </div>
            <div className={`text-2xl font-display font-bold flex items-baseline gap-1`}>
                {value}<span className="text-xs font-medium opacity-50">{suffix}</span>
            </div>
        </div>
    );
};

const NetworkNode = ({ label, value, color }) => (
    <div className="p-4 bg-white/5 border border-white/5 rounded-2xl text-center group hover:bg-white/10 transition-all">
        <p className={`text-2xl font-display font-bold mb-1 ${color}`}>{value}</p>
        <p className="text-[10px] font-bold text-rage-gray uppercase tracking-tighter group-hover:text-white transition-colors">{label}</p>
    </div>
);

const FeatureCard = ({ icon, name, status, description }) => {
    return (
        <div className="p-5 bg-white/5 border border-white/5 rounded-2xl group hover:border-rage-orange/30 transition-all">
            <div className="flex items-center gap-4 mb-4">
                <div className="p-2 bg-rage-orange/10 rounded-xl group-hover:scale-110 transition-transform">
                    {React.cloneElement(icon, { className: 'w-5 h-5 text-rage-orange' })}
                </div>
                <div className="flex-1">
                    <span className="block text-sm font-bold text-white tracking-tight leading-none">{name}</span>
                    <div className="flex items-center gap-2 mt-2">
                        <span className={`w-1.5 h-1.5 rounded-full ${status === 'active' ? 'bg-rage-success shadow-glow' : 'bg-gray-500'} animate-pulse`} />
                        <span className={`text-[10px] font-bold uppercase tracking-widest ${status === 'active' ? 'text-rage-success' : 'text-gray-400'}`}>
                            {status === 'active' ? 'Secured' : 'Offline'}
                        </span>
                    </div>
                </div>
            </div>
            <p className="text-[11px] text-rage-gray leading-relaxed font-medium opacity-60 group-hover:opacity-100 transition-opacity">{description}</p>
        </div>
    );
};

export default FraudDashboard;