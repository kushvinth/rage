import React, { useState, useRef, useEffect } from 'react';
import { Lock } from 'lucide-react';

/**
 * PINEntry component - Enter 4-digit PIN
 * @param {function} onSubmit - PIN submit handler
 * @param {function} onCancel - Cancel handler
 * @param {string} error - Error message
 */
const PINEntry = ({ onSubmit, onCancel, error }) => {
    const [pin, setPin] = useState(['', '', '', '']);
    const inputRefs = [useRef(), useRef(), useRef(), useRef()];

    useEffect(() => {
        inputRefs[0].current?.focus();
    }, []);

    const handleChange = (index, value) => {
        // Only allow numbers
        if (value && !/^\d$/.test(value)) return;

        const newPin = [...pin];
        newPin[index] = value;
        setPin(newPin);

        // Auto-focus next input
        if (value && index < 3) {
            inputRefs[index + 1].current?.focus();
        }

        // Auto-submit when all 4 digits entered
        if (index === 3 && value) {
            const fullPin = newPin.join('');
            setTimeout(() => onSubmit?.(fullPin), 100);
        }
    };

    const handleKeyDown = (index, e) => {
        // Handle backspace
        if (e.key === 'Backspace' && !pin[index] && index > 0) {
            inputRefs[index - 1].current?.focus();
        }
    };

    const handlePaste = (e) => {
        e.preventDefault();
        const pasteData = e.clipboardData.getData('text').slice(0, 4);
        if (/^\d+$/.test(pasteData)) {
            const newPin = pasteData.split('');
            while (newPin.length < 4) newPin.push('');
            setPin(newPin);

            if (pasteData.length === 4) {
                inputRefs[3].current?.focus();
                setTimeout(() => onSubmit?.(pasteData), 100);
            } else {
                inputRefs[pasteData.length]?.current?.focus();
            }
        }
    };

    return (
        <div className="fixed inset-0 z-[100] bg-rage-black/90 backdrop-blur-md flex items-end md:items-center justify-center p-4">
            <div className="glass-card rounded-[32px] w-full md:max-w-md p-8 slide-up border-white/5 shadow-2xl">
                {/* Icon */}
                <div className="flex justify-center mb-8">
                    <div className="w-20 h-20 rounded-full flex items-center justify-center border border-rage-orange/30 bg-[radial-gradient(circle_at_center,_#1A1A1A_0%,_#0A0A0A_100%)] shadow-glow animate-glow-pulse">
                        <Lock size={32} strokeWidth={2} className="text-rage-orange" />
                    </div>
                </div>

                {/* Title */}
                <h2 className="text-[22px] font-sans font-semibold text-white text-center mb-2 tracking-tight">
                    Enter UPI PIN
                </h2>
                <p className="text-[14px] font-sans font-normal text-white/40 text-center mb-10">
                    Securely confirm your transaction
                </p>

                {/* PIN Input */}
                <div className="flex justify-center gap-4 mb-6">
                    {pin.map((digit, index) => (
                        <input
                            key={index}
                            ref={inputRefs[index]}
                            type="password"
                            inputMode="numeric"
                            maxLength={1}
                            value={digit}
                            onChange={(e) => handleChange(index, e.target.value)}
                            onKeyDown={(e) => handleKeyDown(index, e)}
                            onPaste={index === 0 ? handlePaste : undefined}
                            className="w-14 h-16 text-center text-2xl font-bold bg-white/5 border border-white/10 rounded-2xl outline-none focus:border-rage-orange/50 focus:bg-white/10 text-white transition-all"
                        />
                    ))}
                </div>

                {/* Error Message */}
                {error && (
                    <div className="bg-rage-error/10 border border-rage-error/20 p-3 rounded-xl mb-6 text-center">
                        <p className="text-[13px] font-sans font-medium text-rage-error">
                            {error}
                        </p>
                    </div>
                )}

                {/* Hint for demo */}
                <div className="mb-8 p-3 rounded-xl bg-white/5 border border-white/5">
                    <p className="text-[11px] font-sans font-bold text-white/20 text-center uppercase tracking-widest">
                        Demo PIN: <span className="text-rage-orange ml-1">1234</span>
                    </p>
                </div>

                {/* Cancel Button */}
                <button
                    onClick={onCancel}
                    className="w-full py-4 text-white/40 text-[15px] font-sans font-semibold hover:text-white transition-colors"
                >
                    Cancel Transaction
                </button>
            </div>
        </div>
    );
};

export default PINEntry;