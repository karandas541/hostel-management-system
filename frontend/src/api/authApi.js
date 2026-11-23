import api from './client';

/**
 * Authentication API Service mapping directly to FastAPI api/routers/auth.py
 */
export const authApi = {
  /**
   * Authenticate with username and password.
   * On success, FastAPI sets the HttpOnly session_token cookie.
   */
  async login(username, password) {
    const response = await api.post('/auth/login', { username, password });
    return response.data;
  },

  /**
   * Terminate active session and instruct backend to revoke server-side session
   * and delete the HttpOnly session cookie.
   */
  async logout() {
    const response = await api.post('/auth/logout');
    return response.data;
  },

  /**
   * Retrieve authoritative, database-verified details of the currently authenticated actor.
   */
  async getMe() {
    const response = await api.get('/auth/me');
    return response.data;
  },

  /**
   * Provision web credentials for a student resident (Warden/Admin/Owner only).
   */
  async createStudentCredentials(payload) {
    const response = await api.post('/auth/student-credentials', payload);
    return response.data;
  },
};

export default authApi;
