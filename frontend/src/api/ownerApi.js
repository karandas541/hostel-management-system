import apiClient from './client';

/**
 * Owner / Executive Director API service
 */
export const ownerApi = {
  /**
   * Executive financial & occupancy metrics (KPIs, profit, revenue, dues, category breakdown)
   */
  getFinancialMetrics: async () => {
    const res = await apiClient.get('/owner/financial-metrics');
    return res.data;
  },

  /**
   * Operational expenses ledger
   */
  getExpenses: async () => {
    const res = await apiClient.get('/owner/expenses');
    return res.data;
  },

  /**
   * Record operational expense
   */
  addExpense: async (expenseData) => {
    const res = await apiClient.post('/owner/expenses', expenseData);
    return res.data;
  },

  /**
   * Delete operational expense
   */
  deleteExpense: async (expenseId) => {
    const res = await apiClient.delete(`/owner/expenses/${expenseId}`);
    return res.data;
  },

  /**
   * List warden staff accounts
   */
  getWardens: async () => {
    const res = await apiClient.get('/owner/wardens');
    return res.data;
  },

  /**
   * List security guard staff accounts
   */
  getGuards: async () => {
    const res = await apiClient.get('/owner/guards');
    return res.data;
  },

  /**
   * Toggle staff active status (wardens/guards)
   */
  toggleWardenStatus: async (wardenId, isActive) => {
    const res = await apiClient.post(`/owner/wardens/${wardenId}/toggle-status`, { is_active: isActive });
    return res.data;
  },

  toggleGuardStatus: async (guardId, isActive) => {
    const res = await apiClient.post(`/owner/guards/${guardId}/toggle-status`, { is_active: isActive });
    return res.data;
  },

  /**
   * Facility maintenance work orders
   */
  getMaintenanceTasks: async () => {
    const res = await apiClient.get('/owner/maintenance-tasks');
    return res.data;
  },

  /**
   * System administrative audit logs
   */
  getAuditLogs: async (limit = 50) => {
    const res = await apiClient.get('/owner/audit-logs', { params: { limit } });
    return res.data;
  },

  /**
   * Broadcast executive notice to campus
   */
  broadcastNotice: async (title, message) => {
    const res = await apiClient.post('/owner/broadcast-notice', { title, message });
    return res.data;
  },
};

export default ownerApi;
