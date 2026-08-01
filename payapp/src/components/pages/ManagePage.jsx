import React from 'react';
import { ArrowLeft, CreditCard, Shield, HelpCircle, Settings, Bell, QrCode, LogOut, Activity, ChevronRight } from 'lucide-react';
import Avatar from '../shared/Avatar';

/**
 * ManagePage component - Account management and settings
 * @param {object} user - User data
 * @param {function} onBack - Back button handler
 * @param {function} onShowQR - Show QR generator
 * @param {function} onLogout - Logout handler
 * @param {function} onFraudDashboard - Open fraud dashboard
 */
const ManagePage = ({ user, onBack, onShowQR, onLogout, onFraudDashboard }) => {
    const menuItems = [
        {
            icon: QrCode,
            title: 'My QR Code',
            description: 'Receive payments instantly',
            action: onShowQR,
            color: 'text-rage-orange',
            bgColor: 'bg-rage-orange/10'
        },
        {
            icon: CreditCard,
            title: 'Payment Methods',
            description: 'UPI IDs and bank accounts',
            action: () => alert('Payment Methods - Coming Soon!'),
            color: 'text-rage-success',
            bgColor: 'bg-rage-success/10'
        },
        {
            icon: Shield,
            title: 'Privacy & Security',
            description: 'Your data, your control',
            action: () => alert('Privacy & Security - Coming Soon!'),
            color: 'text-blue-400',
            bgColor: 'bg-blue-400/10'
        },
        {
            icon: Bell,
            title: 'Notifications',
            description: 'Alerts and preferences',
            action: () => alert('Notifications - Coming Soon!'),
            color: 'text-purple-400',
            bgColor: 'bg-purple-400/10'
        },
        {
            icon: Settings,
            title: 'Settings',
            description: 'App preferences',
            action: () => alert('Settings - Coming Soon!'),
            color: 'text-gray-400',
            bgColor: 'bg-gray-400/10'
        },
        {
            icon: HelpCircle,
            title: 'Help & Support',
            description: 'FAQs and live chat',
            action: () => alert('Help & Support - Coming Soon!'),
            color: 'text-cyan-400',
            bgColor: 'bg-cyan-400/10'
        }
    ];

    return (
        <div className="min-h-screen bg-rage-black slide-up pb-24">
            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 flex items-center z-50">
                <button
                    onClick={onBack}
                    className="p-2.5 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all"
                    aria-label="Go back"
                >
                    <ArrowLeft size={22} strokeWidth={2} className="text-white" />
                </button>
                <h2 className="text-[20px] font-display font-semibold text-white ml-3 tracking-tight">
                    Manage Account
                </h2>
            </div>

            {/* Profile Section */}
            <div className="p-8 flex flex-col items-center text-center">
                <div className="relative mb-5">
                    <Avatar name={user?.name} avatar={user?.avatar} size="lg" className="ring-4 ring-white/5 scale-110" />
                    <div className="absolute bottom-1 right-1 w-6 h-6 bg-rage-success rounded-full border-4 border-rage-black flex items-center justify-center">
                        <Shield size={12} strokeWidth={2.5} className="text-white" />
                    </div>
                </div>
                <h2 className="text-[32px] font-display font-bold text-white mb-2 tracking-tight leading-tight">{user?.name || 'Your Name'}</h2>
                <div className="bg-white/5 px-4 py-1.5 rounded-full border border-white/10">
                    <p className="text-[12px] font-mono font-bold text-rage-orange tracking-widest uppercase">{user?.upi || 'rage@pay'}</p>
                </div>
            </div>

            {/* Fraud Dashboard - Special Feature */}
            {onFraudDashboard && (
                <div className="px-5 mb-8">
                    <button
                        onClick={onFraudDashboard}
                        className="w-full bg-orange-gradient rounded-2xl p-5 flex items-center gap-4 shadow-glow hover:scale-[1.02] active:scale-[0.98] transition-all relative overflow-hidden group"
                    >
                        <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full -mr-16 -mt-16 blur-2xl group-hover:scale-150 transition-transform duration-700" />
                        <div className="w-12 h-12 rounded-xl bg-white/20 backdrop-blur-md flex items-center justify-center flex-shrink-0 border border-white/10">
                            <Activity size={22} strokeWidth={2} className="text-white animate-pulse" />
                        </div>
                        <div className="flex-1 text-left relative z-10">
                            <h3 className="font-semibold text-white text-[18px] mb-0.5 font-sans tracking-tight">Fraud Center</h3>
                            <p className="text-[13px] text-white/70 font-sans font-normal">Next-gen AI protection active</p>
                        </div>
                        <ChevronRight size={18} strokeWidth={2} className="text-white/50 group-hover:text-white transition-colors" />
                    </button>
                </div>
            )}

            {/* Menu Items */}
            <div className="px-5 space-y-3">
                <div className="text-[11px] uppercase font-bold text-white/30 tracking-[0.2em] mb-4 ml-1 font-sans">Account & Safety</div>

                {menuItems.map((item, index) => {
                    const Icon = item.icon;
                    return (
                        <button
                            key={index}
                            onClick={item.action}
                            className="w-full glass-card p-4 flex items-center gap-4 rounded-2xl hover:bg-white/5 transition-all duration-300 text-left group"
                        >
                            <div className={`w-11 h-11 rounded-xl ${item.bgColor} flex items-center justify-center flex-shrink-0 transition-transform group-hover:scale-105`}>
                                <Icon size={22} strokeWidth={2} className={`${item.color}`} />
                            </div>
                            <div className="flex-1">
                                <h3 className="font-semibold text-white text-[15px] mb-0.5 tracking-tight font-sans">{item.title}</h3>
                                <p className="text-[13px] text-white/40 font-normal font-sans">{item.description}</p>
                            </div>
                            <ChevronRight size={16} strokeWidth={2} className="text-white/10 group-hover:text-rage-orange group-hover:translate-x-1 transition-all" />
                        </button>
                    );
                })}

                {/* Logout Button */}
                <div className="pt-4">
                    <button
                        onClick={onLogout}
                        className="w-full bg-rage-error/5 border border-rage-error/10 hover:bg-rage-error/10 rounded-2xl p-4 flex items-center gap-4 transition-all duration-300 group"
                    >
                        <div className="w-11 h-11 rounded-xl bg-rage-error/10 flex items-center justify-center flex-shrink-0">
                            <LogOut size={22} strokeWidth={2} className="text-rage-error" />
                        </div>
                        <div className="flex-1 text-left">
                            <h3 className="font-semibold text-rage-error text-[15px] tracking-tight font-sans">Sign Out</h3>
                            <p className="text-[13px] text-rage-error/50 font-normal font-sans">Safe exit from rage</p>
                        </div>
                    </button>
                </div>
            </div>

            {/* App Version */}
            <div className="p-8 pb-12 text-center">
                <p className="text-[10px] uppercase font-bold text-white/20 tracking-[0.3em] font-sans">
                    rage v2.4.0 • Enterprise SDK
                </p>
            </div>
        </div>
    );
};

export default ManagePage;
