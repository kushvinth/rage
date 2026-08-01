import React, { useState, useRef, useEffect } from 'react';
import { ArrowLeft } from 'lucide-react';
import Button from '../shared/Button';

/**
 * MobileNumberInput component - Enter mobile number for payment
 * @param {function} onBack - Back button handler
 * @param {function} onNext - Next step handler
 */
const MobileNumberInput = ({ onBack, onNext }) => {
    const [mobileNumber, setMobileNumber] = useState('');
    const inputRef = useRef(null);

    useEffect(() => {
        inputRef.current?.focus();
    }, []);

    const handleChange = (e) => {
        const value = e.target.value.replace(/[^0-9]/g, '');
        if (value.length <= 10) {
            setMobileNumber(value);
        }
    };

    const handleNext = () => {
        if (mobileNumber.length === 10) {
            onNext?.({
                mobileNumber,
                name: `User ${mobileNumber.slice(-4)}`, // Mock name
                upi: `${mobileNumber}@gpay`
            });
        }
    };

    const isValid = mobileNumber.length === 10;

    return (
        <div className="min-h-screen bg-rage-black flex flex-col slide-up selection:bg-rage-orange/30">
            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 flex items-center z-50">
                <button
                    onClick={onBack}
                    className="p-2.5 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all text-white"
                    aria-label="Go back"
                >
                    <ArrowLeft size={22} strokeWidth={2} />
                </button>
                <h2 className="text-[20px] font-sans font-semibold text-white ml-3 tracking-tight">
                    Pay to Mobile Number
                </h2>
            </div>

            {/* Content */}
            <div className="flex-1 flex flex-col items-center justify-center px-6 -mt-16">
                <div className="w-full max-w-md">
                    {/* Label */}
                    <p className="text-[13px] font-sans font-bold text-white/20 uppercase tracking-[0.2em] mb-8 text-center">
                        Enter Mobile Number
                    </p>

                    {/* Mobile Number Input */}
                    <div className="flex items-center justify-center mb-10">
                        <span className="text-4xl md:text-5xl font-sans font-black text-rage-orange mr-3">
                            +91
                        </span>
                        <input
                            ref={inputRef}
                            type="tel"
                            inputMode="numeric"
                            value={mobileNumber}
                            onChange={handleChange}
                            placeholder="000 000 0000"
                            maxLength={10}
                            className="text-4xl md:text-5xl font-sans font-black text-white bg-transparent outline-none w-full text-center placeholder-white/5 tracking-tighter"
                            style={{
                                caretColor: '#FF6B35'
                            }}
                        />
                    </div>

                    {/* Underline Decoration */}
                    <div className="h-[2px] bg-gradient-to-r from-transparent via-rage-orange/30 to-transparent mx-auto mb-10" style={{ width: '80%' }}></div>

                    {/* Helper Text */}
                    <div className="bg-white/5 border border-white/5 rounded-2xl p-6 text-center">
                        <p className="text-[13px] font-sans font-medium text-white/40 mb-1">
                            We'll verify if this number is registered
                        </p>
                        <p className="text-[12px] font-sans font-bold text-rage-orange uppercase tracking-widest">
                            rage Secure Sync™
                        </p>
                    </div>
                </div>
            </div>

            {/* Next Button Footer */}
            <div className="p-6 pb-10 bg-rage-black/80 backdrop-blur-xl border-t border-white/5">
                <Button
                    variant="primary"
                    size="lg"
                    disabled={!isValid}
                    onClick={handleNext}
                    className="w-full text-[16px] h-14 font-semibold shadow-glow"
                >
                    Continue
                    {isValid && <ArrowLeft size={18} strokeWidth={2.5} className="rotate-180 ml-1" />}
                </Button>
            </div>
        </div>
    );
};

export default MobileNumberInput;