import React, { useState, useRef, useEffect } from 'react';
import { ArrowLeft, AtSign, Search, CheckCircle, AlertCircle } from 'lucide-react';
import Button from '../shared/Button';

/**
 * UPIInput component - Pay to UPI ID flow
 */
const UPIInput = ({ onBack, onNext, onLookupUPI }) => {
    const [upiId, setUpiId] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [verified, setVerified] = useState(false);
    const [verifiedName, setVerifiedName] = useState('');
    const inputRef = useRef(null);

    useEffect(() => {
        inputRef.current?.focus();
    }, []);

    const handleLookup = async () => {
        if (!upiId || !upiId.includes('@')) {
            setError('Enter a valid UPI ID (e.g., user@rage)');
            return;
        }

        setLoading(true);
        setError('');
        setVerified(false);

        try {
            const result = await onLookupUPI(upiId);
            setVerified(true);
            setVerifiedName(result.upi_id.split('@')[0]);
        } catch (err) {
            setError(err.message || 'UPI ID not found');
        } finally {
            setLoading(false);
        }
    };

    const handleNext = () => {
        if (verified) {
            onNext?.({
                upi: upiId,
                name: verifiedName,
                phone: ''
            });
        }
    };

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
                    Pay to UPI ID
                </h2>
            </div>

            {/* Content */}
            <div className="flex-1 flex flex-col items-center justify-center px-6 -mt-16">
                <div className="w-full max-w-md">
                    {/* Icon */}
                    <div className="flex justify-center mb-10">
                        <div className="w-24 h-24 rounded-full flex items-center justify-center border border-rage-orange/30 bg-[radial-gradient(circle_at_center,_#1A1A1A_0%,_#0A0A0A_100%)] shadow-glow animate-glow-pulse">
                            <AtSign size={40} strokeWidth={2} className="text-rage-orange" />
                        </div>
                    </div>

                    {/* UPI Input */}
                    <div className="relative mb-6">
                        <input
                            ref={inputRef}
                            type="text"
                            value={upiId}
                            onChange={(e) => {
                                setUpiId(e.target.value.toLowerCase());
                                setVerified(false);
                                setError('');
                            }}
                            placeholder="recipient@rage"
                            className="w-full pl-6 pr-14 py-5 bg-white/5 border border-white/10 rounded-2xl focus:outline-none focus:ring-1 focus:ring-rage-orange/50 focus:border-rage-orange/50 text-white placeholder-white/40 text-[18px] transition-all font-sans font-medium"
                        />
                        {verified ? (
                            <CheckCircle size={22} strokeWidth={2.5} className="absolute right-5 top-1/2 -translate-y-1/2 text-rage-success" />
                        ) : upiId && (
                            <button
                                onClick={handleLookup}
                                disabled={loading}
                                className="absolute right-4 top-1/2 -translate-y-1/2 p-2 rounded-xl bg-rage-orange/10 text-rage-orange hover:bg-rage-orange/20 transition-colors"
                            >
                                <Search size={20} />
                            </button>
                        )}
                    </div>

                    {/* Status Feedback */}
                    <div className="space-y-4">
                        {verified && (
                            <div className="glass-card border-rage-success/20 p-4 rounded-2xl flex items-center gap-3 animate-in fade-in slide-in-from-bottom-2">
                                <CheckCircle size={20} className="text-rage-success" />
                                <div className="flex-1">
                                    <p className="text-white/60 text-[11px] uppercase tracking-widest font-bold">Verified Recipient</p>
                                    <p className="text-white font-sans font-semibold text-[17px]">{verifiedName}</p>
                                </div>
                            </div>
                        )}

                        {error && (
                            <div className="bg-rage-error/10 border border-rage-error/20 p-4 rounded-2xl flex items-center gap-3 text-rage-error animate-in fade-in slide-in-from-bottom-2">
                                <AlertCircle size={20} />
                                <span className="font-sans font-medium text-[14px]">{error}</span>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* Next Button Footer */}
            <div className="p-6 pb-10 bg-rage-black/80 backdrop-blur-xl border-t border-white/5">
                <Button
                    variant="primary"
                    size="lg"
                    disabled={!verified || loading}
                    onClick={handleNext}
                    className="w-full text-[16px] h-14 font-semibold shadow-glow"
                >
                    {loading ? 'Verifying...' : 'Continue to Pay'}
                    {!loading && verified && <ArrowLeft size={18} strokeWidth={2.5} className="rotate-180 ml-1" />}
                </Button>
            </div>
        </div>
    );
};

export default UPIInput;