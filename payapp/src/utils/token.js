/**
 * Token Management Service
 * Extracted to avoid circular dependencies between authService and api
 */

export const setToken = (token) => {
    localStorage.setItem('access_token', token);
};

export const getToken = () => {
    return localStorage.getItem('access_token');
};

export const removeToken = () => {
    localStorage.removeItem('access_token');
};

export const isAuthenticated = () => {
    return !!getToken();
};

export const getAuthToken = getToken; // Alias for consistency
