import React from 'react';
import { Smartphone, AtSign, Building2, RefreshCw } from 'lucide-react';

/**
 * QuickActions component - Quick action buttons
 * @param {function} onActionClick - Action click handler
 */
const QuickActions = ({ onActionClick }) => {
    const actions = [
        {
            id: 'mobile',
            label: 'Mobile',
            icon: Smartphone
        },
        {
            id: 'upi',
            label: 'UPI ID',
            icon: AtSign
        },
        {
            id: 'bank',
            label: 'Bank',
            icon: Building2
        },
        {
            id: 'self',
            label: 'Self',
            icon: RefreshCw
        }
    ];

    return (
        <div className="px-4 py-8">
            <div className="grid grid-cols-4 gap-4">
                {actions.map((action) => {
                    const Icon = action.icon;

                    return (
                        <button
                            key={action.id}
                            onClick={() => onActionClick?.(action.id)}
                            className="flex flex-col items-center gap-2 touch-manipulation group"
                        >
                            <div className="w-[44px] h-[44px] glass-button rounded-[14px] flex items-center justify-center border border-white/5 group-hover:border-rage-orange/40 group-active:scale-95 transition-all duration-300 shadow-soft group-hover:shadow-glow/20">
                                <Icon size={20} strokeWidth={2} className="text-white/60 group-hover:text-rage-orange transition-colors" />
                            </div>
                            <span className="text-[13px] font-sans font-medium text-center text-white/40 group-hover:text-white transition-colors tracking-tight">
                                {action.label}
                            </span>
                        </button>
                    );
                })}
            </div>
        </div>
    );
};

export default QuickActions;