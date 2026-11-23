import apiClient from './client';

/**
 * Parent Portal API service
 */
export const parentApi = {
  /**
   * Ward safety status, room info, academic details, and warden emergency contact
   */
  getChildOverview: async () => {
    const res = await apiClient.get('/parent/child-overview');
    return res.data;
  },

  /**
   * Child's gate telemetry and campus attendance history
   */
  getChildAttendance: async (limit = 20) => {
    const res = await apiClient.get('/parent/child-attendance', {
      params: { limit },
    });
    return res.data;
  },

  /**
   * Child's fee statements, payment invoices, and verified receipts
   */
  getChildFees: async () => {
    const res = await apiClient.get('/parent/child-fees');
    return res.data;
  },

  /**
   * Child's leave and gatepass applications
   */
  getChildLeaves: async () => {
    const res = await apiClient.get('/parent/child-leaves');
    return res.data;
  },

  /**
   * Grant parental consent / approval for a student leave request
   */
  submitLeaveConsent: async ({
    leave_type,
    start_date,
    end_date,
    reason,
    destination = 'Home Address',
  }) => {
    const res = await apiClient.post('/parent/leave-consent', {
      leave_type,
      start_date,
      end_date,
      reason,
      destination,
    });
    return res.data;
  },

  /**
   * List welfare inquiries submitted by parent
   */
  getWelfareConcerns: async () => {
    const res = await apiClient.get('/parent/welfare-concerns');
    return res.data;
  },

  /**
   * Submit student welfare inquiry or concern to administration
   */
  submitWelfareConcern: async ({ category, description, priority = 'Medium' }) => {
    const res = await apiClient.post('/parent/welfare-concerns', {
      category,
      description,
      priority,
    });
    return res.data;
  },
};

export default parentApi;
