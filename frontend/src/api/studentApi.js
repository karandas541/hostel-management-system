import apiClient from './client';

/**
 * Student Portal API service
 */
export const studentApi = {
  /**
   * Complete student dashboard overview: profile summary, room, dues, attendance, complaints
   */
  getDashboard: async () => {
    const res = await apiClient.get('/student/dashboard');
    return res.data;
  },

  /**
   * Detailed personal student profile
   */
  getProfile: async () => {
    const res = await apiClient.get('/student/profile');
    return res.data;
  },

  /**
   * Fee statements, dues, and payment transaction history
   */
  getFees: async () => {
    const res = await apiClient.get('/student/fees');
    return res.data;
  },

  /**
   * Personal attendance log history
   */
  getAttendance: async () => {
    const res = await apiClient.get('/student/attendance');
    return res.data;
  },

  /**
   * List complaints lodged by student
   */
  getComplaints: async () => {
    const res = await apiClient.get('/student/complaints');
    return res.data;
  },

  /**
   * Lodge a new maintenance or hostel complaint
   */
  lodgeComplaint: async ({ category, description, priority = 'Medium' }) => {
    const res = await apiClient.post('/student/complaints', {
      category,
      description,
      priority,
    });
    return res.data;
  },

  /**
   * History of student leave and outpass requests
   */
  getLeaves: async () => {
    const res = await apiClient.get('/student/leaves');
    return res.data;
  },

  /**
   * Apply for outpass or vacation leave
   */
  applyLeave: async ({
    leave_type,
    start_date,
    end_date,
    reason,
    destination_address = 'Home',
    parent_contact = null,
  }) => {
    const res = await apiClient.post('/student/leaves', {
      leave_type,
      start_date,
      end_date,
      reason,
      destination_address,
      parent_contact,
    });
    return res.data;
  },

  /**
   * Weekly mess dining schedule
   */
  getMessMenu: async () => {
    const res = await apiClient.get('/student/mess-menu');
    return res.data;
  },
};

export default studentApi;
