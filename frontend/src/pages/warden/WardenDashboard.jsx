import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { wardenApi } from '../../api/wardenApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  Users,
  Building2,
  Bed,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Calendar,
  FileText,
  UserCheck,
  DoorOpen,
  ArrowUpRight,
  ArrowDownLeft,
  XCircle,
  RefreshCw,
  Activity,
  Layers,
  ChevronRight,
  Send,
} from 'lucide-react';

export default function WardenDashboard() {
  const [rooms, setRooms] = useState([]);
  const [students, setStudents] = useState([]);
  const [todayAttendance, setTodayAttendance] = useState([]);
  const [complaints, setComplaints] = useState([]);
  const [leaves, setLeaves] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Quick Action States
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  const [resolveRemarks, setResolveRemarks] = useState('');

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [roomsData, studentsData, attData, complaintsData, leavesData] = await Promise.all([
        wardenApi.getRooms(),
        wardenApi.getStudents(),
        wardenApi.getTodayAttendance(),
        wardenApi.getComplaints(),
        wardenApi.getLeaves('All'),
      ]);

      setRooms(roomsData || []);
      setStudents(studentsData || []);
      setTodayAttendance(attData || []);
      setComplaints(complaintsData || []);
      setLeaves(leavesData || []);
    } catch (err) {
      console.error('Failed to load warden dashboard:', err);
      setError(err?.response?.data?.detail || 'Failed to load warden operational data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Derived Statistics
  const studentStats = useMemo(() => {
    const total = students.length;
    const active = students.filter((s) => (s.status || '').toLowerCase() === 'active').length;
    const allocated = students.filter((s) => s.room_number).length;
    const unallocated = total - allocated;
    return { total, active, allocated, unallocated };
  }, [students]);

  const roomStats = useMemo(() => {
    const totalRooms = rooms.length;
    const totalCapacity = rooms.reduce((acc, r) => acc + (r.capacity || 0), 0);
    const occupiedBeds = rooms.reduce((acc, r) => acc + (r.occupied_beds || 0), 0);
    const availableBeds = rooms.reduce((acc, r) => acc + (r.available_beds || 0), 0);
    const occupancyRate = totalCapacity > 0 ? Math.round((occupiedBeds / totalCapacity) * 100) : 0;

    const fullRooms = rooms.filter((r) => r.status === 'Occupied').length;
    const partialRooms = rooms.filter((r) => r.status === 'Partially Occupied').length;
    const emptyRooms = rooms.filter((r) => r.status === 'Available').length;

    return { totalRooms, totalCapacity, occupiedBeds, availableBeds, occupancyRate, fullRooms, partialRooms, emptyRooms };
  }, [rooms]);

  const pendingComplaints = useMemo(() => {
    return complaints.filter((c) => (c.status || '').toLowerCase() === 'pending');
  }, [complaints]);

  const pendingLeaves = useMemo(() => {
    return leaves.filter((l) => (l.status || '').toLowerCase() === 'pending');
  }, [leaves]);

  // Synthesize Live Recent Activities from Real API Streams
  const recentActivities = useMemo(() => {
    const activities = [];

    // 1. Today's attendance events
    todayAttendance.slice(0, 5).forEach((att) => {
      activities.push({
        id: `att-${att.id}`,
        type: 'attendance',
        title: `${att.student_name} (${att.student_id}) recorded attendance`,
        time: att.entry_time || att.exit_time || att.attendance_date,
        badge: att.entry_time ? 'Entry' : 'Exit',
        badgeColor: att.entry_time ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800',
        timestamp: new Date(att.entry_time || att.exit_time || att.attendance_date).getTime() || 0,
      });
    });

    // 2. Recent Complaints
    complaints.slice(0, 5).forEach((c) => {
      activities.push({
        id: `comp-${c.id}`,
        type: 'complaint',
        title: `Complaint #${c.id}: ${c.category} - "${c.description?.slice(0, 45)}"`,
        time: c.created_at,
        badge: c.status,
        badgeColor:
          c.status === 'Resolved'
            ? 'bg-emerald-100 text-emerald-800'
            : c.status === 'In Progress'
            ? 'bg-amber-100 text-amber-800'
            : 'bg-rose-100 text-rose-800',
        timestamp: new Date(c.created_at).getTime() || 0,
      });
    });

    // 3. Recent Leaves
    leaves.slice(0, 5).forEach((l) => {
      activities.push({
        id: `leave-${l.id}`,
        type: 'leave',
        title: `Outpass for ${l.student_name} (${l.leave_type})`,
        time: l.created_at || l.start_date,
        badge: l.status,
        badgeColor:
          l.status === 'Approved'
            ? 'bg-emerald-100 text-emerald-800'
            : l.status === 'Pending'
            ? 'bg-amber-100 text-amber-800'
            : 'bg-slate-100 text-slate-700',
        timestamp: new Date(l.created_at || l.start_date).getTime() || 0,
      });
    });

    // Sort descending by timestamp/date
    return activities.sort((a, b) => b.timestamp - a.timestamp).slice(0, 8);
  }, [todayAttendance, complaints, leaves]);

  // Actions
  const handleLeaveDecision = async (leaveId, decision) => {
    try {
      setActionLoading(true);
      await wardenApi.updateLeaveStatus(leaveId, decision);
      setFeedbackMsg({
        type: 'success',
        text: `Leave #${leaveId} has been marked as ${decision}.`,
      });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to update leave status.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleResolveComplaint = async (e) => {
    e.preventDefault();
    if (!selectedComplaint || !resolveRemarks) return;
    try {
      setActionLoading(true);
      await wardenApi.resolveComplaint(selectedComplaint.id, resolveRemarks);
      setFeedbackMsg({
        type: 'success',
        text: `Complaint #${selectedComplaint.id} resolved successfully.`,
      });
      setSelectedComplaint(null);
      setResolveRemarks('');
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to resolve complaint.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner text="Loading warden operational command telemetry..." />;
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-5 py-4 rounded-2xl flex items-center justify-between">
          <div>
            <h3 className="font-bold text-sm">Dashboard Loading Failed</h3>
            <p className="text-xs mt-1 text-red-600">{error}</p>
          </div>
          <button
            onClick={loadData}
            className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-xl text-xs font-semibold shadow-sm transition"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Operational Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-brand-900 via-indigo-900 to-slate-900 p-6 rounded-3xl text-white shadow-xl shadow-brand-900/10">
        <div>
          <div className="flex items-center gap-2 text-brand-200 text-xs font-semibold uppercase tracking-wider mb-1">
            <Building2 className="w-4 h-4" />
            Hostel Warden Operational Command
          </div>
          <h2 className="text-2xl font-black tracking-tight">Resident Telemetry & Facility Control</h2>
          <p className="text-xs text-brand-100/80 mt-1">
            Daily roll-call attendance, room allocation occupancy, student leaves, and maintenance resolutions.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={loadData}
            title="Refresh Data"
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-white/10 hover:bg-white/20 text-white text-xs font-semibold rounded-xl transition"
          >
            <RefreshCw className="w-4 h-4" />
            Refresh
          </button>
        </div>
      </div>

      {/* Global Alert Notification */}
      {feedbackMsg && (
        <div
          className={`px-4 py-3 rounded-2xl text-xs font-semibold flex items-center justify-between transition-all ${
            feedbackMsg.type === 'success'
              ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
              : 'bg-red-50 text-red-800 border border-red-200'
          }`}
        >
          <span>{feedbackMsg.text}</span>
          <button
            onClick={() => setFeedbackMsg(null)}
            className="ml-4 font-bold text-slate-400 hover:text-slate-700"
          >
            ✕
          </button>
        </div>
      )}

      {/* =================================================================== */}
      {/* 1. Core KPIs: Students, Bed Occupancy, Attendance, Pending Grievances */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* KPI 1: Active Residents */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Active Residents
            </span>
            <div className="p-2.5 rounded-2xl bg-indigo-50 text-indigo-600">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {studentStats.active}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>{studentStats.allocated} Allocated</span>
              <span className="text-amber-600 font-semibold">{studentStats.unallocated} Unassigned</span>
            </div>
          </div>
        </div>

        {/* KPI 2: Room Occupancy */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Bed Occupancy
            </span>
            <div className="p-2.5 rounded-2xl bg-emerald-50 text-emerald-600">
              <Bed className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {roomStats.occupancyRate}%
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>{roomStats.occupiedBeds} Beds Taken</span>
              <span className="text-emerald-600 font-bold">{roomStats.availableBeds} Vacant</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-1.5 mt-2 overflow-hidden">
              <div
                className="bg-emerald-600 h-1.5 rounded-full"
                style={{ width: `${Math.min(roomStats.occupancyRate, 100)}%` }}
              ></div>
            </div>
          </div>
        </div>

        {/* KPI 3: Today's Roll Call */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Today's Attendance
            </span>
            <div className="p-2.5 rounded-2xl bg-blue-50 text-blue-600">
              <UserCheck className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {todayAttendance.length}{' '}
              <span className="text-xs font-normal text-slate-500">Check-ins</span>
            </div>
            <div className="flex items-center gap-1.5 mt-2 text-xs text-slate-500 font-medium">
              <Clock className="w-4 h-4 text-slate-400" />
              <span>Campus Roll Call: Active</span>
            </div>
          </div>
        </div>

        {/* KPI 4: Pending Approvals & Complaints */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Action Required
            </span>
            <div className="p-2.5 rounded-2xl bg-amber-50 text-amber-600">
              <AlertTriangle className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-amber-600 tracking-tight">
              {pendingComplaints.length + pendingLeaves.length}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>{pendingLeaves.length} Leave Passes</span>
              <span className="text-rose-600 font-semibold">{pendingComplaints.length} Complaints</span>
            </div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 2. Room Allocations & Live Telemetry                               */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Room Status Overview */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <DoorOpen className="w-5 h-5 text-brand-600" />
              <h3 className="text-sm font-bold text-slate-900">Room Status Distribution</h3>
            </div>
            <span className="text-xs font-bold text-slate-500">{roomStats.totalRooms} Rooms</span>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 rounded-2xl bg-emerald-50/60 border border-emerald-100 text-xs">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
                <span className="font-semibold text-emerald-900">Partially Occupied</span>
              </div>
              <span className="font-bold text-emerald-900">{roomStats.partialRooms} Rooms</span>
            </div>

            <div className="flex items-center justify-between p-3 rounded-2xl bg-blue-50/60 border border-blue-100 text-xs">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-blue-500"></span>
                <span className="font-semibold text-blue-900">Fully Occupied</span>
              </div>
              <span className="font-bold text-blue-900">{roomStats.fullRooms} Rooms</span>
            </div>

            <div className="flex items-center justify-between p-3 rounded-2xl bg-slate-50 border border-slate-200 text-xs">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-slate-400"></span>
                <span className="font-semibold text-slate-700">Completely Available</span>
              </div>
              <span className="font-bold text-slate-900">{roomStats.emptyRooms} Rooms</span>
            </div>
          </div>

          <div className="pt-2 border-t border-slate-100 text-xs text-slate-500 space-y-1">
            <div className="flex justify-between">
              <span>Total Bed Capacity:</span>
              <span className="font-bold text-slate-900">{roomStats.totalCapacity} Beds</span>
            </div>
            <div className="flex justify-between">
              <span>Beds Available:</span>
              <span className="font-bold text-emerald-600">{roomStats.availableBeds} Vacant</span>
            </div>
          </div>
        </div>

        {/* Recent Campus Activity */}
        <div className="lg:col-span-2 bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="w-5 h-5 text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Recent Campus Activity</h3>
            </div>
            <span className="text-[11px] font-semibold text-slate-500 bg-slate-100 px-2.5 py-0.5 rounded-full">
              Recent Log
            </span>
          </div>

          <div className="divide-y divide-slate-100 space-y-2">
            {recentActivities.length > 0 ? (
              recentActivities.map((act) => (
                <div key={act.id} className="pt-2 flex items-center justify-between text-xs">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-xl bg-slate-100 text-slate-600">
                      {act.type === 'attendance' ? (
                        <UserCheck className="w-4 h-4 text-emerald-600" />
                      ) : act.type === 'complaint' ? (
                        <AlertTriangle className="w-4 h-4 text-amber-600" />
                      ) : (
                        <FileText className="w-4 h-4 text-blue-600" />
                      )}
                    </div>
                    <div>
                      <p className="font-bold text-slate-800 line-clamp-1">{act.title}</p>
                      <p className="text-[11px] text-slate-400">{act.time || 'Today'}</p>
                    </div>
                  </div>
                  <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${act.badgeColor}`}>
                    {act.badge}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic py-6 text-center">No recent campus activities logged.</p>
            )}
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 3. Leave Applications Awaiting Review                              */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Calendar className="w-5 h-5 text-indigo-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Leave Applications Awaiting Review</h3>
              <p className="text-xs text-slate-500">Student vacation and outpass requests pending approval</p>
            </div>
          </div>
          <span className="text-xs font-bold text-amber-700 bg-amber-50 border border-amber-200/60 px-3 py-1 rounded-xl">
            {pendingLeaves.length} Pending
          </span>
        </div>

        {pendingLeaves.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Student</th>
                  <th className="pb-3">Type & Reason</th>
                  <th className="pb-3">Duration</th>
                  <th className="pb-3">Destination</th>
                  <th className="pb-3">Parent Contact</th>
                  <th className="pb-3 pr-2 text-right">Decision</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {pendingLeaves.map((l) => (
                  <tr key={l.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 whitespace-nowrap">
                      <div className="font-bold text-slate-900">{l.student_name}</div>
                      <div className="text-[11px] text-slate-400">
                        {l.student_id} · Room {l.room_number || 'N/A'}
                      </div>
                    </td>
                    <td className="py-3">
                      <span className="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-100 mb-0.5">
                        {l.leave_type}
                      </span>
                      <p className="text-slate-600 text-[11px] line-clamp-1">{l.reason}</p>
                    </td>
                    <td className="py-3 whitespace-nowrap text-slate-600">
                      <div>{l.start_date} to {l.end_date}</div>
                      <div className="text-[11px] text-slate-400">{l.total_days} Days</div>
                    </td>
                    <td className="py-3 text-slate-600">{l.destination_address || '—'}</td>
                    <td className="py-3 text-slate-600">{l.parent_contact || l.phone || '—'}</td>
                    <td className="py-3 pr-2 text-right whitespace-nowrap">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          disabled={actionLoading}
                          onClick={() => handleLeaveDecision(l.id, 'Approved')}
                          className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold shadow-sm transition disabled:opacity-50"
                        >
                          Approve
                        </button>
                        <button
                          disabled={actionLoading}
                          onClick={() => handleLeaveDecision(l.id, 'Rejected')}
                          className="px-3 py-1 bg-slate-100 hover:bg-red-50 text-slate-700 hover:text-red-700 border border-slate-200 rounded-lg text-xs font-bold transition disabled:opacity-50"
                        >
                          Reject
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="All Clear on Student Leaves"
            description="There are currently zero pending leave or outpass requests awaiting warden approval."
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* 4. Student Complaints Review & Resolution                          */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-rose-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Student Complaints & Maintenance Requests</h3>
              <p className="text-xs text-slate-500">Hostel room repairs, plumbing, electrical, and living issues</p>
            </div>
          </div>
          <span className="text-xs font-bold text-slate-600 bg-slate-100 px-3 py-1 rounded-xl">
            {complaints.length} Total Registered
          </span>
        </div>

        {complaints.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Ticket #</th>
                  <th className="pb-3">Resident</th>
                  <th className="pb-3">Category & Issue</th>
                  <th className="pb-3">Priority</th>
                  <th className="pb-3">Status</th>
                  <th className="pb-3">Assigned Staff</th>
                  <th className="pb-3 pr-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {complaints.slice(0, 8).map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 font-bold text-slate-900">#{c.id}</td>
                    <td className="py-3 whitespace-nowrap">
                      <div className="font-bold text-slate-900">{c.student_name}</div>
                      <div className="text-[11px] text-slate-400">{c.student_id}</div>
                    </td>
                    <td className="py-3">
                      <div className="font-semibold text-slate-900">{c.category}</div>
                      <p className="text-[11px] text-slate-500 line-clamp-1">{c.description}</p>
                    </td>
                    <td className="py-3">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          c.priority === 'Urgent' || c.priority === 'High'
                            ? 'bg-rose-100 text-rose-800'
                            : 'bg-slate-100 text-slate-700'
                        }`}
                      >
                        {c.priority}
                      </span>
                    </td>
                    <td className="py-3">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          c.status === 'Resolved'
                            ? 'bg-emerald-100 text-emerald-800'
                            : c.status === 'In Progress'
                            ? 'bg-blue-100 text-blue-800'
                            : 'bg-amber-100 text-amber-800'
                        }`}
                      >
                        {c.status}
                      </span>
                    </td>
                    <td className="py-3 text-slate-600">{c.assigned_staff || 'Unassigned'}</td>
                    <td className="py-3 pr-2 text-right">
                      {c.status !== 'Resolved' ? (
                        <button
                          onClick={() => setSelectedComplaint(c)}
                          className="px-3 py-1 bg-brand-600 hover:bg-brand-500 text-white rounded-lg text-xs font-bold shadow-sm transition"
                        >
                          Resolve
                        </button>
                      ) : (
                        <span className="text-[11px] text-emerald-600 font-semibold flex items-center justify-end gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          Closed
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="Zero Complaints"
            description="There are currently zero resident complaints registered."
          />
        )}
      </div>

      {/* Resolve Complaint Modal */}
      {selectedComplaint && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">
              Resolve Complaint #{selectedComplaint.id}
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Enter official resolution remarks before closing ticket for {selectedComplaint.student_name}.
            </p>

            <form onSubmit={handleResolveComplaint} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Resolution Remarks *</label>
                <textarea
                  rows={3}
                  required
                  placeholder="e.g. Electrician replaced fuse; power restored."
                  value={resolveRemarks}
                  onChange={(e) => setResolveRemarks(e.target.value)}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setSelectedComplaint(null)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-brand-600 hover:bg-brand-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Confirm Resolution'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
