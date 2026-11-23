import apiClient from './client';

/**
 * Accountant API service
 */
export const accountantApi = {
  /**
   * Retrieve fee collections, dues, and payment metrics
   */
  getSummary: async () => {
    const res = await apiClient.get('/accountant/summary');
    return res.data;
  },

  /**
   * Retrieve list of students with outstanding dues
   */
  getDefaulters: async () => {
    const res = await apiClient.get('/accountant/defaulters');
    return res.data;
  },

  /**
   * List all student fee records
   */
  getFees: async () => {
    const res = await apiClient.get('/accountant/fees');
    return res.data;
  },

  /**
   * Assign a new fee invoice to a student
   * @param {Object} data { student_id, amount, due_date }
   */
  assignFee: async (data) => {
    const res = await apiClient.post('/accountant/assign-fee', data);
    return res.data;
  },

  /**
   * Process a fee payment and generate receipt
   * @param {Object} data { fee_id, amount, payment_mode, receipt_number }
   */
  collectPayment: async (data) => {
    const res = await apiClient.post('/accountant/collect-payment', data);
    return res.data;
  },

  /**
   * List all payment collection receipts
   */
  getReceipts: async () => {
    const res = await apiClient.get('/accountant/receipts');
    return res.data;
  },

  /**
   * Send payment reminder notices to all fee defaulters
   */
  sendReminders: async () => {
    const res = await apiClient.post('/accountant/send-reminders');
    return res.data;
  },
};

export default accountantApi;
