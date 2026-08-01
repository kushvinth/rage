import React from 'react';
import { formatCurrency } from '../../utils/formatCurrency';
import SuccessAnimation from './SuccessAnimation';
import Button from '../shared/Button';
import { Share2 } from 'lucide-react';

/**
 * TransactionReceipt component - Success screen with transaction details
 * @param {object} transaction - Transaction data
 * @param {function} onDone - Done button handler
 */
const TransactionReceipt = ({ transaction, onDone }) => {
    const formatDateTime = (timestamp) => {
        const date = new Date(timestamp);
        return date.toLocaleString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
        });
    };

    return (
        <div className="min-h-screen bg-rage-black flex flex-col items-center justify-center p-6 slide-up selection:bg-rage-success/20">
            <div className="max-w-md w-full text-center">
                {/* Animated Checkmark */}
                <div className="flex justify-center mb-8">
                    <SuccessAnimation />
                </div>

                {/* Success Message */}
                <h1 className="text-[24px] font-sans font-bold text-white mb-2 tracking-tight">
                    Payment Successful
                </h1>
                <p className="text-white/40 text-[14px] font-sans mb-8">
                    Sent to {transaction.recipient.name}
                </p>

                {/* Amount */}
                <div className="mb-10">
                    <p className="text-5xl font-mono font-black text-white tracking-tighter">
                        <span className="text-rage-success mr-1">₹</span>
                        {transaction.amount.toLocaleString('en-IN')}
                    </p>
                </div>

                {/* Transaction Details Card */}
                <div className="glass-card border-white/5 p-6 mb-10 text-left relative overflow-hidden group">
                    <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                        <Share2 size={40} className="text-white" />
                    </div>

                    <div className="space-y-5 relative z-10">
                        <div className="flex justify-between items-start">
                            <div>
                                <p className="text-[11px] text-white/20 uppercase tracking-[0.2em] font-bold mb-1.5">Recipient</p>
                                <p className="text-[16px] font-sans font-semibold text-white">
                                    {transaction.recipient.name}
                                </p>
                                <p className="text-[13px] font-sans font-normal text-white/40">
                                    {transaction.recipient.upi}
                                </p>
                            </div>
                        </div>

                        {transaction.note && (
                            <div className="pt-4 border-t border-white/5">
                                <p className="text-[11px] text-white/20 uppercase tracking-[0.2em] font-bold mb-1.5">Note</p>
                                <p className="text-[15px] font-sans font-medium text-white/70 italic">"{transaction.note}"</p>
                            </div>
                        )}

                        <div className="pt-4 border-t border-white/5 grid grid-cols-2 gap-4">
                            <div>
                                <p className="text-[11px] text-white/20 uppercase tracking-[0.2em] font-bold mb-1.5">UPI Ref</p>
                                <p className="text-[13px] font-mono font-medium text-white/60">
                                    {transaction.upiRef}
                                </p>
                            </div>
                            <div>
                                <p className="text-[11px] text-white/20 uppercase tracking-[0.2em] font-bold mb-1.5">Date & Time</p>
                                <p className="text-[13px] font-sans font-medium text-white/60">
                                    {formatDateTime(transaction.timestamp)}
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Action Buttons */}
                <div className="flex flex-col gap-4">
                    <Button
                        variant="primary"
                        size="lg"
                        onClick={onDone}
                        className="w-full text-[16px] h-14 font-semibold shadow-[0_8px_32px_rgba(255,107,53,0.3)] bg-orange-gradient"
                    >
                        Done
                    </Button>

                    <button
                        onClick={() => alert('Share feature coming soon!')}
                        className="flex items-center justify-center gap-2 py-3 text-white/40 hover:text-white transition-colors text-[14px] font-sans font-semibold"
                    >
                        <Share2 size={18} />
                        Share Receipt
                    </button>
                </div>
            </div>
        </div>
    );
};

export default TransactionReceipt;