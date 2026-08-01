import { rageGuard } from '@rage/guard-sdk';
import { getAuthToken } from './token';

/**
 * Payment API Layer
 * =================
 * Wraps rageGuard SDK for the white-label application.
 * This file verifies that the SDK is being correctly consumed.
 */

// Initialize global SDK instance
// In a real app, this might be in a Context or Singleton service
const guard = new rageGuard({
    baseUrl: import.meta.env.VITE_API_BACKEND || 'http://localhost:8000',
    mitmUrl: import.meta.env.VITE_API_MITM || 'http://localhost:5000',
    debug: true
});

// Initialize on load
guard.init().catch(console.error);

/**
 * Send payment using rageGuard SDK
 * 
 * This delegates ALL security logic (fingerprinting, session tracking,
 * phantom creation, API failover) to the SDK.
 */
export const sendPayment = async (paymentData) => {
    // Ensure SDK has the latest auth token
    const token = getAuthToken();
    if (token) {
        guard.setAuthToken(token);
    }

    try {
        // Init if needed (idempotent)
        await guard.init();

        // Use SDK to execute secure transfer
        const result = await guard.secureTransfer({
            amount: parseFloat(paymentData.amount),
            receiverUpi: paymentData.payee.upi,
            note: paymentData.note,
            senderUpi: paymentData.senderUpi,
            senderName: paymentData.senderName
        });

        return {
            success: result.success,
            transaction: result.transaction,
            data: result,
            upiRef: result.transaction?.reference_id || 'UNKNOWN',
            mitmDetected: result.mitm_detected || false,
            attackerUpi: result.attacker_upi
        };

    } catch (error) {
        console.error('SDK Payment Failed:', error);
        throw error;
    }
};

/**
 * Get user security settings via SDK
 */
export const getUserSettings = async () => {
    const token = getAuthToken();
    if (token) guard.setAuthToken(token);

    // Use private API client access or creating a dedicated method for settings in SDK
    // For now, we expose loadUserSettings in SDK
    return await guard.loadUserSettings();
};

/**
 * Update security settings via SDK
 */
export const updateUserSettings = async (settings) => {
    const token = getAuthToken();
    if (token) guard.setAuthToken(token);

    if (settings.shadow_protection_enabled !== undefined) {
        return await guard.setShadowProtection(settings.shadow_protection_enabled);
    }

    // For other settings, fall back to direct API via SDK client
    return await guard.api.put('/users/me/settings', settings);
};

/**
 * Register device via SDK
 */
export const registerDevice = async () => {
    const token = getAuthToken();
    if (token) guard.setAuthToken(token);

    await guard.init();
    return await guard.registerDevice();
};
