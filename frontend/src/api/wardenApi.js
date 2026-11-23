import apiClient from './client';

/**
 * Normalizers for tuple responses from legacy SQLite service queries
 */
export function normalizeRoom(r) {
  if (!r) return null;
  if (Array.isArray(r)) {
    return {
      id: r[0],
      room_number: String(r[1] ?? ''),
      floor: r[2] ?? 0,
      capacity: r[3] ?? 0,
      occupied_beds: r[4] ?? 0,
      available_beds: r[5] ?? 0,
      status: r[6] || 'Available',
      room_type: r[7] || 'Standard',
      block: r[8] || 'Block A',
    };
  }
  return r;
}

export function normalizeComplaint(c) {
  if (!c) return null;
  if (Array.isArray(c)) {
    return {
      id: c[0],
      student_id: c[1] || '',
      student_name: c[2] || '',
      category: c[3] || 'General',
      description: c[4] || '',
      priority: c[5] || 'Medium',
      status: c[6] || 'Pending',
      assigned_staff: c[7] || '',
      created_at: c[8] || '',
      resolved_at: c[9] || null,
      resolution_remarks: c[10] || '',
    };
  }
  return c;
}

export function normalizeLeave(l) {
  if (!l) return null;
  if (Array.isArray(l)) {
    return {
      id: l[0],
      student_id: l[1] || '',
      student_name: l[2] || '',
      leave_type: l[3] || 'Outpass',
      start_date: l[4] || '',
      end_date: l[5] || '',
      total_days: l[6] ?? 1,
      reason: l[7] || '',
      destination_address: l[8] || '',
      parent_contact: l[9] || '',
      status: l[10] || 'Pending',
      departure_time: l[11] || null,
      return_time: l[12] || null,
      created_at: l[13] || '',
      room_number: l[14] || '',
      phone: l[15] || '',
    };
  }
  return l;
}

export function normalizeAttendance(a) {
  if (!a) return null;
  if (Array.isArray(a)) {
    return {
      id: a[0],
      student_id: a[1] || '',
      student_name: a[2] || '',
      entry_time: a[3] || null,
      exit_time: a[4] || null,
      attendance_date: a[5] || '',
    };
  }
  return a;
}

export function normalizeAllocation(al) {
  if (!al) return null;
  if (Array.isArray(al)) {
    return {
      id: al[0],
      student_id: al[1] || '',
      student_name: al[2] || '',
      room_number: al[3] || '',
      floor: al[4] ?? 0,
      bed_number: al[5] ?? '',
      allocated_at: al[6] || '',
    };
  }
  return al;
}

/**
 * Warden / Administrator API service
 */
export const wardenApi = {
  /**
   * List all rooms with occupancy and available beds
   */
  getRooms: async () => {
    const res = await apiClient.get('/warden/rooms');
    const raw = res.data?.data || [];
    return raw.map(normalizeRoom);
  },

  /**
   * List all registered student profiles
   */
  getStudents: async () => {
    const res = await apiClient.get('/warden/students');
    return res.data?.data || [];
  },

  /**
   * List room allocations
   */
  getAllocations: async () => {
    const res = await apiClient.get('/warden/allocations');
    const raw = res.data?.data || [];
    return raw.map(normalizeAllocation);
  },

  /**
   * Today's attendance entries
   */
  getTodayAttendance: async () => {
    const res = await apiClient.get('/warden/attendance/today');
    const raw = res.data?.data || [];
    return raw.map(normalizeAttendance);
  },

  /**
   * All attendance records
   */
  getAllAttendance: async () => {
    const res = await apiClient.get('/warden/attendance/all');
    const raw = res.data?.data || [];
    return raw.map(normalizeAttendance);
  },

  /**
   * List all student complaints
   */
  getComplaints: async () => {
    const res = await apiClient.get('/warden/complaints');
    const raw = res.data?.data || [];
    return raw.map(normalizeComplaint);
  },

  /**
   * List all student leaves
   */
  getLeaves: async (statusFilter = 'All') => {
    const res = await apiClient.get('/warden/leaves', {
      params: { status_filter: statusFilter },
    });
    const raw = res.data?.data || [];
    return raw.map(normalizeLeave);
  },

  /**
   * Assign complaint to staff
   */
  assignComplaint: async (complaintId, assignedStaff) => {
    const res = await apiClient.patch(`/warden/complaints/${complaintId}/assign`, {
      assigned_staff: assignedStaff,
    });
    return res.data;
  },

  /**
   * Resolve complaint
   */
  resolveComplaint: async (complaintId, resolutionRemarks) => {
    const res = await apiClient.patch(`/warden/complaints/${complaintId}/resolve`, {
      resolution_remarks: resolutionRemarks,
    });
    return res.data;
  },

  /**
   * Approve or reject student leave
   */
  updateLeaveStatus: async (leaveId, newStatus) => {
    const res = await apiClient.patch(`/warden/leaves/${leaveId}/status`, {
      status: newStatus,
    });
    return res.data;
  },
};

export default wardenApi;
