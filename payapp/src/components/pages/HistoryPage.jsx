import React from 'react';
import { ArrowLeft, ArrowUpRight, ArrowDownLeft, Filter, Calendar } from 'lucide-react';
import { formatCurrency } from '../../utils/formatCurrency';

/**
 * HistoryPage component - Full transaction history
 */
const HistoryPage = ({ transactions = [], onBack, onTransactionClick }) => {
    // Group transactions by date
    const groupedTransactions = transactions.reduce((groups, tx) => {
        const date = new Date(tx.timestamp).toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'long',
            year: 'numeric'
        });
        if (!groups[date]) {
            groups[date] = [];
        }
        groups[date].push(tx);
        return groups;
    }, {});

    return (
        <div className="min-h-screen bg-rage-black flex flex-col slide-up pb-24 text-sm">
            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 flex items-center justify-between z-50">
                <div className="flex items-center">
                    <button
                        onClick={onBack}
                        className="p-2.5 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all"
                    >
                        <ArrowLeft size={22} strokeWidth={2} className="text-white" />
                    </button>
                    <h2 className="text-[20px] font-display font-semibold text-white ml-3 tracking-tight">
                        History
                    </h2>
                </div>
                <button className="p-2.5 rounded-xl bg-white/5 border border-white/10 hover:bg-white/10 transition-colors">
                    <Filter size={18} strokeWidth={2} className="text-white/40" />
                </button>
            </div>

            {/* Transactions List */}
            <div className="flex-1 p-5 space-y-8">
                {transactions.length > 0 ? (
                    Object.entries(groupedTransactions).map(([date, txs]) => (
                        <div key={date} className="relative">
                            {/* Date Header */}
                            <div className="sticky top-[73px] z-40 bg-rage-black py-2 mb-5 bg-opacity-95">
                                <div className="flex items-center gap-3">
                                    <span className="text-[14px] font-sans font-medium text-rage-orange tracking-tight">{date}</span>
                                    <div className="h-px flex-1 bg-white/5" />
                                </div>
                            </div>

                            {/* Transactions */}
                            <div className="space-y-4">
                                {txs.map((tx) => (
                                    <button
                                        key={tx.id}
                                        onClick={() => onTransactionClick?.(tx)}
                                        className="w-full glass-card p-4 rounded-[22px] flex items-center gap-4 hover:bg-white/5 transition-all duration-300 text-left group border border-white/5"
                                    >
                                        <div className={`w-11 h-11 rounded-xl flex items-center justify-center border ${tx.type === 'sent'
                                            ? 'bg-rage-error/5 border-rage-error/10'
                                            : 'bg-rage-success/5 border-rage-success/10'
                                            }`}>
                                            {tx.type === 'sent' ? (
                                                <ArrowUpRight size={20} strokeWidth={2} className="text-rage-error" />
                                            ) : (
                                                <ArrowDownLeft size={20} strokeWidth={2} className="text-rage-success" />
                                            )}
                                        </div>
                                        <div className="flex-1 min-w-0">
                                            <p className="text-[15px] font-sans font-semibold text-white truncate">
                                                {tx.contactName || tx.upi}
                                            </p>
                                            <div className="flex items-center gap-2 mt-0.5 opacity-60">
                                                <p className="text-[13px] font-sans font-normal text-white">
                                                    {tx.type === 'sent' ? 'Sent' : 'Received'}
                                                </p>
                                                <span className="text-white/20">•</span>
                                                <p className="text-[13px] font-sans font-normal text-white">
                                                    {new Date(tx.timestamp).toLocaleTimeString('en-IN', {
                                                        hour: '2-digit',
                                                        minute: '2-digit'
                                                    })}
                                                </p>
                                            </div>
                                            {tx.note && (
                                                <p className="text-[13px] text-white/40 mt-2 font-sans italic opacity-80">
                                                    "{tx.note}"
                                                </p>
                                            )}
                                        </div>
                                        <div className="text-right">
                                            <p className={`text-[16px] font-mono font-semibold ${tx.type === 'sent' ? 'text-white' : 'text-rage-success'
                                                }`}>
                                                {tx.type === 'sent' ? '-' : '+'}{formatCurrency(tx.amount)}
                                            </p>
                                            <StatusBadge status={tx.status} className="mt-1 scale-[0.8] origin-right" />
                                        </div>
                                    </button>
                                ))}
                            </div>
                        </div>
                    ))
                ) : (
                    <div className="flex flex-col items-center justify-center py-24 px-10 text-center">
                        <div className="w-24 h-24 bg-rage-surface/50 rounded-full flex items-center justify-center mb-6 border border-white/5 shadow-soft">
                            <Calendar className="w-10 h-10 text-rage-gray/20" />
                        </div>
                        <h3 className="text-white font-bold text-xl mb-2">No Transactions</h3>
                        <p className="text-rage-gray text-sm leading-relaxed">
                            Your secure financial history will automatically appear here once you start using rage.
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default HistoryPage;