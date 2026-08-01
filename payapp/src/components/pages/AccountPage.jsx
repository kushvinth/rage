import React from 'react';
import { ArrowLeft, Wallet, Plus, ArrowUpRight, ArrowDownLeft, Building2, Copy, CheckCircle } from 'lucide-react';
import Button from '../shared/Button';
import { formatCurrency } from '../../utils/formatCurrency';

/**
 * AccountPage component - Wallet details when BalanceCard is clicked
 */
const AccountPage = ({ user, transactions = [], onBack, onAddMoney, onWithdraw }) => {
    const [copied, setCopied] = React.useState(false);

    const copyUPI = () => {
        navigator.clipboard.writeText(user?.upi || '');
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    // Last 5 transactions
    const recentTransactions = transactions.slice(0, 5);

    return (
        <div className="min-h-screen bg-rage-black flex flex-col slide-up selection:bg-rage-orange/30">
            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl p-4 flex items-center z-50">
                <button
                    onClick={onBack}
                    className="p-2.5 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all"
                >
                    <ArrowLeft size={22} strokeWidth={2} className="text-white" />
                </button>
                <h2 className="text-[20px] font-display font-semibold text-white ml-3 tracking-tight">
                    rage Wallet
                </h2>
            </div>

            {/* Wallet Info Section */}
            <div className="px-6 pt-6 pb-2">
                <div className="flex items-center gap-5 mb-8">
                    <div className="w-16 h-16 bg-white/5 rounded-full flex items-center justify-center border border-white/10 shadow-glow">
                        <Wallet size={24} strokeWidth={2} className="text-white" />
                    </div>
                    <div>
                        <p className="text-white/40 text-[13px] font-sans font-medium uppercase tracking-[0.1em] mb-1">Available Balance</p>
                        <p className="text-white text-[44px] font-mono font-semibold tracking-tight leading-none">{formatCurrency(user?.balance || 0)}</p>
                    </div>
                </div>

                {/* UPI ID Copy Bar */}
                <button
                    onClick={copyUPI}
                    className="flex items-center gap-3 bg-white/5 border border-white/5 rounded-2xl px-5 py-4 w-full hover:bg-white/10 active:scale-[0.99] transition-all group"
                >
                    <span className="text-white/80 font-mono text-[14px] flex-1 text-left">{user?.upi}</span>
                    {copied ? (
                        <CheckCircle size={18} strokeWidth={2} className="text-rage-success" />
                    ) : (
                        <Copy size={18} strokeWidth={2} className="text-white/20 group-hover:text-white transition-colors" />
                    )}
                </button>
            </div>

            {/* Primary Action Card (Add/Withdraw) */}
            <div className="p-4 mt-4">
                <div className="bg-white rounded-[32px] p-6 flex items-center justify-around shadow-2xl relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-rage-orange/5 to-transparent pointer-events-none" />

                    <button
                        onClick={onAddMoney}
                        className="flex flex-col items-center gap-2.5 p-2 rounded-2xl hover:bg-gray-50 transition-colors relative z-10"
                    >
                        <div className="w-12 h-12 bg-[#F0FFF4] rounded-full flex items-center justify-center border border-green-100">
                            <Plus size={22} strokeWidth={2.5} className="text-[#00875A]" />
                        </div>
                        <span className="text-[12px] font-sans font-bold text-black uppercase tracking-widest">Add Money</span>
                    </button>

                    <div className="h-10 w-[1px] bg-gray-100" />

                    <button
                        onClick={onWithdraw}
                        className="flex flex-col items-center gap-2.5 p-2 rounded-2xl hover:bg-gray-50 transition-colors relative z-10"
                    >
                        <div className="w-12 h-12 bg-[#F0F7FF] rounded-full flex items-center justify-center border border-blue-100">
                            <Building2 size={22} strokeWidth={2.5} className="text-[#0065FF]" />
                        </div>
                        <span className="text-[12px] font-sans font-bold text-black uppercase tracking-widest">Withdraw</span>
                    </button>
                </div>
            </div>

            {/* Recent Activity Section */}
            <div className="p-4 flex-1 mt-2">
                <h3 className="text-[20px] font-display font-semibold text-white/90 tracking-tight mb-4 ml-2">
                    Recent Activity
                </h3>

                {recentTransactions.length > 0 ? (
                    <div className="bg-white rounded-[28px] overflow-hidden shadow-lg border border-gray-50 divide-y divide-gray-50">
                        {recentTransactions.map((tx) => (
                            <div key={tx.id} className="p-5 flex items-center gap-4 hover:bg-gray-50/50 transition-colors">
                                <div className={`w-11 h-11 rounded-xl flex items-center justify-center ${tx.type === 'sent' ? 'bg-red-50' : 'bg-green-50'
                                    }`}>
                                    {tx.type === 'sent' ? (
                                        <ArrowUpRight size={20} strokeWidth={2} className="text-red-500" />
                                    ) : (
                                        <ArrowDownLeft size={20} strokeWidth={2} className="text-green-500" />
                                    )}
                                </div>
                                <div className="flex-1">
                                    <p className="text-[15px] font-sans font-semibold text-black leading-tight mb-0.5">
                                        {tx.contactName || tx.upi}
                                    </p>
                                    <p className="text-[13px] font-sans font-normal text-gray-400">
                                        {new Date(tx.timestamp).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}
                                    </p>
                                </div>
                                <p className={`text-[16px] font-mono font-semibold ${tx.type === 'sent' ? 'text-black' : 'text-[#00875A]'
                                    }`}>
                                    {tx.type === 'sent' ? '-' : '+'}₹{tx.amount.toLocaleString()}
                                </p>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="bg-white rounded-[28px] p-12 text-center border border-gray-50">
                        <Wallet size={32} strokeWidth={1.5} className="text-gray-200 mx-auto mb-4" />
                        <p className="text-[13px] font-sans font-bold text-gray-400 uppercase tracking-widest">No activity found</p>
                    </div>
                )}
            </div>

            {/* Footer */}
            <div className="p-8 text-center opacity-20">
                <p className="text-[10px] font-sans font-bold text-white uppercase tracking-[0.4em]">
                    rage Secure Transfer Protocol
                </p>
            </div>
        </div>
    );
};

export default AccountPage;