import React from 'react';
import { Home, History, UserCircle } from 'lucide-react';

/**
 * BottomNavBar component - Bottom tab navigation (mobile)
 * Simplified to 3 essential tabs: Home, History, Manage
 */
const BottomNavBar = ({ activeTab = 'home', onTabChange }) => {
    const tabs = [
        {
            id: 'home',
            label: 'Home',
            icon: Home
        },
        {
            id: 'history',
            label: 'History',
            icon: History
        },
        {
            id: 'manage',
            label: 'Manage',
            icon: UserCircle
        }
    ];

    return (
        <div className="fixed bottom-6 left-4 right-4 z-50 md:hidden">
            <div className="glass-panel rounded-2xl shadow-soft backdrop-blur-xl border border-white/10">
                <div className="flex items-center justify-around h-16 px-2">
                    {tabs.map((tab) => {
                        const Icon = tab.icon;
                        const isActive = activeTab === tab.id;

                        return (
                            <button
                                key={tab.id}
                                onClick={() => onTabChange?.(tab.id)}
                                className="flex flex-col items-center justify-center flex-1 h-full touch-manipulation relative group transition-all"
                                aria-label={tab.label}
                            >
                                {isActive && (
                                    <div className="absolute top-0 left-1/2 -translate-x-1/2 w-6 h-[2px] bg-rage-orange rounded-full shadow-[0_0_8px_rgba(255,107,53,0.5)]" />
                                )}

                                <Icon
                                    size={24}
                                    strokeWidth={2}
                                    className={`mb-1 transition-all duration-300 ${isActive ? 'text-rage-orange drop-shadow-[0_0_10px_rgba(255,107,53,0.8)]' : 'text-white/40'}`}
                                />
                                <span
                                    className={`text-[13px] font-sans transition-colors duration-300 ${isActive ? 'text-white font-medium' : 'text-white/40 font-medium'}`}
                                >
                                    {tab.label}
                                </span>
                            </button>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};

export default BottomNavBar;