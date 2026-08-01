import React from 'react';
import { Wallet, ChevronRight } from 'lucide-react';
import { formatCurrency } from '../../utils/formatCurrency';

/**
 * BalanceCard component - Shows wallet balance with gradient
 * Now clickable to show account details
 */
const BalanceCard = ({ balance = 0, onClick }) => {
    return (
        <div className="mx-4 mt-6 mb-8">
            <button
                onClick={onClick}
                className="w-full relative glass-card rounded-2xl p-6 overflow-hidden transition-all duration-300 active:scale-[0.98] text-left group hover:bg-white/5"
            >
                {/* Accent Line */}
                <div className="absolute left-0 top-0 bottom-0 w-1 bg-orange-gradient" />

                {/* Glow Effect */}
                <div className="absolute -right-10 -top-10 w-32 h-32 bg-rage-orange/10 rounded-full blur-3xl pointer-events-none group-hover:bg-rage-orange/20 transition-all duration-500" />
                <div className="absolute -left-10 -bottom-10 w-32 h-32 bg-rage-orange/5 rounded-full blur-3xl pointer-events-none group-hover:bg-rage-orange/10 transition-all duration-500" />

                {/* Content */}
                <div className="relative z-10">
                    <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                            <div className="p-2 bg-rage-orange/10 rounded-lg">
                                <Wallet size={16} strokeWidth={2} className="text-rage-orange" />
                            </div>
                            <span className="text-white/50 text-[13px] font-sans font-medium uppercase tracking-[0.1em]">Current Balance</span>
                        </div>
                        <ChevronRight size={18} strokeWidth={2} className="text-white/20 group-hover:text-rage-orange group-hover:translate-x-1 transition-all" />
                    </div>

                    <div className="mb-4">
                        <h2 className="text-white text-[44px] font-mono font-semibold tracking-tight">
                            {formatCurrency(balance)}
                        </h2>
                    </div>

                    <div className="flex items-center gap-2.5">
                        <div className="h-1.5 w-1.5 rounded-full bg-rage-success shadow-[0_0_8px_rgba(46,204,113,0.5)]" />
                        <span className="text-white/40 text-[13px] font-sans font-medium">Verified by rage Secure™</span>
                    </div>
                </div>
            </button>
        </div>
    );
};

export default BalanceCard;