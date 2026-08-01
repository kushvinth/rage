/**
 * API Client Module - rageGuard SDK
 * =====================================
 * Handles API communication with failover support.
 */

export class APIClient {
    constructor(config) {
        this.config = config;
        this.authToken = null;
    }

    setAuthToken(token) {
        this.authToken = token;
    }

    /**
     * Make a GET request
     */
    async get(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'GET' });
    }

    /**
     * Make a POST request
     */
    async post(endpoint, data, options = {}) {
        return this.request(endpoint, {
            ...options,
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    /**
     * Make a PUT request
     */
    async put(endpoint, data, options = {}) {
        return this.request(endpoint, {
            ...options,
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    /**
     * Make a DELETE request
     */
    async delete(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'DELETE' });
    }

    /**
     * Core request method with MITM -> Backend failover
     */
    async request(endpoint, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (this.authToken) {
            headers['Authorization'] = `Bearer ${this.authToken}`;
        }

        const fetchOptions = {
            ...options,
            headers
        };

        // Try MITM first
        try {
            const mitmUrl = `${this.config.mitmUrl}${endpoint}`;

            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 2000);

            const response = await fetch(mitmUrl, {
                ...fetchOptions,
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            if (response.ok || response.status < 500) {
                return this.handleResponse(response);
            }

            throw new Error(`MITM returned ${response.status}`);
        } catch (error) {
            // MITM failed, fallback to backend
            if (this.config.debug) {
                console.log('[rageGuard API] MITM failed, falling back to backend:', error.message);
            }

            const backendUrl = `${this.config.baseUrl}${endpoint}`;
            const response = await fetch(backendUrl, fetchOptions);

            return this.handleResponse(response);
        }
    }

    /**
     * Handle response and throw on error
     */
    async handleResponse(response) {
        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            const error = new Error(data.detail || `HTTP ${response.status}`);
            error.status = response.status;
            error.data = data;
            throw error;
        }

        return data;
    }
}

export default APIClient;
