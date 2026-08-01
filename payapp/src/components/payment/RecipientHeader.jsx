import React from 'react';
import { ArrowLeft, MoreVertical } from 'lucide-react';
import Avatar from '../shared/Avatar';

/**
 * RecipientHeader component - Shows recipient info at top of payment screen
 * @param {object} recipient - Recipient data
 * @param {function} onBack - Back button handler
 */
const RecipientHeader = ({ recipient, onBack }) => {
    return (
        <div className="sticky top-0 bg-rage-black/80 backdrop-blur-xl border-b border-white/5 p-4 flex items-center z-50">
            {/* Back Button */}
            <button
                onClick={onBack}
                className="p-2.5 -ml-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all text-white"
                aria-label="Go back"
            >
                <ArrowLeft size={22} strokeWidth={2} />
            </button>

            {/* Recipient Info - Centered */}
            <div className="flex-1 flex flex-col items-center mx-4">
                <div className="flex items-center gap-3">
                    <Avatar name={recipient?.name} avatar={recipient?.avatar} size="sm" className="ring-1 ring-white/10" />
                    <div className="text-left">
                        <p className="text-[16px] font-sans font-semibold text-white tracking-tight">
                            {recipient?.name}
                        </p>
                        <p className="text-[12px] font-sans font-normal text-white/40">
                            {recipient?.upi}
                        </p>
                    </div>
                </div>
            </div>

            {/* More Options */}
            <button
                className="p-2.5 -mr-2 rounded-xl hover:bg-white/10 active:scale-95 transition-all text-white/40"
                aria-label="More options"
            >
                <MoreVertical size={20} />
            </button>
        </div>
    );
};

export default RecipientHeader;