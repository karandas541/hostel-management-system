import apiClient from './client';

/**
 * Mess Manager API service
 */
export const messApi = {
  /**
   * Retrieve mess KPIs, daily meal headcount projection, low stock count
   */
  getStats: async () => {
    const res = await apiClient.get('/mess/stats');
    return res.data;
  },

  /**
   * Get weekly 7-day mess menu schedule
   */
  getMenu: async () => {
    const res = await apiClient.get('/mess/menu');
    return res.data;
  },

  /**
   * Get menu for a specific day of the week
   * @param {string} day (e.g. 'Monday', 'Tuesday', etc.)
   */
  getDayMenu: async (day) => {
    const res = await apiClient.get(`/mess/menu/${day}`);
    return res.data;
  },

  /**
   * Update meals (Breakfast, Lunch, Snacks, Dinner) for a given day
   * @param {string} day
   * @param {Object} data { breakfast, lunch, snacks, dinner }
   */
  updateDayMenu: async (day, data) => {
    const res = await apiClient.put(`/mess/menu/${day}`, data);
    return res.data;
  },

  /**
   * Reset weekly mess menu back to system defaults
   */
  resetMenu: async () => {
    const res = await apiClient.post('/mess/menu/reset');
    return res.data;
  },

  /**
   * Broadcast today's menu notice to students and staff
   * @param {string} dayOfWeek
   */
  broadcastMenu: async (dayOfWeek) => {
    const res = await apiClient.post('/mess/menu/broadcast', { day_of_week: dayOfWeek });
    return res.data;
  },

  /**
   * List mess ration and ingredient stock items
   */
  getInventory: async () => {
    const res = await apiClient.get('/mess/inventory');
    return res.data;
  },

  /**
   * Add a new ingredient / stock item to mess inventory
   * @param {Object} data { item_name, category, current_stock, unit, min_threshold, cost_per_unit, supplier_name, remarks }
   */
  addInventoryItem: async (data) => {
    const res = await apiClient.post('/mess/inventory', data);
    return res.data;
  },

  /**
   * Update current stock level for an inventory item
   * @param {number} itemId
   * @param {number} newStock
   */
  updateInventoryStock: async (itemId, newStock) => {
    const res = await apiClient.patch(`/mess/inventory/${itemId}/stock`, { new_stock: newStock });
    return res.data;
  },

  /**
   * Delete an item from mess inventory
   * @param {number} itemId
   */
  deleteInventoryItem: async (itemId) => {
    const res = await apiClient.delete(`/mess/inventory/${itemId}`);
    return res.data;
  },

  /**
   * List meal ratings and feedback from students
   */
  getFeedback: async () => {
    const res = await apiClient.get('/mess/feedback');
    return res.data;
  },

  /**
   * List special medical or fasting diets registered for students
   */
  getSpecialDiets: async () => {
    const res = await apiClient.get('/mess/special-diets');
    return res.data;
  },

  /**
   * Register special dietary needs for a student
   * @param {Object} data { student_id, student_name, room_number, diet_type, reason, start_date, end_date }
   */
  addSpecialDiet: async (data) => {
    const res = await apiClient.post('/mess/special-diets', data);
    return res.data;
  },
};

export default messApi;
