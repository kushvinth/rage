import React, { useState, useEffect, useRef } from 'react';
import { formatCurrency, parseCurrency } from '../../utils/formatCurrency';
import RecipientHeader from './RecipientHeader';
import PaymentMethod from './PaymentMethod';
import PayButton from './PayButton';

/**
 * PaymentInput component - Amount entry screen
 * @param {object} recipient - Selected recipient
 * @param {function} onBack - Back button handler
 * @param {function} onPayment - Payment submission handler
 * @param {boolean} loading - Payment processing state
 */
const PaymentInput = ({ recipient, onBack, onPayment, loading = false }) => {
    const [amount, setAmount] = useState('');
    const [note, setNote] = useState('');
    const inputRef = useRef(null);

    // Auto-focus on mount
    useEffect(() => {
        inputRef.current?.focus();
    }, []);

    const handleAmountChange = (e) => {
        const value = e.target.value.replace(/[^0-9]/g, '');

        // Limit to 6 digits (999,999)
        if (value.length <= 6) {
            setAmount(value);
        }
    };

    const displayAmount = amount ? formatCurrency(parseInt(amount), false) : '';

    const handlePay = () => {
        const numericAmount = parseInt(amount);

        if (!numericAmount || numericAmount === 0) {
            alert('Please enter a valid amount');
            return;
        }

        onPayment?.({
            amount: numericAmount,
            note,
            recipient
        });
    };

    const isValidAmount = amount && parseInt(amount) > 0;

    return (
        <div className="min-h-screen bg-rage-black flex flex-col slide-up selection:bg-rage-orange/30">
            {/* Header */}
            <RecipientHeader recipient={recipient} onBack={onBack} />

            {/* Main Content */}
            <div className="flex-1 flex flex-col items-center justify-center px-6 -mt-16">
                {/* Amount Input */}
                <div className="w-full max-w-md mb-10">
                    <div className="flex items-center justify-center">
                        <span className="text-5xl md:text-6xl font-mono font-semibold text-rage-orange mr-2">
                            ₹
                        </span>
                        <input
                            ref={inputRef}
                            type="text"
                            inputMode="numeric"
                            value={displayAmount}
                            onChange={handleAmountChange}
                            placeholder="0"
                            className="text-5xl md:text-6xl font-sans font-bold text-white bg-transparent outline-none w-full text-center placeholder-white/10"
                            style={{
                                caretColor: '#FF6B35'
                            }}
                        />
                    </div>
                    <div className="h-[2px] bg-gradient-to-r from-transparent via-rage-orange/30 to-transparent mx-auto mt-6" style={{ width: '60%' }}></div>
                </div>

                {/* Note Input */}
                <div className="w-full max-w-md mb-8">
                    <input
                        type="text"
                        value={note}
                        onChange={(e) => setNote(e.target.value)}
                        placeholder="Add a note (optional)"
                        maxLength={50}
                        className="w-full text-center text-[15px] font-sans font-medium text-white/60 placeholder-white/20 bg-transparent outline-none focus:text-white transition-colors"
                    />
                </div>

                {/* Payment Method */}
                <div className="w-full max-w-md">
                    <PaymentMethod upi="verified@rage" bank="rage Secure Node" />
                </div>
            </div>

            {/* Pay Button */}
            <div className="p-6 pb-10 bg-rage-black/80 backdrop-blur-xl border-t border-white/5">
                <PayButton
                    amount={parseInt(amount) || 0}
                    disabled={!isValidAmount}
                    loading={loading}
                    onClick={handlePay}
                />
            </div>
        </div>
    );
};

export default PaymentInput;