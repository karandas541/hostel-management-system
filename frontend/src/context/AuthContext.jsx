import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import authApi from '../api/authApi';
import { ROLE_DASHBOARD_ROUTES } from '../utils/constants';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [forbiddenMessage, setForbiddenMessage] = useState(null);

  /**
   * Check for an existing valid session by calling /api/auth/me.
   * The browser automatically dispatches the HttpOnly session_token cookie.
   */
  const checkAuth = useCallback(async () => {
    try {
      setLoading(true);
      const data = await authApi.getMe();
      if (data && data.status === 'success' && data.user) {
        setUser(data.user);
        setError(null);
      } else {
        setUser(null);
      }
    } catch (err) {
      // 401 is normal when visitor is not logged in yet
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    checkAuth();

    // Event listener for backend 401 (Session revoked or expired)
    const handleUnauthorized = () => {
      setUser(null);
    };

    // Event listener for backend 403 (Forbidden RBAC violation)
    const handleForbidden = (event) => {
      setForbiddenMessage(event.detail);
      // Auto-clear notification after 5 seconds
      setTimeout(() => setForbiddenMessage(null), 5000);
    };

    window.addEventListener('auth:unauthorized', handleUnauthorized);
    window.addEventListener('auth:forbidden', handleForbidden);

    return () => {
      window.removeEventListener('auth:unauthorized', handleUnauthorized);
      window.removeEventListener('auth:forbidden', handleForbidden);
    };
  }, [checkAuth]);

  /**
   * Log in user with credentials.
   * Sets HttpOnly session cookie on the browser and updates user state.
   */
  const login = async (username, password) => {
    try {
      setError(null);
      const result = await authApi.login(username, password);
      if (result && result.status === 'success' && result.user) {
        setUser(result.user);
        return { success: true, user: result.user };
      }
      throw new Error(result.message || 'Login failed');
    } catch (err) {
      const message = err.response?.data?.detail || err.message || 'Authentication failed';
      setError(message);
      return { success: false, error: message };
    }
  };

  /**
   * Terminate active session.
   * Revokes session on backend, clears cookie, and resets client state.
   */
  const logout = async () => {
    try {
      await authApi.logout();
    } catch (err) {
      console.warn('Logout request completed with error or already expired:', err);
    } finally {
      setUser(null);
      setError(null);
    }
  };

  const getDashboardRoute = () => {
    if (!user || !user.role) return '/login';
    return ROLE_DASHBOARD_ROUTES[user.role] || '/login';
  };

  const value = {
    user,
    role: user?.role || null,
    isAuthenticated: !!user,
    loading,
    error,
    forbiddenMessage,
    login,
    logout,
    checkAuth,
    getDashboardRoute,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
