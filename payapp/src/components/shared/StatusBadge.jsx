import React from 'react';

/**
 * StatusBadge component - Shows transaction status
 * @param {string} status - 'success', 'pending', 'failed'
 */
const StatusBadge = ({ status, className = '' }) => {
    const statusConfig = {
        success: {
            text: 'Success',
            bgColor: 'bg-rage-success/10',
            borderColor: 'border-rage-success/20',
            textColor: 'text-rage-success',
            show: false
        },
        pending: {
            text: 'Pending',
            bgColor: 'bg-rage-orange/10',
            borderColor: 'border-rage-orange/20',
            textColor: 'text-rage-orange',
            show: true
        },
        failed: {
            text: 'Failed',
            bgColor: 'bg-rage-error/10',
            borderColor: 'border-rage-error/20',
            textColor: 'text-rage-error',
            show: true
        }
    };

    const config = statusConfig[status] || statusConfig.success;

    if (!config.show) return null;

    return (
        <div className={`inline-flex items-center px-2 py-0.5 rounded-full border ${config.bgColor} ${config.borderColor} ${className}`}>
            <span className={`text-[10px] font-bold uppercase tracking-wider ${config.textColor}`}>
                {config.text}
            </span>
        </div>
    );
};

export default StatusBadge;