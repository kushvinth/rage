import React from 'react';
import { formatCurrency } from '../../utils/formatCurrency';
import Button from '../shared/Button';

/**
 * PayButton component - Bottom payment CTA
 * @param {number} amount - Payment amount
 * @param {boolean} disabled - Disable button
 * @param {boolean} loading - Loading state
 * @param {function} onClick - Click handler
 */
const PayButton = ({ amount, disabled, loading, onClick }) => {
    return (
        <Button
            variant="primary"
            size="lg"
            disabled={disabled}
            loading={loading}
            onClick={onClick}
            className="w-full"
        >
            {!loading && `Pay ${formatCurrency(amount)}`}
        </Button>
    );
};

export default PayButton;
