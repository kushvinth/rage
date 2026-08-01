import React from 'react';
import { ShieldAlert, X, AlertTriangle, UserX, Ban, Gauge, AlertOctagon } from 'lucide-react';

/**
 * MITM Alert / Fraud Block Component
 * Shows a dramatic alert when MITM attack is detected OR transaction is blocked due to high fraud score
 */
const MITMAlert = ({
    isOpen,
    onClose,
    attackerUpi,
    originalRecipient,
    blockedAmount,
    isBlockedTransaction = false,
    fraudScore,
    fraudCategory,
    fraudReason,
    blockMessage
}) => {
    if (!isOpen) return null;

    // Determine if this is a MITM attack or a blocked transaction
    const isMitmAttack = !isBlockedTransaction && attackerUpi;

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-rage-black/90 backdrop-blur-xl animate-fade-in"
                onClick={onClose}
            />

            {/* Alert Card */}
            <div className={`relative glass-card rounded-3xl p-8 max-w-md w-full border-2 shadow-2xl overflow-hidden animate-scale-in ${isMitmAttack
                    ? 'border-rage-error/30 shadow-rage-error/20'
                    : 'border-rage-orange/30 shadow-rage-orange/20'
                }`}>
                {/* Ambient Glows */}
                <div className={`absolute top-0 right-0 w-32 h-32 blur-3xl opacity-20 rounded-full -mr-16 -mt-16 ${isMitmAttack ? 'bg-rage-error' : 'bg-rage-orange'}`} />
                <div className={`absolute bottom-0 left-0 w-32 h-32 blur-3xl opacity-10 rounded-full -ml-16 -mb-16 ${isMitmAttack ? 'bg-rage-error' : 'bg-rage-orange'}`} />

                {/* Close Button */}
                <button
                    onClick={onClose}
                    className="absolute top-6 right-6 text-white/30 hover:text-white transition-colors"
                >
                    <X size={20} />
                </button>

                {/* Alert Icon */}
                <div className="flex justify-center mb-6">
                    <div className="relative">
                        <div className={`w-20 h-20 rounded-full flex items-center justify-center animate-ping absolute opacity-30 ${isMitmAttack ? 'bg-rage-error' : 'bg-rage-orange'}`} />
                        <div className={`w-20 h-20 rounded-2xl flex items-center justify-center relative z-10 border border-white/10 shadow-glow ${isMitmAttack ? 'bg-rage-error' : 'bg-rage-orange'}`}>
                            {isMitmAttack ? (
                                <ShieldAlert size={36} className="text-white" />
                            ) : (
                                <AlertOctagon size={36} className="text-white" />
                            )}
                        </div>
                    </div>
                </div>

                {/* Title */}
                <div className="text-center mb-8 relative z-10">
                    <h2 className="text-2xl font-display font-bold text-white mb-2 tracking-tight uppercase">
                        {isMitmAttack ? 'Threat Neutralized' : 'Security Block'}
                    </h2>
                    <p className={`text-sm font-semibold uppercase tracking-widest ${isMitmAttack ? 'text-rage-error' : 'text-rage-orange'}`}>
                        {isMitmAttack
                            ? 'MITM Intrusion Intercepted'
                            : `Fraud Score: ${fraudScore?.toFixed(0)}/100`}
                    </p>
                </div>

                {/* Details Section */}
                <div className="space-y-4 mb-8 relative z-10">
                    <div className="bg-white/5 border border-white/5 rounded-2xl p-5 space-y-4">
                        {isMitmAttack ? (
                            <>
                                <div className="space-y-1">
                                    <p className="text-[10px] uppercase font-bold text-rage-gray/50 tracking-widest">Target Destination</p>
                                    <p className="text-white font-bold font-mono text-sm tracking-tight">{originalRecipient}</p>
                                </div>
                                <div className="space-y-1">
                                    <p className="text-[10px] uppercase font-bold text-rage-error tracking-widest">Intercepted Path</p>
                                    <p className="text-rage-error font-bold font-mono text-sm tracking-tight">{attackerUpi}</p>
                                </div>
                            </>
                        ) : (
                            <>
                                <div className="space-y-1">
                                    <p className="text-[10px] uppercase font-bold text-rage-gray/50 tracking-widest">Risk Category</p>
                                    <p className="text-white font-bold text-sm uppercase tracking-wide">{fraudCategory}</p>
                                </div>
                                <div className="space-y-1">
                                    <p className="text-[10px] uppercase font-bold text-rage-gray/50 tracking-widest">Primary Trigger</p>
                                    <p className="text-white font-medium text-xs leading-relaxed opacity-80 italic">"{fraudReason}"</p>
                                </div>
                            </>
                        )}
                        <div className="h-px bg-white/5" />
                        <div className="flex items-center justify-between">
                            <span className="text-[10px] uppercase font-bold text-rage-success tracking-widest">Funds Protected</span>
                            <span className="text-lg font-display font-bold text-rage-success">₹{blockedAmount?.toLocaleString()}</span>
                        </div>
                    </div>

                    <div className="bg-rage-success/10 border border-rage-success/20 rounded-2xl p-4 flex items-center gap-4">
                        <div className="w-10 h-10 rounded-xl bg-rage-success/20 flex items-center justify-center flex-shrink-0">
                            <ShieldAlert className="w-5 h-5 text-rage-success" />
                        </div>
                        <p className="text-[11px] font-bold text-rage-success uppercase tracking-tight leading-tight">
                            {isMitmAttack
                                ? 'Your wallet remains secure. Attacker attempt failed.'
                                : 'Transaction blocked. Spend limit protected.'}
                        </p>
                    </div>
                </div>

                {/* Explanation */}
                <div className="p-4 bg-white/5 rounded-2xl border border-white/5 mb-8 relative z-10">
                    <div className="flex items-center gap-2 mb-2">
                        <Gauge size={14} className="text-rage-orange" />
                        <span className="text-[10px] font-bold text-white uppercase tracking-widest">rage AI Insight</span>
                    </div>
                    <p className="text-[11px] text-rage-gray leading-relaxed font-medium">
                        {isMitmAttack ? (
                            <>Intercepted via <span className="text-white font-bold underline decoration-rage-orange decoration-2">Phantom™ Decoy</span> protocol. Attack vector neutralized by decentralized network verification.</>
                        ) : (
                            <>Our <span className="text-white font-bold underline decoration-rage-orange decoration-2">8-Factor AI</span> identified behavioral anomalies inconsistent with your typical profile. Verification required.</>
                        )}
                    </p>
                </div>

                {/* Action Buttons */}
                <div className="space-y-3 relative z-10">
                    <button
                        onClick={onClose}
                        className={`w-full py-4 rounded-2xl font-bold text-sm uppercase tracking-widest transition-all shadow-glow hover:scale-[1.02] active:scale-[0.98] ${isMitmAttack ? 'bg-rage-error text-white' : 'bg-rage-orange text-white'
                            }`}
                    >
                        Secure My Account
                    </button>
                    <button
                        onClick={() => {
                            alert('Report logged. Secure ticket #MIR-8291 created.');
                            onClose();
                        }}
                        className="w-full py-4 bg-white/5 border border-white/10 text-white/50 hover:text-white hover:bg-white/10 rounded-2xl font-bold text-[10px] uppercase tracking-[0.2em] transition-all"
                    >
                        {isMitmAttack ? 'Report Attack Details' : 'Request Manual Review'}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default MITMAlert;
