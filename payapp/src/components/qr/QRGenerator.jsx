import React from 'react';
import { Download, Share2, X } from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';
import Button from '../shared/Button';

/**
 * QRGenerator component - Generates real UPI QR code for receiving payments
 * @param {object} user - User data with UPI ID
 * @param {function} onClose - Close handler
 */
const QRGenerator = ({ user, onClose }) => {
    // Generate UPI payment string
    const upiString = `upi://pay?pa=${user?.upi || 'unknown@rage'}&pn=${encodeURIComponent(user?.name || 'User')}&cu=INR`;

    return (
        <div className="fixed inset-0 z-50 bg-rage-black slide-up selection:bg-rage-orange/30 flex flex-col">
            {/* Header */}
            <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 flex items-center justify-between z-10">
                <h2 className="text-[20px] font-display font-semibold text-white tracking-tight ml-2">Receive Payment</h2>
                <button
                    onClick={onClose}
                    className="p-2.5 -mr-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all"
                    aria-label="Close"
                >
                    <X size={24} strokeWidth={2} className="text-white/40" />
                </button>
            </div>

            {/* Content */}
            <div className="flex-1 p-6 flex flex-col items-center justify-center -mt-8">
                {/* QR Code Container */}
                <div className="glass-card p-8 rounded-[32px] mb-8 border border-white/10 relative group">
                    <div className="absolute inset-0 bg-rage-orange/5 rounded-[32px] blur-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-700" />
                    <div className="w-64 h-64 bg-white p-4 rounded-2xl flex items-center justify-center relative z-10 shadow-glow">
                        <QRCodeSVG
                            value={upiString}
                            size={230}
                            level="H"
                            includeMargin={false}
                            imageSettings={{
                                src: "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23FF6B35'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm-1-13h2v6h-2zm0 8h2v2h-2z'/%3E%3C/svg%3E",
                                height: 40,
                                width: 40,
                                excavate: true
                            }}
                        />
                    </div>
                </div>

                {/* User Info */}
                <div className="text-center mb-10">
                    <h3 className="text-[32px] font-display font-bold text-white mb-2 tracking-tight">
                        {user?.name || 'Alice Wonderland'}
                    </h3>
                    <div className="bg-white/5 px-4 py-2 rounded-full border border-white/10 inline-block">
                        <p className="text-[12px] font-mono font-bold text-rage-orange uppercase tracking-[0.2em]">
                            {user?.upi || 'alice@rage'}
                        </p>
                    </div>
                </div>

                {/* Instructions */}
                <div className="bg-white/5 border border-white/5 rounded-2xl p-5 mb-10 w-full max-w-sm">
                    <p className="text-[13px] font-sans font-normal text-white/50 text-center leading-relaxed">
                        Scan with any UPI app to send money <br /> securely to rage platform
                    </p>
                </div>

                {/* Action Buttons */}
                <div className="flex gap-4 w-full max-w-sm">
                    <Button
                        variant="secondary"
                        onClick={() => {
                            if (navigator.share) {
                                navigator.share({
                                    title: `Pay ${user?.name}`,
                                    text: `Send payment to ${user?.upi}`,
                                    url: upiString
                                });
                            } else {
                                navigator.clipboard.writeText(user?.upi || '');
                                alert('UPI ID copied to clipboard!');
                            }
                        }}
                        className="flex-1 font-sans font-semibold text-[16px]"
                    >
                        <Share2 size={18} strokeWidth={2} />
                        Share
                    </Button>

                    <Button
                        variant="primary"
                        onClick={() => {
                            navigator.clipboard.writeText(user?.upi || '');
                            alert('UPI ID copied!');
                        }}
                        className="flex-1 font-sans font-semibold text-[16px]"
                    >
                        <Download size={18} strokeWidth={2} />
                        Copy
                    </Button>
                </div>
            </div>

            {/* Footer */}
            <div className="p-8 text-center opacity-20">
                <p className="text-[10px] font-sans font-bold text-white uppercase tracking-[0.4em]">
                    rage Secure Transfer Protocol
                </p>
            </div>
        </div>
    );
};

export default QRGenerator;