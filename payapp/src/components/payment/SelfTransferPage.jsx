import React from 'react';
import { ArrowLeft, RefreshCw, Wallet, Plus, Clock } from 'lucide-react';
import Button from '../shared/Button';

/**
 * SelfTransferPage component - Transfer between your accounts (Coming Soon)
 */
const SelfTransferPage = ({ user, onBack }) => {
    return (
        <div className="min-h-screen bg-gpay-gray-50 flex flex-col slide-up">
            {/* Header */}
            <div className="sticky top-0 bg-white shadow-gpay-nav p-4 flex items-center z-50">
                <button
                    onClick={onBack}
                    className="p-3 -ml-3 rounded-full hover:bg-gpay-gray-100 active:bg-gpay-gray-200 touch-manipulation"
                >
                    <ArrowLeft className="w-6 h-6 text-gpay-gray-700" />
                </button>
                <h2 className="text-lg font-medium text-gpay-gray-900 ml-4">
                    Self Transfer
                </h2>
            </div>

            {/* Content */}
            <div className="flex-1 p-6">
                {/* Icon */}
                <div className="flex justify-center mb-6">
                    <div className="w-20 h-20 bg-purple-50 rounded-full flex items-center justify-center">
                        <RefreshCw className="w-10 h-10 text-purple-600" />
                    </div>
                </div>

                {/* Title */}
                <h3 className="text-xl font-bold text-gpay-gray-900 text-center mb-2">
                    Your Accounts
                </h3>
                <p className="text-sm text-gpay-gray-500 text-center mb-6">
                    Transfer money between your linked accounts
                </p>

                {/* Current Account */}
                <div className="bg-white rounded-xl p-4 shadow-gpay-card mb-4">
                    <div className="flex items-center gap-3">
                        <div className="w-12 h-12 bg-gpay-blue rounded-full flex items-center justify-center">
                            <Wallet className="w-6 h-6 text-white" />
                        </div>
                        <div className="flex-1">
                            <p className="font-medium text-gpay-gray-900">{user?.name}</p>
                            <p className="text-sm text-gpay-gray-500">{user?.upi}</p>
                        </div>
                        <div className="text-right">
                            <p className="font-bold text-gpay-gray-900">₹{user?.balance?.toLocaleString()}</p>
                            <p className="text-xs text-green-600">Primary</p>
                        </div>
                    </div>
                </div>

                {/* Add Account Button */}
                <button className="w-full bg-white rounded-xl p-4 shadow-gpay-card flex items-center gap-3 hover:shadow-md transition-shadow">
                    <div className="w-12 h-12 border-2 border-dashed border-gpay-gray-300 rounded-full flex items-center justify-center">
                        <Plus className="w-6 h-6 text-gpay-gray-400" />
                    </div>
                    <div className="flex-1 text-left">
                        <p className="font-medium text-gpay-gray-900">Add another account</p>
                        <p className="text-sm text-gpay-gray-500">Link a bank account or UPI ID</p>
                    </div>
                </button>

                {/* Coming Soon Banner */}
                <div className="mt-8 bg-orange-50 border border-orange-200 rounded-xl p-4 flex items-center gap-3">
                    <Clock className="w-6 h-6 text-orange-500 flex-shrink-0" />
                    <div>
                        <p className="font-medium text-orange-700">Coming Soon</p>
                        <p className="text-sm text-orange-600">
                            Multi-account support is under development
                        </p>
                    </div>
                </div>
            </div>

            {/* Back Button */}
            <div className="p-4 pb-6">
                <Button
                    variant="secondary"
                    size="lg"
                    onClick={onBack}
                    className="w-full"
                >
                    Go Back
                </Button>
            </div>
        </div>
    );
};

export default SelfTransferPage;
