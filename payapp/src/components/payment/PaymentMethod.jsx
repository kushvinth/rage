import React from 'react';
import { Building2, ChevronDown } from 'lucide-react';

/**
 * PaymentMethod component - Shows selected UPI ID
 * @param {string} upi - UPI ID
 * @param {string} bank - Bank name
 */
const PaymentMethod = ({ upi, bank }) => {
    return (
        <div className="flex items-center justify-center gap-2 text-[13px] font-sans font-medium text-white/40">
            <span>Paying from</span>
            <div className="flex items-center gap-1.5 px-3.5 py-2 bg-white/5 border border-white/10 rounded-full">
                <Building2 size={16} strokeWidth={2} className="text-rage-orange" />
                <span className="text-white font-semibold">{upi}</span>
                <ChevronDown size={14} className="text-white/20" />
            </div>
        </div>
    );
};

export default PaymentMethod;