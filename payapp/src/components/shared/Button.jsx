import React from 'react';
import { Loader2 } from 'lucide-react';

/**
 * Button component - GPay styled buttons
 * @param {string} variant - 'primary', 'secondary', 'text'
 * @param {boolean} loading - Show loading spinner
 * @param {boolean} disabled - Disable button
 * @param {string} size - 'sm', 'md', 'lg'
 * @param {function} onClick - Click handler
 * @param {node} children - Button content
 */
const Button = ({
    variant = 'primary',
    loading = false,
    disabled = false,
    size = 'md',
    onClick,
    children,
    className = '',
    ...props
}) => {
    const baseClasses = 'font-sans font-semibold tracking-tight transition-all duration-300 touch-manipulation disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-3 overflow-hidden relative';

    const variantClasses = {
        primary: 'bg-orange-gradient text-white shadow-glow hover:scale-[1.02] active:scale-[0.98] border border-white/5',
        secondary: 'bg-white/5 backdrop-blur-md text-white border border-white/10 hover:bg-white/10 hover:scale-[1.02] active:scale-[0.98]',
        text: 'bg-transparent text-rage-orange hover:bg-white/5 active:scale-95'
    };

    const sizeClasses = {
        sm: 'px-4 py-2 text-[13px] rounded-xl h-10',
        md: 'px-6 py-3.5 text-[15px] rounded-[18px] h-14',
        lg: 'px-8 py-4.5 text-[16px] rounded-2xl h-[60px]'
    };

    return (
        <button
            className={`${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]} ${className}`}
            onClick={onClick}
            disabled={disabled || loading}
            {...props}
        >
            {/* Glossy Overlay for Primary */}
            {variant === 'primary' && (
                <div className="absolute inset-0 bg-gradient-to-tr from-white/0 via-white/5 to-white/10 pointer-events-none" />
            )}

            {loading ? (
                <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    <span className="opacity-80">Securing...</span>
                </>
            ) : (
                <span className="relative z-10">{children}</span>
            )}
        </button>
    );
};

export default Button;