import React from 'react';

/**
 * Avatar component - Shows profile picture or initials
 * @param {string} name - Person's name
 * @param {string} avatar - Avatar URL (optional)
 * @param {string} size - 'sm' (40px), 'md' (48px), 'lg' (56px)
 * @param {boolean} showBorder - Show border (for received transactions)
 */
const Avatar = ({ name, avatar, size = 'md', showBorder = false }) => {
    // Generate initials from name
    const getInitials = (name) => {
        if (!name) return '?';
        const parts = name.split(' ');
        if (parts.length >= 2) {
            return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
        }
        return name.substring(0, 2).toUpperCase();
    };

    // Generate color based on name - rage Sophisticated Palette
    const getColor = (name) => {
        const colors = [
            'bg-[#FF6B35]', // rage Orange
            'bg-[#00D09C]', // rage Success
            'bg-[#4A90E2]', // rage Soft Blue
            'bg-[#9B51E0]', // rage Purple
            'bg-[#2D2D2D]'  // rage Base Gray
        ];

        if (!name) return colors[4];

        // Use character codes for deterministic selection
        const charCodeSum = name.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
        return colors[charCodeSum % colors.length];
    };

    const sizeClasses = {
        sm: 'w-10 h-10 text-[10px]',
        md: 'w-12 h-12 text-xs',
        lg: 'w-16 h-16 text-sm'
    };

    const borderClass = showBorder ? 'ring-2 ring-rage-success ring-offset-2 ring-offset-rage-black shadow-glow-success' : '';

    return (
        <div
            className={`${sizeClasses[size]} ${borderClass} rounded-full flex items-center justify-center text-white font-bold font-display tracking-tight border border-white/10 relative overflow-hidden flex-shrink-0 ${avatar ? 'bg-white/5' : getColor(name)
                }`}
        >
            {/* Subtle Inner Glow */}
            <div className="absolute inset-0 bg-white/5 pointer-events-none" />

            {avatar ? (
                <img src={avatar} alt={name} className="w-full h-full rounded-full object-cover relative z-10" />
            ) : (
                <span className="relative z-10">{getInitials(name)}</span>
            )}
        </div>
    );
};

export default Avatar;