import { useState } from 'react';
import { sendPayment } from '../utils/api';

/**
 * usePayment hook - Manages payment flow state
 */
export const usePayment = () => {
    const [status, setStatus] = useState('idle'); // 'idle', 'loading', 'success', 'error'
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const processPayment = async (paymentData) => {
        setStatus('loading');
        setError(null);

        try {
            // Simulate network delay for demo
            await new Promise(resolve => setTimeout(resolve, 1500));

            const response = await sendPayment(paymentData);

            setStatus('success');
            setResult(response);

            return response;
        } catch (err) {
            setStatus('error');
            setError(err.message);
            throw err;
        }
    };

    const reset = () => {
        setStatus('idle');
        setResult(null);
        setError(null);
    };

    return {
        status,
        result,
        error,
        processPayment,
        reset,
        isLoading: status === 'loading',
        isSuccess: status === 'success',
        isError: status === 'error'
    };
};