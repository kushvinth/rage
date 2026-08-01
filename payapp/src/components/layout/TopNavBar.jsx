import React from 'react';
import { ArrowLeft } from 'lucide-react';
import Avatar from '../shared/Avatar';

/**
 * TopNavBar component - Top navigation bar
 * @param {boolean} showBack - Show back arrow instead of menu
 * @param {function} onBack - Back button handler
 * @param {string} title - Optional custom title
 * @param {object} user - User data
 */
const TopNavBar = ({ showBack = false, onBack, title = 'rage', user, onProfileClick }) => {
    return (
        <div className="sticky top-0 z-50 bg-rage-black/80 backdrop-blur-xl border-b border-white/5">
            <div className="rage-container bg-transparent shadow-none min-h-0">
                <div className="flex items-center justify-between h-16 px-4">
                    {/* Left - Back Button or Spacer */}
                    <div className="flex items-center min-w-[40px]">
                        {showBack && (
                            <button
                                onClick={onBack}
                                className="p-2.5 -ml-2 rounded-full hover:bg-white/10 active:bg-white/20 touch-manipulation transition-colors"
                                aria-label="Go back"
                            >
                                <ArrowLeft size={22} strokeWidth={2} className="text-white" />
                            </button>
                        )}
                    </div>

                    {/* Center - Logo/Title */}
                    <div className="absolute left-1/2 transform -translate-x-1/2">
                        <h1 className="text-[20px] font-sans font-semibold text-white tracking-tight">
                            {title === 'Google Pay' || title === 'rage' ? 'rage' : title}
                        </h1>
                    </div>

                    {/* Right - Profile */}
                    <div className="flex items-center">
                        <button
                            className="touch-manipulation"
                            aria-label="Profile"
                            onClick={onProfileClick}
                        >
                            <Avatar name={user?.name || 'User'} avatar={user?.avatar} size="sm" className="ring-1 ring-white/10" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default TopNavBar;