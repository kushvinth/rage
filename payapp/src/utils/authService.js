/**
 * Auth Service - Handles authentication API calls
 * 
 * 🔮 PHANTOM DETECTION SYSTEM:
 * - Tries MITM proxy first (if running) → Enables attack demo
 * - Falls back to direct backend → Normal operation
 * - Phantom detection catches tampering at backend level
 */

// Import SDK Modules
import { APIClient } from '@rage/guard-sdk';
import { sendPayment } from './api';
import { setToken, getToken, removeToken, isAuthenticated } from './token';


// Initialize API Client
const apiClient = new APIClient({
    baseUrl: import.meta.env.VITE_API_BACKEND || 'http://localhost:8000',
    mitmUrl: import.meta.env.VITE_API_MITM || 'http://localhost:5000',
    debug: true
});

const apiCall = async (endpoint, options = {}) => {
    // APIClient returns PARSED DATA directly and throws specific errors
    return apiClient.request(endpoint, options);
};

// Re-export token management for compatibility
export { setToken, getToken, removeToken, isAuthenticated };

/**
 * Get auth headers
 */
export const getAuthHeaders = () => {
    const token = getToken();
    return {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    };
};

/**
 * Sign up a new user
 */
export const signup = async (userData) => {
    console.log('📤 [AUTH] Signup request');
    return await apiCall('/auth/signup', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
    });
};

/**
 * Login user
 */
export const login = async (email, password) => {
    console.log('📤 [AUTH] Login request:', email);
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const data = await apiCall('/auth/token', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: formData
    });

    setToken(data.access_token);
    console.log('✅ [AUTH] Login successful');
    return data;
};

/**
 * Logout user
 */
export const logout = () => {
    console.log('📤 [AUTH] Logout');
    removeToken();
};

/**
 * Get current user profile
 */
export const getMe = async () => {
    console.log('📤 [USER] Fetching profile');
    try {
        return await apiCall('/users/me', {
            headers: getAuthHeaders()
        });
    } catch (error) {
        if (error.status === 401) {
            removeToken();
            throw new Error('Session expired');
        }
        throw error;
    }
};

/**
 * Verify UPI PIN
 */
export const verifyPIN = async (pin) => {
    console.log('📤 [AUTH] Verifying PIN');
    return await apiCall('/auth/verify-pin', {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ pin })
    });
};

/**
 * Get transaction history
 */
export const getTransactionHistory = async () => {
    console.log('📤 [TX] Fetching transaction history');
    return await apiCall('/transactions/history', {
        headers: getAuthHeaders()
    });
};

/**
 * Get contacts
 */
export const getContacts = async () => {
    console.log('📤 [CONTACTS] Fetching contacts');
    return await apiCall('/contacts', {
        headers: getAuthHeaders()
    });
};

/**
 * Add contact
 */
export const addContact = async (contactData) => {
    console.log('📤 [CONTACTS] Adding contact:', contactData.name);
    return await apiCall('/contacts', {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(contactData)
    });
};

/**
 * Transfer money
 * ⚠️ THIS IS THE ENDPOINT THAT GETS INTERCEPTED BY MITM
 */
export const transferMoney = async (transferData) => {
    console.log('═'.repeat(60));
    console.log('💰 [TRANSFER] Initiating payment');
    console.log('   Recipient:', transferData.receiverUpiId);
    console.log('   Amount: ₹' + transferData.amount);
    console.log('═'.repeat(60));

    const result = await apiCall('/transactions/transfer', {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
            amount: transferData.amount,
            receiver_upi_id: transferData.receiverUpiId,
            note: transferData.note || ''
        })
    });

    console.log('✅ [TRANSFER] Response received:', result);
    return result;
};

export const protectedTransfer = async (transferData) => {
    // Delegate to SDK-wrapped API
    return await sendPayment({
        amount: transferData.amount,
        payee: { upi: transferData.receiverUpiId },
        note: transferData.note,
        senderUpi: transferData.senderUpi,     // Ensure these are passed
        senderName: transferData.senderName
    });
};

/**
 * Lookup user by UPI ID
 */
export const lookupByUPI = async (upiId) => {
    return await apiCall(`/users/lookup-upi/${encodeURIComponent(upiId)}`, {
        headers: getAuthHeaders()
    });
};

/**
 * Lookup user by phone
 */
export const lookupByPhone = async (phone) => {
    return await apiCall(`/users/lookup/${encodeURIComponent(phone)}`, {
        headers: getAuthHeaders()
    });
};