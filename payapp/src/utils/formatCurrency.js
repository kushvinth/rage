/**
 * Format amount in Indian currency format
 * @param {number} amount - Amount to format
 * @param {boolean} showSymbol - Whether to show ₹ symbol
 * @param {string} type - 'sent' or 'received' for prefix
 * @returns {string} Formatted currency string
 */
export const formatCurrency = (amount, showSymbol = true, type = null) => {
    const formatted = new Intl.NumberFormat('en-IN', {
        maximumFractionDigits: 0,
    }).format(amount);

    let prefix = '';
    if (type === 'sent') prefix = '-';
    if (type === 'received') prefix = '+';

    if (showSymbol) {
        return `${prefix}₹${formatted}`;
    }

    return `${prefix}${formatted}`;
};

/**
 * Parse formatted currency string to number
 * @param {string} formattedAmount - Formatted amount string
 * @returns {number} Parsed number
 */
export const parseCurrency = (formattedAmount) => {
    return parseInt(formattedAmount.replace(/[₹,\s]/g, ''), 10) || 0;
};
