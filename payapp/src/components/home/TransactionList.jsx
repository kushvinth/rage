import React from 'react';
import { Filter, ChevronRight, Package } from 'lucide-react';
import Avatar from '../shared/Avatar';
import StatusBadge from '../shared/StatusBadge';
import { formatCurrency } from '../../utils/formatCurrency';

/**
 * TransactionList component - Shows transaction history
 * @param {array} transactions - List of transactions
 * @param {function} onTransactionClick - Transaction click handler
 */
const TransactionList = ({ transactions = [], onTransactionClick }) => {
    // Format date and time
    const formatDateTime = (timestamp) => {
        const date = new Date(timestamp);
        const today = new Date();
        const yesterday = new Date(today);
        yesterday.setDate(yesterday.getDate() - 1);

        let dateStr;
        if (date.toDateString() === today.toDateString()) {
            dateStr = 'Today';
        } else if (date.toDateString() === yesterday.toDateString()) {
            dateStr = 'Yesterday';
        } else {
            dateStr = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        }

        const timeStr = date.toLocaleTimeString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
        });

        return `${dateStr} • ${timeStr}`;
    };

    if (transactions.length === 0) {
        return (
            <div className="py-20 px-4 text-center">
                <div className="w-20 h-20 bg-rage-surface/50 rounded-full flex items-center justify-center mx-auto mb-6 border border-white/5 shadow-soft">
                    <Package className="w-8 h-8 text-rage-gray/30" />
                </div>
                <p className="text-white font-bold text-lg">No transactions yet</p>
                <p className="text-rage-gray text-sm mt-2 max-w-[200px] mx-auto leading-relaxed">Your secure financial journey starts here.</p>
            </div>
        );
    }

    return (
        <div className="pb-24">
            {/* Section Header */}
            <div className="flex items-center justify-between px-5 py-4">
                <div className="flex items-center gap-2.5">
                    <h2 className="text-[20px] font-display font-semibold text-white tracking-tight">Recent Activity</h2>
                    <span className="bg-rage-orange/10 text-rage-orange text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-widest shadow-[0_0_8px_rgba(255,107,53,0.1)]">Live</span>
                </div>
                <button className="p-2.5 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 active:scale-95 transition-all">
                    <Filter size={18} strokeWidth={2} className="text-white/40" />
                </button>
            </div>

            {/* Transactions */}
            <div className="space-y-1 px-3">
                {transactions.map((transaction) => (
                    <button
                        key={transaction.id}
                        onClick={() => onTransactionClick?.(transaction)}
                        className="w-full flex items-center gap-4 px-4 py-4 rounded-2xl hover:bg-white/5 active:scale-[0.99] transition-all duration-200 touch-manipulation text-left group"
                    >
                        {/* Avatar */}
                        <div className="relative">
                            <Avatar
                                name={transaction.contactName}
                                avatar={null}
                                size="sm"
                                className="ring-1 ring-white/10 group-hover:ring-rage-orange/30 transition-all"
                            />
                            {transaction.type === 'received' && (
                                <div className="absolute -bottom-1 -right-1 w-3.5 h-3.5 bg-rage-success rounded-full border-2 border-rage-black flex items-center justify-center">
                                    <ChevronRight size={10} strokeWidth={3} className="text-white rotate-90" />
                                </div>
                            )}
                        </div>

                        {/* Details */}
                        <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2 mb-0.5">
                                <p className="text-[15px] font-sans font-medium text-white truncate">
                                    {transaction.contactName}
                                </p>
                                <StatusBadge status={transaction.status} className="scale-[0.85] origin-left" />
                            </div>
                            <div className="flex items-center gap-1.5 opacity-60">
                                <p className="text-[13px] font-sans font-normal text-white">
                                    {transaction.type === 'received' ? 'Received' : 'Paid'}
                                </p>
                                <span className="text-white/20 text-[10px]">•</span>
                                <p className="text-[13px] font-sans font-normal text-white">
                                    {formatDateTime(transaction.timestamp)}
                                </p>
                            </div>
                        </div>

                        {/* Amount & Arrow */}
                        <div className="flex flex-col items-end gap-1">
                            <p
                                className={`text-[16px] font-mono font-semibold ${transaction.type === 'received'
                                    ? 'text-rage-success'
                                    : 'text-white'
                                    }`}
                            >
                                {transaction.type === 'received' ? '+' : ''}{formatCurrency(transaction.amount)}
                            </p>
                            <ChevronRight size={16} strokeWidth={2} className="text-white/10 group-hover:text-rage-orange transition-colors" />
                        </div>
                    </button>
                ))}
            </div>
        </div>
    );
};

export default TransactionList;