import React, { useState } from 'react';
import { ArrowLeft, Building2, AlertCircle, CheckCircle } from 'lucide-react';
import Button from '../shared/Button';

/**
 * BankTransferInput component - Pay to Bank Account flow (Simulated)
 */
const BankTransferInput = ({ onBack, onTransfer }) => {
    const [formData, setFormData] = useState({
        accountNumber: '',
        confirmAccountNumber: '',
        ifsc: '',
        beneficiaryName: '',
        amount: ''
    });
    const [step, setStep] = useState(1); // 1: Enter details, 2: Confirm
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleChange = (field) => (e) => {
        let value = e.target.value;

        // Formatting
        if (field === 'accountNumber' || field === 'confirmAccountNumber') {
            value = value.replace(/\D/g, '');
        }
        if (field === 'ifsc') {
            value = value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 11);
        }
        if (field === 'amount') {
            value = value.replace(/[^0-9.]/g, '');
        }

        setFormData({ ...formData, [field]: value });
        setError('');
    };

    const validateStep1 = () => {
        if (!formData.accountNumber || formData.accountNumber.length < 9) {
            setError('Enter valid account number (min 9 digits)');
            return false;
        }
        if (formData.accountNumber !== formData.confirmAccountNumber) {
            setError('Account numbers do not match');
            return false;
        }
        if (!formData.ifsc || formData.ifsc.length !== 11) {
            setError('Enter valid 11-character IFSC code');
            return false;
        }
        if (!formData.beneficiaryName) {
            setError('Enter beneficiary name');
            return false;
        }
        return true;
    };

    const validateStep2 = () => {
        const amount = parseFloat(formData.amount);
        if (!amount || amount <= 0) {
            setError('Enter valid amount');
            return false;
        }
        return true;
    };

    const handleNext = () => {
        if (step === 1 && validateStep1()) {
            setStep(2);
        } else if (step === 2 && validateStep2()) {
            handleTransfer();
        }
    };

    const handleTransfer = async () => {
        setLoading(true);
        try {
            await onTransfer({
                type: 'bank_transfer',
                accountNumber: formData.accountNumber.slice(-4).padStart(formData.accountNumber.length, '*'),
                ifsc: formData.ifsc,
                beneficiaryName: formData.beneficiaryName,
                amount: parseFloat(formData.amount)
            });
        } catch (err) {
            setError(err.message || 'Transfer failed');
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-white flex flex-col slide-up">
            {/* Header */}
            <div className="sticky top-0 bg-white shadow-gpay-nav p-4 flex items-center z-50">
                <button
                    onClick={step === 1 ? onBack : () => setStep(1)}
                    className="p-3 -ml-3 rounded-full hover:bg-gpay-gray-100 active:bg-gpay-gray-200 touch-manipulation"
                >
                    <ArrowLeft className="w-6 h-6 text-gpay-gray-700" />
                </button>
                <h2 className="text-lg font-medium text-gpay-gray-900 ml-4">
                    {step === 1 ? 'Bank Account Details' : 'Enter Amount'}
                </h2>
            </div>

            {/* Content */}
            <div className="flex-1 p-6">
                {step === 1 ? (
                    <div className="space-y-4">
                        {/* Icon */}
                        <div className="flex justify-center mb-6">
                            <div className="w-16 h-16 bg-green-50 rounded-full flex items-center justify-center">
                                <Building2 className="w-8 h-8 text-green-600" />
                            </div>
                        </div>

                        {/* Account Number */}
                        <div>
                            <label className="block text-sm text-gpay-gray-600 mb-1">Account Number</label>
                            <input
                                type="text"
                                value={formData.accountNumber}
                                onChange={handleChange('accountNumber')}
                                placeholder="Enter account number"
                                className="w-full px-4 py-3 bg-gpay-gray-50 border border-gpay-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-gpay-blue"
                            />
                        </div>

                        {/* Confirm Account Number */}
                        <div>
                            <label className="block text-sm text-gpay-gray-600 mb-1">Confirm Account Number</label>
                            <input
                                type="text"
                                value={formData.confirmAccountNumber}
                                onChange={handleChange('confirmAccountNumber')}
                                placeholder="Re-enter account number"
                                className="w-full px-4 py-3 bg-gpay-gray-50 border border-gpay-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-gpay-blue"
                            />
                        </div>

                        {/* IFSC */}
                        <div>
                            <label className="block text-sm text-gpay-gray-600 mb-1">IFSC Code</label>
                            <input
                                type="text"
                                value={formData.ifsc}
                                onChange={handleChange('ifsc')}
                                placeholder="e.g., SBIN0001234"
                                maxLength={11}
                                className="w-full px-4 py-3 bg-gpay-gray-50 border border-gpay-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-gpay-blue uppercase"
                            />
                        </div>

                        {/* Beneficiary Name */}
                        <div>
                            <label className="block text-sm text-gpay-gray-600 mb-1">Beneficiary Name</label>
                            <input
                                type="text"
                                value={formData.beneficiaryName}
                                onChange={handleChange('beneficiaryName')}
                                placeholder="Account holder name"
                                className="w-full px-4 py-3 bg-gpay-gray-50 border border-gpay-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-gpay-blue"
                            />
                        </div>
                    </div>
                ) : (
                    <div className="space-y-4">
                        {/* Summary Card */}
                        <div className="bg-gpay-gray-50 rounded-xl p-4 mb-6">
                            <p className="text-sm text-gpay-gray-500 mb-1">Sending to</p>
                            <p className="font-medium text-gpay-gray-900">{formData.beneficiaryName}</p>
                            <p className="text-sm text-gpay-gray-600">
                                A/C: ****{formData.accountNumber.slice(-4)} | {formData.ifsc}
                            </p>
                        </div>

                        {/* Amount Input */}
                        <div className="text-center">
                            <label className="block text-sm text-gpay-gray-500 mb-2">Enter Amount</label>
                            <div className="flex items-center justify-center">
                                <span className="text-4xl font-bold text-gpay-gray-900 mr-2">₹</span>
                                <input
                                    type="text"
                                    inputMode="decimal"
                                    value={formData.amount}
                                    onChange={handleChange('amount')}
                                    placeholder="0"
                                    className="text-4xl font-bold text-gpay-gray-900 bg-transparent outline-none w-40 text-center"
                                />
                            </div>
                        </div>

                        {/* Note */}
                        <p className="text-xs text-gpay-gray-400 text-center mt-4">
                            This is a simulated bank transfer for demo purposes
                        </p>
                    </div>
                )}

                {/* Error */}
                {error && (
                    <div className="bg-red-50 text-red-600 px-4 py-3 rounded-xl mt-4 flex items-center gap-2">
                        <AlertCircle className="w-5 h-5" />
                        <span>{error}</span>
                    </div>
                )}
            </div>

            {/* Actions */}
            <div className="p-4 pb-6">
                <Button
                    variant="primary"
                    size="lg"
                    onClick={handleNext}
                    disabled={loading}
                    className="w-full text-lg h-14"
                >
                    {loading ? 'Processing...' : step === 1 ? 'Next' : 'Transfer'}
                </Button>
            </div>
        </div>
    );
};

export default BankTransferInput;
