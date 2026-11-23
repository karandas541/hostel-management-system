import React, { useState, useEffect, useCallback } from 'react';
import { studentApi } from '../../api/studentApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  User,
  Building2,
  Bed,
  DollarSign,
  Calendar,
  AlertTriangle,
  Clock,
  Utensils,
  PlusCircle,
  CheckCircle2,
  XCircle,
  FileText,
  Send,
  RefreshCw,
  Phone,
  Mail,
  MapPin,
  ShieldCheck,
  ChevronRight,
  TrendingUp,
} from 'lucide-react';

export default function StudentDashboard() {
  const [dashboardData, setDashboardData] = useState(null);
  const [leaves, setLeaves] = useState([]);
  const [messMenu, setMessMenu] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Modal & Action states
  const [showComplaintModal, setShowComplaintModal] = useState(false);
  const [showLeaveModal, setShowLeaveModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Form states
  const [newComplaint, setNewComplaint] = useState({
    category: 'Maintenance & Repairs',
    description: '',
    priority: 'Medium',
  });

  const [newLeave, setNewLeave] = useState({
    leave_type: 'Home Visit',
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 86400000 * 2).toISOString().split('T')[0],
    reason: '',
    destination_address: 'Home',
    parent_contact: '',
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [dashRes, leavesRes, menuRes] = await Promise.all([
        studentApi.getDashboard(),
        studentApi.getLeaves(),
        studentApi.getMessMenu(),
      ]);

      setDashboardData(dashRes.data || {});
      setLeaves(leavesRes.data || []);
      setMessMenu(menuRes.data || []);
    } catch (err) {
      console.error('Failed to load student dashboard:', err);
      setError(err?.response?.data?.detail || 'Failed to load personal student data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleLodgeComplaint = async (e) => {
    e.preventDefault();
    if (!newComplaint.description) return;
    try {
      setActionLoading(true);
      await studentApi.lodgeComplaint(newComplaint);
      setShowComplaintModal(false);
      setNewComplaint({
        category: 'Maintenance & Repairs',
        description: '',
        priority: 'Medium',
      });
      setFeedbackMsg({ type: 'success', text: 'Grievance ticket lodged successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to lodge complaint.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleApplyLeave = async (e) => {
    e.preventDefault();
    if (!newLeave.reason) return;
    try {
      setActionLoading(true);
      await studentApi.applyLeave(newLeave);
      setShowLeaveModal(false);
      setNewLeave({
        leave_type: 'Home Visit',
        start_date: new Date().toISOString().split('T')[0],
        end_date: new Date(Date.now() + 86400000 * 2).toISOString().split('T')[0],
        reason: '',
        destination_address: 'Home',
        parent_contact: '',
      });
      setFeedbackMsg({ type: 'success', text: 'Leave application submitted for approval.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to submit leave application.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner text="Retrieving student profile & personal records..." />;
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

  const { student, room, roommates, fees, attendance, complaints, announcements } = dashboardData;

  const formatINR = (val) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(val || 0);

  return (
    <div className="space-y-6 pb-12">
      {/* Student Welcome Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-brand-900 via-indigo-900 to-slate-900 p-6 rounded-3xl text-white shadow-xl shadow-brand-900/10">
        <div>
          <div className="flex items-center gap-2 text-brand-200 text-xs font-semibold uppercase tracking-wider mb-1">
            <User className="w-4 h-4" />
            Student Resident Portal
          </div>
          <h2 className="text-2xl font-black tracking-tight">
            Welcome back, {student?.name || 'Student'}
          </h2>
          <p className="text-xs text-brand-100/80 mt-1">
            ID: {student?.student_id} · Room {student?.room_number || 'Unallocated'} (Bed {student?.bed_number || '—'}) · {student?.course} {student?.branch ? `(${student?.branch})` : ''} - Year {student?.year}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => setShowComplaintModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow-md transition transform active:scale-95"
          >
            <AlertTriangle className="w-4 h-4" />
            Lodge Complaint
          </button>

          <button
            onClick={() => setShowLeaveModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-brand-600 hover:bg-brand-500 text-white text-xs font-bold rounded-xl shadow-md transition transform active:scale-95"
          >
            <Calendar className="w-4 h-4" />
            Apply Outpass / Leave
          </button>

          <button
            onClick={loadData}
            title="Refresh Data"
            className="p-2 bg-white/10 hover:bg-white/20 text-white rounded-xl transition"
          >
            <RefreshCw className="w-4 h-4" />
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
      {/* 1. Overview KPIs: Room, Fee Balance, Attendance, Active Grievances */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Room Info */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Assigned Room
            </span>
            <div className="p-2.5 rounded-2xl bg-indigo-50 text-indigo-600">
              <Bed className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              Room {room?.room_number || student?.room_number || 'N/A'}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>Floor {room?.floor || '1'}</span>
              <span className="text-brand-600 font-semibold">Bed #{student?.bed_number || '1'}</span>
              <span className="text-slate-400">({room?.room_type || 'Standard'})</span>
            </div>
          </div>
        </div>

        {/* Fee Balance */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Fee Balance Due
            </span>
            <div className="p-2.5 rounded-2xl bg-rose-50 text-rose-600">
              <DollarSign className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {formatINR(fees?.balance)}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span className="text-emerald-600 font-semibold">Paid: {formatINR(fees?.paid)}</span>
              <span className="text-slate-400">Total: {formatINR(fees?.total)}</span>
            </div>
          </div>
        </div>

        {/* Today's Roll-Call */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Today's Roll-Call
            </span>
            <div className="p-2.5 rounded-2xl bg-emerald-50 text-emerald-600">
              <Clock className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {attendance?.today?.entry ? 'Present' : 'Logged'}
            </div>
            <div className="mt-2 text-xs text-slate-500">
              {attendance?.today?.entry ? (
                <span className="text-emerald-600 font-semibold">In: {attendance.today.entry}</span>
              ) : (
                <span>Gate Scan: Standard Campus Roll Call</span>
              )}
            </div>
          </div>
        </div>

        {/* Complaints Summary */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              My Complaints
            </span>
            <div className="p-2.5 rounded-2xl bg-amber-50 text-amber-600">
              <AlertTriangle className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {complaints?.summary?.total || 0}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span className="text-amber-600 font-semibold">{complaints?.summary?.pending || 0} Pending</span>
              <span className="text-emerald-600 font-semibold">{complaints?.summary?.resolved || 0} Resolved</span>
            </div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 2. Roommates & Profile Information                                 */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-brand-600" />
            <h3 className="text-sm font-bold text-slate-900">Student Profile</h3>
          </div>

          <div className="space-y-2.5 text-xs">
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Full Name</span>
              <span className="font-bold text-slate-800">{student?.name}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Student Code</span>
              <span className="font-bold text-slate-800">{student?.student_id}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Course & Year</span>
              <span className="font-bold text-slate-800">{student?.course} - Year {student?.year}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Contact Phone</span>
              <span className="font-bold text-slate-800">{student?.phone || '—'}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Parent / Guardian</span>
              <span className="font-bold text-slate-800">{student?.parent_name || '—'}</span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-500">Home Address</span>
              <span className="font-medium text-slate-700 text-right line-clamp-1">{student?.address || '—'}</span>
            </div>
          </div>
        </div>

        {/* Roommates Roster */}
        <div className="lg:col-span-2 bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Building2 className="w-5 h-5 text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">
                Room #{student?.room_number} Occupants & Roommates
              </h3>
            </div>
            <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-xl">
              Capacity: {room?.capacity || 2} Beds
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            {/* Self card */}
            <div className="p-4 rounded-2xl bg-brand-50/50 border border-brand-100 text-xs space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="font-bold text-brand-900">{student?.name} (You)</span>
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-brand-600 text-white">
                  Bed #{student?.bed_number}
                </span>
              </div>
              <p className="text-slate-600">{student?.course} · {student?.branch || 'General'}</p>
              <p className="text-slate-500 text-[11px] flex items-center gap-1">
                <Phone className="w-3 h-3 text-slate-400" /> {student?.phone || '—'}
              </p>
            </div>

            {/* Roommate cards */}
            {roommates?.length > 0 ? (
              roommates.map((rm) => (
                <div
                  key={rm.student_id}
                  className="p-4 rounded-2xl bg-slate-50 border border-slate-100 text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{rm.name}</span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-200 text-slate-700">
                      Bed #{rm.bed_number}
                    </span>
                  </div>
                  <p className="text-slate-600">{rm.course} · {rm.branch || 'General'}</p>
                  <p className="text-slate-500 text-[11px] flex items-center gap-1">
                    <Phone className="w-3 h-3 text-slate-400" /> {rm.phone || '—'}
                  </p>
                </div>
              ))
            ) : (
              <div className="p-4 rounded-2xl border border-dashed border-slate-200 text-center text-xs text-slate-400 flex items-center justify-center">
                Other beds currently vacant in this room.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 3. Leave Applications & Grievances                                 */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Outpasses & Leaves History */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Calendar className="w-5 h-5 text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Leave & Outpass History</h3>
            </div>
            <button
              onClick={() => setShowLeaveModal(true)}
              className="text-xs font-semibold text-brand-600 hover:text-brand-800"
            >
              + Apply New
            </button>
          </div>

          <div className="space-y-3">
            {leaves?.length > 0 ? (
              leaves.slice(0, 4).map((l) => (
                <div
                  key={l.id}
                  className="p-3.5 rounded-2xl border border-slate-100 bg-slate-50/70 text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{l.leave_type}</span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        l.status === 'Approved'
                          ? 'bg-emerald-100 text-emerald-800'
                          : l.status === 'Pending'
                          ? 'bg-amber-100 text-amber-800'
                          : l.status === 'Returned'
                          ? 'bg-blue-100 text-blue-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {l.status}
                    </span>
                  </div>
                  <p className="text-slate-600 text-[11px] line-clamp-1">{l.reason}</p>
                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                    <span>{l.start_date} to {l.end_date}</span>
                    <span>Dest: {l.destination_address || 'Home'}</span>
                  </div>
                </div>
              ))
            ) : (
              <EmptyState
                title="No Leave Requests"
                description="Apply for an outpass or hometown leave when you plan to step out."
                actionLabel="Apply Leave"
                onAction={() => setShowLeaveModal(true)}
              />
            )}
          </div>
        </div>

        {/* Complaints Tracking */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-600" />
              <h3 className="text-sm font-bold text-slate-900">Maintenance & Complaints</h3>
            </div>
            <button
              onClick={() => setShowComplaintModal(true)}
              className="text-xs font-semibold text-brand-600 hover:text-brand-800"
            >
              + Lodge Ticket
            </button>
          </div>

          <div className="space-y-3">
            {complaints?.recent?.length > 0 ? (
              complaints.recent.slice(0, 4).map((c) => (
                <div
                  key={c.id}
                  className="p-3.5 rounded-2xl border border-slate-100 bg-slate-50/70 text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{c.category}</span>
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
                  </div>
                  <p className="text-slate-600 text-[11px] line-clamp-2">{c.description}</p>
                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                    <span>Priority: {c.priority}</span>
                    <span>{c.created_at}</span>
                  </div>
                </div>
              ))
            ) : (
              <EmptyState
                title="Zero Complaints"
                description="Everything is running smoothly! Lodge a ticket if you notice any room or hostel repairs needed."
                actionLabel="Lodge Ticket"
                onAction={() => setShowComplaintModal(true)}
              />
            )}
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 4. Dining Schedule & Mess Menu Planner                             */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Utensils className="w-5 h-5 text-emerald-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Weekly Mess Dining Schedule</h3>
              <p className="text-xs text-slate-500">Official 7-day meal roster prepared by Hostel Mess</p>
            </div>
          </div>
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-xl">
            7 Days Available
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5">
          {messMenu.slice(0, 4).map((day) => (
            <div
              key={day.day_of_week}
              className="p-4 rounded-2xl border border-slate-100 bg-slate-50/70 text-xs space-y-2 hover:bg-slate-50 transition"
            >
              <div className="flex items-center justify-between border-b border-slate-200/60 pb-2">
                <span className="font-bold text-slate-900">{day.day_of_week}</span>
                <span className="text-[10px] text-slate-400">Hostel Mess</span>
              </div>
              <div className="space-y-1.5 text-[11px]">
                <div>
                  <span className="font-bold text-amber-700">Breakfast:</span>{' '}
                  <span className="text-slate-600">{day.breakfast}</span>
                </div>
                <div>
                  <span className="font-bold text-emerald-700">Lunch:</span>{' '}
                  <span className="text-slate-600">{day.lunch}</span>
                </div>
                <div>
                  <span className="font-bold text-blue-700">Snacks:</span>{' '}
                  <span className="text-slate-600">{day.snacks}</span>
                </div>
                <div>
                  <span className="font-bold text-indigo-700">Dinner:</span>{' '}
                  <span className="text-slate-600">{day.dinner}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* =================================================================== */}
      {/* 5. Recent Fee Payments & Receipts                                   */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <DollarSign className="w-5 h-5 text-emerald-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Recent Payment Receipts</h3>
              <p className="text-xs text-slate-500">Official transaction receipts acknowledged by accounts</p>
            </div>
          </div>
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-xl">
            Balance Due: {formatINR(fees?.balance)}
          </span>
        </div>

        {fees?.recent_payments?.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Receipt #</th>
                  <th className="pb-3">Transaction Date</th>
                  <th className="pb-3">Payment Channel</th>
                  <th className="pb-3 text-right pr-2">Amount Paid</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {fees.recent_payments.slice(0, 5).map((p, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 font-bold text-slate-900">#{p.receipt}</td>
                    <td className="py-3 text-slate-500">{p.date}</td>
                    <td className="py-3">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700">
                        {p.mode}
                      </span>
                    </td>
                    <td className="py-3 text-right pr-2 font-bold text-emerald-600">
                      {formatINR(p.amount)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="No Payment Records"
            description="Fee payments made online or at the bursar desk will appear here."
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* Modal: Lodge Complaint                                              */}
      {/* =================================================================== */}
      {showComplaintModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Lodge Maintenance Grievance</h3>
            <p className="text-xs text-slate-500 mb-4">
              Submit a maintenance or room repair ticket for warden review.
            </p>

            <form onSubmit={handleLodgeComplaint} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Category *</label>
                <select
                  value={newComplaint.category}
                  onChange={(e) => setNewComplaint({ ...newComplaint, category: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                >
                  <option value="Maintenance & Repairs">Maintenance & Repairs</option>
                  <option value="Electrical">Electrical</option>
                  <option value="Plumbing">Plumbing</option>
                  <option value="Furniture">Furniture</option>
                  <option value="WiFi / Internet">WiFi / Internet</option>
                  <option value="Cleanliness">Cleanliness</option>
                  <option value="General">General</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Priority</label>
                <select
                  value={newComplaint.priority}
                  onChange={(e) => setNewComplaint({ ...newComplaint, priority: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                  <option value="Urgent">Urgent</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Description *</label>
                <textarea
                  rows={3}
                  required
                  placeholder="Describe the issue in detail..."
                  value={newComplaint.description}
                  onChange={(e) => setNewComplaint({ ...newComplaint, description: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowComplaintModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-amber-600 hover:bg-amber-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Lodging...' : 'Lodge Grievance'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* Modal: Apply Outpass / Leave                                        */}
      {/* =================================================================== */}
      {showLeaveModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Apply for Outpass / Leave</h3>
            <p className="text-xs text-slate-500 mb-4">
              Submit your movement request. Parent notification and warden review will be initiated.
            </p>

            <form onSubmit={handleApplyLeave} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Leave Type *</label>
                <select
                  value={newLeave.leave_type}
                  onChange={(e) => setNewLeave({ ...newLeave, leave_type: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                >
                  <option value="Home Visit">Home Visit</option>
                  <option value="Outpass">Day Outpass</option>
                  <option value="Medical Leave">Medical Leave</option>
                  <option value="Academic">Academic / Conference</option>
                  <option value="Vacation">Vacation</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Start Date *</label>
                  <input
                    type="date"
                    required
                    value={newLeave.start_date}
                    onChange={(e) => setNewLeave({ ...newLeave, start_date: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">End Date *</label>
                  <input
                    type="date"
                    required
                    value={newLeave.end_date}
                    onChange={(e) => setNewLeave({ ...newLeave, end_date: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Destination Address</label>
                <input
                  type="text"
                  placeholder="e.g. Home, Dehradun"
                  value={newLeave.destination_address}
                  onChange={(e) => setNewLeave({ ...newLeave, destination_address: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Reason *</label>
                <textarea
                  rows={2}
                  required
                  placeholder="State the purpose of your leave..."
                  value={newLeave.reason}
                  onChange={(e) => setNewLeave({ ...newLeave, reason: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowLeaveModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-brand-600 hover:bg-brand-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Submitting...' : 'Submit Request'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
