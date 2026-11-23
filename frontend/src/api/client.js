import axios from 'axios';

/**
 * Centralized Axios client configured for secure session-based authentication.
 * 
 * Key Security Constraints:
 * 1. withCredentials: true ensures the browser automatically includes the secure
 *    HttpOnly 'session_token' cookie on all credentialed requests.
 * 2. Origin & Referer headers are strictly browser-controlled and are NOT manually set.
 * 3. 401 and 403 errors are decoupled: 401 signals session revocation/expiry and triggers
 *    re-authentication, while 403 signals an RBAC permission violation without clearing the session.
 */
const api = axios.create({
  baseURL: '/api',
  withCredentials: true,
  headers: {
    'Accept': 'application/json',
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

// Response interceptor for decoupled 401 and 403 handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const { response } = error;
    
    if (response) {
      if (response.status === 401) {
        // Session expired, revoked, or unauthenticated
        window.dispatchEvent(new CustomEvent('auth:unauthorized'));
      } else if (response.status === 403) {
        // Forbidden: Role permission failure or CSRF origin failure
        window.dispatchEvent(new CustomEvent('auth:forbidden', { detail: response.data?.detail || 'Access denied' }));
      }
    }
    
    return Promise.reject(error);
  }
);

export default api;
