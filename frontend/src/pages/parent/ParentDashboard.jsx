import React, { useState, useEffect, useCallback } from 'react';
import { parentApi } from '../../api/parentApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  ShieldCheck,
  User,
  Building2,
  Bed,
  DollarSign,
  Calendar,
  AlertCircle,
  Phone,
  Mail,
  Clock,
  CheckCircle2,
  PlusCircle,
  Send,
  RefreshCw,
  MapPin,
  HeartHandshake,
  Activity,
  FileCheck,
} from 'lucide-react';

export default function ParentDashboard() {
  const [overview, setOverview] = useState(null);
  const [attendanceLogs, setAttendanceLogs] = useState([]);
  const [feeStatements, setFeeStatements] = useState({ invoices: [], payments: [] });
  const [leaves, setLeaves] = useState([]);
  const [welfareConcerns, setWelfareConcerns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Modals & Action States
  const [showConsentModal, setShowConsentModal] = useState(false);
  const [showWelfareModal, setShowWelfareModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Forms
  const [consentForm, setConsentForm] = useState({
    leave_type: 'Home Visit',
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 86400000 * 3).toISOString().split('T')[0],
    reason: '',
    destination: 'Home Address',
  });

  const [welfareForm, setWelfareForm] = useState({
    category: 'General Welfare',
    description: '',
    priority: 'Medium',
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [overRes, attRes, feesRes, leavesRes, welfareRes] = await Promise.all([
        parentApi.getChildOverview(),
        parentApi.getChildAttendance(),
        parentApi.getChildFees(),
        parentApi.getChildLeaves(),
        parentApi.getWelfareConcerns(),
      ]);

      setOverview(overRes.data || {});
      setAttendanceLogs(attRes.data || []);
      setFeeStatements(feesRes.data || { invoices: [], payments: [] });
      setLeaves(leavesRes.data || []);
      setWelfareConcerns(welfareRes.data || []);
    } catch (err) {
      console.error('Failed to load parent dashboard:', err);
      setError(err?.response?.data?.detail || 'Failed to retrieve child telemetry.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleGrantConsent = async (e) => {
    e.preventDefault();
    if (!consentForm.reason) return;
    try {
      setActionLoading(true);
      await parentApi.submitLeaveConsent(consentForm);
      setShowConsentModal(false);
      setConsentForm({
        leave_type: 'Home Visit',
        start_date: new Date().toISOString().split('T')[0],
        end_date: new Date(Date.now() + 86400000 * 3).toISOString().split('T')[0],
        reason: '',
        destination: 'Home Address',
      });
      setFeedbackMsg({ type: 'success', text: 'Parental leave consent recorded successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to submit parental consent.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleSubmitWelfare = async (e) => {
    e.preventDefault();
    if (!welfareForm.description) return;
    try {
      setActionLoading(true);
      await parentApi.submitWelfareConcern(welfareForm);
      setShowWelfareModal(false);
      setWelfareForm({
        category: 'General Welfare',
        description: '',
        priority: 'Medium',
      });
      setFeedbackMsg({ type: 'success', text: 'Welfare concern submitted directly to warden.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to submit welfare concern.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner text="Connecting to ward safety & telemetry records..." />;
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

  const formatINR = (val) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(val || 0);

  return (
    <div className="space-y-6 pb-12">
      {/* Parent Welcome & Ward Safety Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-emerald-950 via-slate-900 to-indigo-950 p-6 rounded-3xl text-white shadow-xl shadow-slate-900/10">
        <div>
          <div className="flex items-center gap-2 text-emerald-300 text-xs font-semibold uppercase tracking-wider mb-1">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            Ward Safety & Guardian Portal
          </div>
          <h2 className="text-2xl font-black tracking-tight">
            Ward: {overview?.name || 'Student'}
          </h2>
          <p className="text-xs text-slate-300 mt-1">
            ID: {overview?.student_id} · Room {overview?.room_number} (Bed {overview?.bed_number}) · {overview?.course} - Year {overview?.year}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => setShowConsentModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-md transition transform active:scale-95"
          >
            <FileCheck className="w-4 h-4" />
            Grant Leave Consent
          </button>

          <button
            onClick={() => setShowWelfareModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-xl shadow-md transition transform active:scale-95"
          >
            <HeartHandshake className="w-4 h-4" />
            Submit Welfare Inquiry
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
      {/* 1. Ward Safety Status Banner                                       */}
      {/* =================================================================== */}
      <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Current Safety Telemetry
              </span>
              <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800">
                {overview?.current_status || 'Inside Hostel Campus'}
              </span>
            </div>
            <p className="text-sm font-semibold text-slate-800 mt-1">
              {overview?.status_details || 'Student is verified present on campus.'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-6 pl-4 border-l border-slate-100">
          <div className="text-right">
            <span className="text-xs text-slate-400">Attendance Rate</span>
            <div className="text-lg font-black text-emerald-600">{overview?.attendance_rate || 100}%</div>
          </div>
          <div className="text-right">
            <span className="text-xs text-slate-400">Gate Check-ins</span>
            <div className="text-lg font-black text-slate-900">{overview?.present_days || 0} Scans</div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 2. KPIs: Attendance, Fee Balance, Grievances, Room                 */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* KPI 1: Fees Balance */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Outstanding Dues
            </span>
            <div className="p-2.5 rounded-2xl bg-rose-50 text-rose-600">
              <DollarSign className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {formatINR(overview?.pending_fees)}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span className="text-emerald-600 font-semibold">Paid: {formatINR(overview?.paid_fees)}</span>
              <span className="text-slate-400">Total: {formatINR(overview?.total_fees)}</span>
            </div>
          </div>
        </div>

        {/* KPI 2: Roll-Call Record */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Roll-Call Record
            </span>
            <div className="p-2.5 rounded-2xl bg-emerald-50 text-emerald-600">
              <Clock className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {overview?.present_days || 0}{' '}
              <span className="text-xs font-normal text-slate-500">Logged Days</span>
            </div>
            <div className="mt-2 text-xs text-emerald-600 font-semibold">
              Attendance: {overview?.attendance_rate || 100}% Present
            </div>
          </div>
        </div>

        {/* KPI 3: Room Residence */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Hostel Residence
            </span>
            <div className="p-2.5 rounded-2xl bg-indigo-50 text-indigo-600">
              <Bed className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              Room {overview?.room_number}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>Floor {overview?.floor || 1}</span>
              <span className="text-brand-600 font-semibold">Bed #{overview?.bed_number}</span>
            </div>
          </div>
        </div>

        {/* KPI 4: Complaints & Inquiries */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Welfare Inquiries
            </span>
            <div className="p-2.5 rounded-2xl bg-amber-50 text-amber-600">
              <HeartHandshake className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {overview?.total_complaints || 0}
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span className="text-amber-600 font-semibold">{overview?.open_complaints || 0} Open</span>
              <span className="text-emerald-600 font-semibold">
                {(overview?.total_complaints || 0) - (overview?.open_complaints || 0)} Resolved
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 3. Emergency Warden Contact & Ward Profile                         */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Warden Emergency Helpline */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center gap-2">
            <Phone className="w-5 h-5 text-indigo-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Hostel Warden & Emergency Helpdesk</h3>
              <p className="text-xs text-slate-500">Official 24/7 campus oversight contact for parents</p>
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-indigo-50/50 border border-indigo-100 text-xs space-y-2">
            <div className="font-bold text-slate-900 text-sm">
              {overview?.warden?.name || 'Chief Warden'}
            </div>
            <p className="text-slate-600">{overview?.warden?.shift || 'Chief Hostel Administrator'}</p>

            <div className="pt-2 border-t border-indigo-100/80 space-y-1.5 text-slate-700">
              <div className="flex items-center gap-2">
                <Phone className="w-4 h-4 text-indigo-600" />
                <span className="font-bold">{overview?.warden?.phone || '9876543210'}</span>
              </div>
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-indigo-600" />
                <span>{overview?.warden?.email || 'warden@hostelhub.com'}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Ward Academic & Enrollment Info */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-emerald-600" />
            <h3 className="text-sm font-bold text-slate-900">Ward Enrollment Details</h3>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Student Name</span>
              <span className="font-bold text-slate-800">{overview?.name}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Roll / Student ID</span>
              <span className="font-bold text-slate-800">{overview?.student_id}</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Academic Program</span>
              <span className="font-bold text-slate-800">{overview?.course} ({overview?.branch})</span>
            </div>
            <div className="flex justify-between py-1.5 border-b border-slate-100">
              <span className="text-slate-500">Student Contact</span>
              <span className="font-bold text-slate-800">{overview?.phone}</span>
            </div>
            <div className="flex justify-between py-1.5">
              <span className="text-slate-500">Admission Date</span>
              <span className="font-medium text-slate-700">{overview?.admission_date}</span>
            </div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 4. Gate Telemetry & Attendance Timeline                             */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="w-5 h-5 text-indigo-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Campus Movement & Gate Telemetry</h3>
              <p className="text-xs text-slate-500">Chronological timestamp scans recorded at main security gate</p>
            </div>
          </div>
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-xl">
            {attendanceLogs.length} Records
          </span>
        </div>

        {attendanceLogs.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Date</th>
                  <th className="pb-3">Exit Timestamp</th>
                  <th className="pb-3">Entry Timestamp</th>
                  <th className="pb-3">Remarks</th>
                  <th className="pb-3 pr-2 text-right">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {attendanceLogs.slice(0, 6).map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 font-bold text-slate-900">{log.date}</td>
                    <td className="py-3 text-slate-600">{log.exit_time || '—'}</td>
                    <td className="py-3 text-slate-600">{log.entry_time || '—'}</td>
                    <td className="py-3 text-slate-500">{log.remarks || 'Standard Roll Call'}</td>
                    <td className="py-3 pr-2 text-right">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                        {log.status || 'In Campus'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="No Gate Scans"
            description="Movement logs recorded by the campus security gate desk will appear here."
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* 5. Leave Applications & Parental Consent History                    */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Calendar className="w-5 h-5 text-emerald-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Ward Leave Applications & Parental Consent</h3>
              <p className="text-xs text-slate-500">History of home visits and outpasses applied by your child</p>
            </div>
          </div>
          <button
            onClick={() => setShowConsentModal(true)}
            className="text-xs font-semibold text-emerald-600 hover:text-emerald-800"
          >
            + Grant Consent
          </button>
        </div>

        {leaves.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Type</th>
                  <th className="pb-3">Period</th>
                  <th className="pb-3">Days</th>
                  <th className="pb-3">Reason</th>
                  <th className="pb-3">Destination</th>
                  <th className="pb-3 pr-2 text-right">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {leaves.map((l) => (
                  <tr key={l.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 font-bold text-slate-900">{l.leave_type}</td>
                    <td className="py-3 text-slate-600">{l.start_date} to {l.end_date}</td>
                    <td className="py-3 text-slate-600">{l.days} Days</td>
                    <td className="py-3 text-slate-600 line-clamp-1">{l.reason}</td>
                    <td className="py-3 text-slate-500">{l.destination || 'Home'}</td>
                    <td className="py-3 pr-2 text-right">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                          l.status === 'Approved'
                            ? 'bg-emerald-100 text-emerald-800'
                            : l.status === 'Returned'
                            ? 'bg-blue-100 text-blue-800'
                            : 'bg-amber-100 text-amber-800'
                        }`}
                      >
                        {l.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="No Leave Applications"
            description="Your child has not submitted any active leave or outpass applications."
            actionLabel="Grant Leave Consent"
            onAction={() => setShowConsentModal(true)}
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* 6. Welfare Concerns & Inquiries                                     */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <HeartHandshake className="w-5 h-5 text-indigo-600" />
            <div>
              <h3 className="text-sm font-bold text-slate-900">Parent Welfare Inquiries & Concerns</h3>
              <p className="text-xs text-slate-500">Direct channel to hostel administration regarding student well-being</p>
            </div>
          </div>
          <button
            onClick={() => setShowWelfareModal(true)}
            className="text-xs font-semibold text-brand-600 hover:text-brand-800"
          >
            + Submit Inquiry
          </button>
        </div>

        {welfareConcerns.length > 0 ? (
          <div className="space-y-3">
            {welfareConcerns.map((w) => (
              <div
                key={w.id}
                className="p-4 rounded-2xl border border-slate-100 bg-slate-50/70 text-xs space-y-1.5"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{w.category}</span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                      w.status === 'Resolved'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {w.status}
                  </span>
                </div>
                <p className="text-slate-700">{w.description}</p>
                <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                  <span>Priority: {w.priority}</span>
                  <span>{w.created_at}</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState
            title="No Welfare Inquiries"
            description="Have a question or health concern about your ward? Submit an inquiry directly to the warden."
            actionLabel="Submit Inquiry"
            onAction={() => setShowWelfareModal(true)}
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* Modal: Grant Parental Leave Consent                                 */}
      {/* =================================================================== */}
      {showConsentModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Grant Parental Leave Consent</h3>
            <p className="text-xs text-slate-500 mb-4">
              Authorize an outpass or hometown leave for {overview?.name}.
            </p>

            <form onSubmit={handleGrantConsent} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Leave Type *</label>
                <select
                  value={consentForm.leave_type}
                  onChange={(e) => setConsentForm({ ...consentForm, leave_type: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                >
                  <option value="Home Visit">Home Visit</option>
                  <option value="Outpass">Day Outpass</option>
                  <option value="Medical Leave">Medical Leave</option>
                  <option value="Family Function">Family Function</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Start Date *</label>
                  <input
                    type="date"
                    required
                    value={consentForm.start_date}
                    onChange={(e) => setConsentForm({ ...consentForm, start_date: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">End Date *</label>
                  <input
                    type="date"
                    required
                    value={consentForm.end_date}
                    onChange={(e) => setConsentForm({ ...consentForm, end_date: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Destination Address</label>
                <input
                  type="text"
                  placeholder="e.g. Home Address, Dehradun"
                  value={consentForm.destination}
                  onChange={(e) => setConsentForm({ ...consentForm, destination: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Reason / Consent Remarks *</label>
                <textarea
                  rows={2}
                  required
                  placeholder="e.g. Traveling home for family function with parent approval."
                  value={consentForm.reason}
                  onChange={(e) => setConsentForm({ ...consentForm, reason: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowConsentModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Recording...' : 'Record Parental Consent'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* Modal: Submit Welfare Inquiry                                       */}
      {/* =================================================================== */}
      {showWelfareModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Submit Student Welfare Inquiry</h3>
            <p className="text-xs text-slate-500 mb-4">
              Send a direct welfare, health, or dietary inquiry to the chief warden.
            </p>

            <form onSubmit={handleSubmitWelfare} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Category *</label>
                <select
                  value={welfareForm.category}
                  onChange={(e) => setWelfareForm({ ...welfareForm, category: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                >
                  <option value="General Welfare">General Welfare</option>
                  <option value="Health & Medical">Health & Medical</option>
                  <option value="Mess & Diet">Mess & Diet</option>
                  <option value="Room Condition">Room Condition</option>
                  <option value="Security & Gate">Security & Gate</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Priority</label>
                <select
                  value={welfareForm.priority}
                  onChange={(e) => setWelfareForm({ ...welfareForm, priority: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                  <option value="Urgent">Urgent</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Inquiry Details *</label>
                <textarea
                  rows={3}
                  required
                  placeholder="Detail your inquiry or concern..."
                  value={welfareForm.description}
                  onChange={(e) => setWelfareForm({ ...welfareForm, description: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowWelfareModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Submitting...' : 'Submit to Warden'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
