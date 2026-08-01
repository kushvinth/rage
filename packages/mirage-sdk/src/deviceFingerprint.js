/**
 * Device Fingerprint Module - rageGuard SDK
 * =============================================
 * Generates and manages device identifiers for UPI 2.0 compliance.
 */

export class DeviceFingerprint {
    constructor() {
        this.deviceId = null;
        this.simId = null;
        this.deviceModel = null;
        this.osVersion = null;
        this.appVersion = '1.0.0';
        this._initialized = false;
    }

    async init() {
        this.deviceId = this.getOrCreateDeviceId();
        this.simId = this.getOrCreateSimId();
        this.deviceModel = this.detectDeviceModel();
        this.osVersion = this.detectOSVersion();
        this._initialized = true;
    }

    /**
     * Generate or retrieve persistent device ID
     */
    getOrCreateDeviceId() {
        const stored = localStorage.getItem('rage_device_id');
        if (stored) return stored;

        const newId = this.generateDeviceId();
        localStorage.setItem('rage_device_id', newId);
        return newId;
    }

    /**
     * Generate device fingerprint from browser properties
     */
    generateDeviceId() {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        ctx.textBaseline = 'top';
        ctx.font = '14px Arial';
        ctx.fillText('rageGuard', 2, 2);

        const parts = [
            canvas.toDataURL(),
            `${screen.width}x${screen.height}x${screen.colorDepth}`,
            new Date().getTimezoneOffset(),
            navigator.language,
            navigator.platform,
            Array.from(navigator.plugins || []).map(p => p.name).join(',')
        ];

        let hash = 0;
        const str = parts.join('|');
        for (let i = 0; i < str.length; i++) {
            hash = ((hash << 5) - hash) + str.charCodeAt(i);
            hash = hash & hash;
        }

        const hex = Math.abs(hash).toString(16).padStart(16, '0').toUpperCase();
        return `MG-${hex.substring(0, 8)}-${hex.substring(8, 16)}`;
    }

    /**
     * Generate or retrieve SIM ID (ICCID format)
     */
    getOrCreateSimId() {
        const stored = localStorage.getItem('rage_sim_id');
        if (stored) return stored;

        const countryCode = '91';
        const issuerIds = ['01', '02', '03', '04', '05'];
        const issuerId = issuerIds[Math.floor(Math.random() * issuerIds.length)];
        const unique = Math.floor(Math.random() * 10000000000000).toString().padStart(13, '0');
        const newId = `89${countryCode}${issuerId}${unique}`;

        localStorage.setItem('rage_sim_id', newId);
        return newId;
    }

    /**
     * Detect device model from user agent
     */
    detectDeviceModel() {
        const ua = navigator.userAgent;

        const android = ua.match(/Android[^;]*;\s*([^)]+)/);
        if (android) return android[1].trim();

        const ios = ua.match(/(iPhone|iPad|iPod)\s*([^;)]+)/);
        if (ios) return `${ios[1]} ${ios[2]}`.trim();

        if (ua.includes('Mac')) return 'macOS Desktop';
        if (ua.includes('Windows')) return 'Windows Desktop';
        if (ua.includes('Linux')) return 'Linux Desktop';

        return 'Unknown Device';
    }

    /**
     * Detect OS version
     */
    detectOSVersion() {
        const ua = navigator.userAgent;

        const android = ua.match(/Android\s+([\d.]+)/);
        if (android) return `Android ${android[1]}`;

        const ios = ua.match(/OS\s+([\d_]+)/);
        if (ios) return `iOS ${ios[1].replace(/_/g, '.')}`;

        const mac = ua.match(/Mac OS X\s+([\d_.]+)/);
        if (mac) return `macOS ${mac[1].replace(/_/g, '.')}`;

        const win = ua.match(/Windows NT\s+([\d.]+)/);
        if (win) {
            const v = { '10.0': '10/11', '6.3': '8.1', '6.2': '8', '6.1': '7' };
            return `Windows ${v[win[1]] || win[1]}`;
        }

        return 'Unknown OS';
    }

    /**
     * Get geolocation with fallback
     */
    async getGeoLocation() {
        return new Promise((resolve) => {
            if (!navigator.geolocation) {
                resolve(this.getFallbackLocation());
                return;
            }

            navigator.geolocation.getCurrentPosition(
                (pos) => resolve({
                    latitude: pos.coords.latitude,
                    longitude: pos.coords.longitude,
                    accuracy: pos.coords.accuracy
                }),
                () => resolve(this.getFallbackLocation()),
                { timeout: 5000, maximumAge: 300000 }
            );
        });
    }

    getFallbackLocation() {
        return {
            latitude: 19.0760, // Mumbai Center (Deterministic)
            longitude: 72.8777,
            accuracy: 1000,
            source: 'fallback'
        };
    }

    /**
     * Get client IP address
     */
    async getClientIP() {
        try {
            const res = await fetch('https://api.ipify.org?format=json', { timeout: 3000 });
            const data = await res.json();
            return data.ip;
        } catch {
            return `127.0.0.1`; // Deterministic fallback
        }
    }

    /**
     * Get complete device info object
     */
    getInfo() {
        return {
            device_id: this.deviceId,
            sim_id: this.simId,
            device_model: this.deviceModel,
            app_version: this.appVersion,
            os_version: this.osVersion
        };
    }

    isRegistered() {
        return this._initialized && !!this.deviceId;
    }
}

export default DeviceFingerprint;
