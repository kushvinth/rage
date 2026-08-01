import React, { useState, useEffect, useRef } from 'react';
import { Html5Qrcode } from 'html5-qrcode';
import { Camera, X, AlertCircle, Keyboard } from 'lucide-react';
import Button from '../shared/Button';

/**
 * QRScanner component - Real camera-based QR code scanner
 * Falls back to manual UPI entry if camera fails
 */
const QRScanner = ({ onClose, onScan }) => {
    const [scanning, setScanning] = useState(false);
    const [error, setError] = useState(null);
    const [manualMode, setManualMode] = useState(false);
    const [manualUPI, setManualUPI] = useState('');
    const scannerRef = useRef(null);
    const html5QrCodeRef = useRef(null);

    // Parse UPI QR code format: upi://pay?pa={upi}&pn={name}&am={amount}
    const parseUPIQR = (qrText) => {
        try {
            // Check if it's a UPI URL
            if (qrText.toLowerCase().startsWith('upi://pay')) {
                const url = new URL(qrText);
                const params = new URLSearchParams(url.search);
                return {
                    type: 'upi',
                    upi: params.get('pa') || '',
                    name: decodeURIComponent(params.get('pn') || ''),
                    amount: parseFloat(params.get('am')) || 0
                };
            }

            // Check if it's just a UPI ID
            if (qrText.includes('@')) {
                return {
                    type: 'upi',
                    upi: qrText,
                    name: qrText.split('@')[0],
                    amount: 0
                };
            }

            return null;
        } catch (e) {
            console.error('QR Parse Error:', e);
            return null;
        }
    };

    // Start camera scanner
    const startScanner = async () => {
        try {
            setError(null);
            setScanning(true);

            const html5QrCode = new Html5Qrcode("qr-reader");
            html5QrCodeRef.current = html5QrCode;

            await html5QrCode.start(
                { facingMode: "environment" },
                {
                    fps: 10,
                    qrbox: { width: 250, height: 250 }
                },
                (decodedText) => {
                    console.log('QR Scanned:', decodedText);
                    const parsed = parseUPIQR(decodedText);

                    if (parsed) {
                        // Stop scanner and return result
                        html5QrCode.stop().then(() => {
                            onScan?.(parsed);
                        });
                    } else {
                        setError('Invalid QR code. Please scan a UPI QR code.');
                    }
                },
                (errorMessage) => {
                    // Ignore scan errors (happens continuously when no QR visible)
                }
            );
        } catch (err) {
            console.error('Camera Error:', err);
            setScanning(false);
            setError(`Camera error: ${err.message || 'Unable to access camera'}`);
            setManualMode(true);
        }
    };

    // Stop scanner on unmount
    useEffect(() => {
        startScanner();

        return () => {
            if (html5QrCodeRef.current) {
                html5QrCodeRef.current.stop().catch(() => { });
            }
        };
    }, []);

    // Handle manual UPI entry
    const handleManualSubmit = () => {
        if (manualUPI && manualUPI.includes('@')) {
            onScan?.({
                type: 'upi',
                upi: manualUPI,
                name: manualUPI.split('@')[0],
                amount: 0
            });
        } else {
            setError('Please enter a valid UPI ID (e.g., user@rage)');
        }
    };

    return (
        <div className="fixed inset-0 z-50 bg-black flex flex-col">
            {/* Header */}
            <div className="flex items-center justify-between p-4 bg-black bg-opacity-50 absolute top-0 left-0 right-0 z-20">
                <h2 className="text-white text-lg font-medium">Scan QR Code</h2>
                <button
                    onClick={onClose}
                    className="p-3 rounded-full hover:bg-white hover:bg-opacity-20 active:bg-white active:bg-opacity-30 touch-manipulation"
                    aria-label="Close"
                >
                    <X className="w-6 h-6 text-white" />
                </button>
            </div>

            {/* Scanner Area */}
            <div className="flex-1 flex items-center justify-center relative pt-16">
                {!manualMode ? (
                    <>
                        {/* Camera View */}
                        <div id="qr-reader" ref={scannerRef} className="w-full max-w-md"></div>

                        {/* Scanning indicator */}
                        {scanning && (
                            <div className="absolute bottom-32 left-1/2 transform -translate-x-1/2 flex items-center gap-2">
                                <Camera className="w-5 h-5 text-white animate-pulse" />
                                <span className="text-white text-sm">Scanning...</span>
                            </div>
                        )}
                    </>
                ) : (
                    /* Manual Entry Mode */
                    <div className="w-full max-w-md px-6">
                        <div className="bg-white rounded-2xl p-6 shadow-lg">
                            <div className="flex items-center gap-3 mb-4">
                                <Keyboard className="w-6 h-6 text-gpay-blue" />
                                <h3 className="text-lg font-medium text-gpay-gray-900">Enter UPI ID</h3>
                            </div>

                            <input
                                type="text"
                                value={manualUPI}
                                onChange={(e) => setManualUPI(e.target.value)}
                                placeholder="e.g., user@rage"
                                className="w-full px-4 py-3 bg-gpay-gray-50 border border-gpay-gray-200 rounded-xl mb-4 focus:outline-none focus:ring-2 focus:ring-gpay-blue"
                            />

                            <Button
                                variant="primary"
                                size="lg"
                                onClick={handleManualSubmit}
                                className="w-full"
                            >
                                Continue
                            </Button>
                        </div>
                    </div>
                )}
            </div>

            {/* Error Display */}
            {error && (
                <div className="absolute bottom-40 left-4 right-4">
                    <div className="bg-red-500 text-white px-4 py-3 rounded-xl flex items-center gap-2">
                        <AlertCircle className="w-5 h-5 flex-shrink-0" />
                        <span className="text-sm">{error}</span>
                    </div>
                </div>
            )}

            {/* Bottom Actions */}
            <div className="p-6 bg-black bg-opacity-50 flex flex-col gap-3">
                {!manualMode && (
                    <Button
                        variant="secondary"
                        onClick={() => setManualMode(true)}
                        className="bg-white bg-opacity-20 text-white border-white border-opacity-30"
                    >
                        <Keyboard className="w-4 h-4 mr-2" />
                        Enter UPI ID manually
                    </Button>
                )}

                <Button
                    variant="secondary"
                    onClick={onClose}
                    className="bg-white text-gpay-gray-900"
                >
                    Cancel
                </Button>
            </div>
        </div>
    );
};

export default QRScanner;
