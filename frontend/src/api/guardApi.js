import apiClient from './client';

/**
 * Security Guard Desk API service
 */
export const guardApi = {
  /**
   * Retrieve security gate statistics (inside, outside, active visitors)
   */
  getStats: async () => {
    const res = await apiClient.get('/guard/stats');
    return res.data;
  },

  /**
   * List students currently checked out of the hostel
   */
  getStudentsOutside: async () => {
    const res = await apiClient.get('/guard/students-outside');
    return res.data;
  },

  /**
   * Lookup student directory for gate verification
   */
  lookupStudents: async () => {
    const res = await apiClient.get('/guard/students-lookup');
    return res.data;
  },

  /**
   * Record student entry or exit through hostel gate
   * @param {Object} data { student_code, action: 'IN' | 'OUT', remarks }
   */
  recordGateMovement: async (data) => {
    const res = await apiClient.post('/guard/gate-movement', data);
    return res.data;
  },

  /**
   * List visitor logs and passes
   * @param {string} statusFilter 'All' | 'Active' | 'Checked Out'
   */
  getVisitors: async (statusFilter = 'All') => {
    const res = await apiClient.get('/guard/visitors', {
      params: { status_filter: statusFilter }
    });
    return res.data;
  },

  /**
   * Register incoming guest/visitor entry
   * @param {Object} data { visitor_name, visitor_phone, purpose, student_code, vehicle_number, id_proof_type, remarks }
   */
  recordVisitor: async (data) => {
    const res = await apiClient.post('/guard/visitors', data);
    return res.data;
  },

  /**
   * Mark visitor exit and close gate pass
   * @param {number} visitorId
   */
  exitVisitor: async (visitorId) => {
    const res = await apiClient.post(`/guard/visitors/${visitorId}/exit`);
    return res.data;
  },

  /**
   * List logged security incidents
   */
  getIncidents: async () => {
    const res = await apiClient.get('/guard/incidents');
    return res.data;
  },

  /**
   * Log a gate incident or rule violation
   * @param {Object} data { incident_type, description, student_code, severity }
   */
  recordIncident: async (data) => {
    const res = await apiClient.post('/guard/incidents', data);
    return res.data;
  },

  /**
   * Record courier parcel receipt for student
   * @param {Object} data { student_code, courier_name, package_type }
   */
  recordDelivery: async (data) => {
    const res = await apiClient.post('/guard/deliveries', data);
    return res.data;
  },

  /**
   * Retrieve guard desk handover and shift notes
   */
  getShiftNotes: async () => {
    const res = await apiClient.get('/guard/shift-notes');
    return res.data;
  },

  /**
   * Save handover note for next security shift
   * @param {Object} data { note_text }
   */
  addShiftNote: async (data) => {
    const res = await apiClient.post('/guard/shift-notes', data);
    return res.data;
  },
};

export default guardApi;
