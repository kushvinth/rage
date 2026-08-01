import React from 'react';

/**
 * Card component - GPay styled container
 * @param {node} children - Card content
 * @param {boolean} clickable - Whether card is clickable
 * @param {function} onClick - Click handler
 * @param {string} padding - 'sm', 'md', 'lg'
 * @param {string} radius - 'sm' (8px), 'lg' (16px)
 */
const Card = ({
    children,
    clickable = false,
    onClick,
    padding = 'md',
    radius = 'sm',
    className = '',
    ...props
}) => {
    const baseClasses = 'bg-white';

    const paddingClasses = {
        sm: 'p-3',
        md: 'p-4',
        lg: 'p-5'
    };

    const radiusClasses = {
        sm: 'rounded-lg',
        lg: 'rounded-2xl'
    };

    const clickableClasses = clickable
        ? 'cursor-pointer hover:shadow-md transition-shadow duration-200 ripple-container active:scale-[0.98]'
        : '';

    const shadowClass = 'shadow-gpay-card';

    return (
        <div
            className={`${baseClasses} ${paddingClasses[padding]} ${radiusClasses[radius]} ${shadowClass} ${clickableClasses} ${className}`}
            onClick={clickable ? onClick : undefined}
            {...props}
        >
            {children}
        </div>
    );
};

export default Card;
