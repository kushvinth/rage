/**
 * rageGuard SDK
 * ================
 * Phase 4: Security middleware for UPI applications.
 * 
 * This SDK provides:
 * - Shadow (Phantom) transaction protection against MITM attacks
 * - Device fingerprinting for fraud detection
 * - Session monitoring for behavioral analysis
 * - Automatic failover between MITM proxy and direct backend
 * 
 * Usage:
 *   import { rageGuard } from '@rage/guard-sdk';
 *   
 *   const guard = new rageGuard({ apiKey: 'your-key' });
 *   await guard.init();
 *   
 *   const result = await guard.secureTransfer({
 *     amount: 100,
 *     receiverUpi: 'bob@rage',
 *     note: 'Payment'
 *   });
 */

import { DeviceFingerprint } from './deviceFingerprint.js';
import { SessionMonitor } from './sessionMonitor.js';
import { PhantomProtection } from './phantomProtection.js';
import { APIClient } from './apiClient.js';

export class rageGuard {
    constructor(config = {}) {
        this.config = {
            apiKey: config.apiKey || null,
            baseUrl: config.baseUrl || 'http://localhost:8000',
            mitmUrl: config.mitmUrl || 'http://localhost:5000',
            enablePhantom: config.enablePhantom !== false,  // Default: true
            timeout: config.timeout || 5000,
            debug: config.debug || false
        };

        this.initialized = false;
        this.authToken = null;
        this.userSettings = null;

        // Core modules
        this.device = new DeviceFingerprint();
        this.session = new SessionMonitor();
        this.phantom = new PhantomProtection(this);
        this.api = new APIClient(this.config);
    }

    /**
     * Initialize the SDK
     * - Generates device fingerprint
     * - Starts session monitoring
     * - Registers device with backend
     */
    async init() {
        if (this.initialized) return this;

        this.log('Initializing rageGuard SDK...');

        // Generate device fingerprint
        await this.device.init();

        // Start session monitoring
        this.session.start();

        this.initialized = true;
        this.log('rageGuard SDK initialized');

        return this;
    }

    /**
     * Set authentication token
     * @param {string} token - JWT token from login
     */
    setAuthToken(token) {
        this.authToken = token;
        this.api.setAuthToken(token);
    }

    /**
     * Load user's security settings from backend
     */
    async loadUserSettings() {
        try {
            this.userSettings = await this.api.get('/users/me/settings');
            return this.userSettings;
        } catch (error) {
            this.log('Failed to load user settings:', error);
            return { shadow_protection_enabled: true };  // Default to protected
        }
    }

    /**
     * Execute a secure transfer with optional phantom protection
     * 
     * @param {Object} transferData - Transfer details
     * @param {number} transferData.amount - Amount to transfer
     * @param {string} transferData.receiverUpi - Recipient UPI ID
     * @param {string} [transferData.note] - Optional note
     * @returns {Promise<Object>} Transfer result
     */
    async secureTransfer(transferData) {
        if (!this.initialized) {
            throw new Error('rageGuard not initialized. Call init() first.');
        }

        // Load settings if not loaded
        if (!this.userSettings) {
            await this.loadUserSettings();
        }

        const deviceInfo = this.device.getInfo();
        const sessionData = this.session.getData();

        // Build UPI 2.0 compliant payload
        const payload = {
            amount: transferData.amount,
            receiver_upi_id: transferData.receiverUpi,
            note: transferData.note || '',
            device_info: deviceInfo,
            geo_location: await this.device.getGeoLocation(),
            payer_details: {
                upi_id: transferData.senderUpi || 'user@rage',
                name: transferData.senderName || 'User',
                account_type: 'SAVINGS'
            },
            ip_address: await this.device.getClientIP(),
            session_data: sessionData
        };

        // Check if phantom protection is enabled
        if (this.config.enablePhantom && this.userSettings?.shadow_protection_enabled) {
            return this.phantom.protectedTransfer(payload);
        } else {
            // Direct transfer without phantom verification
            return this.api.post('/transactions/transfer', payload);
        }
    }

    /**
     * Toggle shadow protection setting
     * @param {boolean} enabled - Whether to enable protection
     */
    async setShadowProtection(enabled) {
        const result = await this.api.put('/users/me/settings', {
            shadow_protection_enabled: enabled
        });
        this.userSettings = { ...this.userSettings, shadow_protection_enabled: enabled };
        return result;
    }

    /**
     * Register this device with the backend
     */
    async registerDevice() {
        const deviceInfo = this.device.getInfo();
        return this.api.post('/users/me/devices/register', deviceInfo);
    }

    /**
     * Get current protection status
     */
    getProtectionStatus() {
        return {
            initialized: this.initialized,
            shadowProtectionEnabled: this.userSettings?.shadow_protection_enabled ?? true,
            deviceRegistered: this.device.isRegistered(),
            sessionActive: this.session.isActive()
        };
    }

    /**
     * Internal logging
     */
    log(...args) {
        if (this.config.debug) {
            console.log('[rageGuard]', ...args);
        }
    }
}

// Export individual modules for advanced usage
export { DeviceFingerprint } from './deviceFingerprint.js';
export { SessionMonitor } from './sessionMonitor.js';
export { PhantomProtection } from './phantomProtection.js';
export { APIClient } from './apiClient.js';

// Default export
export default rageGuard;
