import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { guardApi } from '../../api/guardApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  Shield,
  ArrowLeftRight,
  UserCheck,
  Package,
  ClipboardList,
  Users,
  AlertTriangle,
  CheckCircle2,
  Clock,
  PlusCircle,
  RefreshCw,
  Search,
  LogIn,
  LogOut,
  Phone,
  FileText,
  AlertCircle,
  Car,
  Bell,
  Layers,
} from 'lucide-react';

export default function GuardDashboard({ initialTab = 'overview' }) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [stats, setStats] = useState(null);
  const [studentsOutside, setStudentsOutside] = useState([]);
  const [studentDirectory, setStudentDirectory] = useState([]);
  const [visitors, setVisitors] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [shiftNotes, setShiftNotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Search & Filter
  const [searchQuery, setSearchQuery] = useState('');
  const [visitorFilter, setVisitorFilter] = useState('All');

  // Modals
  const [showMovementModal, setShowMovementModal] = useState(false);
  const [showVisitorModal, setShowVisitorModal] = useState(false);
  const [showDeliveryModal, setShowDeliveryModal] = useState(false);
  const [showIncidentModal, setShowIncidentModal] = useState(false);
  const [showShiftNoteModal, setShowShiftNoteModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Form States
  const [movementForm, setMovementForm] = useState({
    student_code: '',
    action: 'OUT',
    remarks: 'Routine gate exit',
  });

  const [visitorForm, setVisitorForm] = useState({
    visitor_name: '',
    visitor_phone: '',
    purpose: 'Personal Visit',
    student_code: '',
    vehicle_number: '',
    id_proof_type: 'Aadhaar / ID',
    remarks: '',
  });

  const [deliveryForm, setDeliveryForm] = useState({
    student_code: '',
    courier_name: 'Amazon',
    package_type: 'Parcel Box',
  });

  const [incidentForm, setIncidentForm] = useState({
    incident_type: 'Gate Disciplinary Infraction',
    description: '',
    student_code: '',
    severity: 'Medium',
  });

  const [shiftNoteForm, setShiftNoteForm] = useState({
    note_text: '',
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [statsRes, outsideRes, lookupRes, visitorsRes, incidentsRes, notesRes] =
        await Promise.all([
          guardApi.getStats(),
          guardApi.getStudentsOutside(),
          guardApi.lookupStudents(),
          guardApi.getVisitors(visitorFilter),
          guardApi.getIncidents(),
          guardApi.getShiftNotes(),
        ]);

      setStats(statsRes.data || null);
      setStudentsOutside(outsideRes.data || []);
      setStudentDirectory(lookupRes.data || []);
      setVisitors(visitorsRes.data || []);
      setIncidents(incidentsRes.data || []);
      setShiftNotes(notesRes.data || []);
    } catch (err) {
      console.error('Failed to load guard desk data:', err);
      setError(err?.response?.data?.detail || 'Failed to load security gate data.');
    } finally {
      setLoading(false);
    }
  }, [visitorFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  useEffect(() => {
    if (initialTab) {
      setActiveTab(initialTab);
    }
  }, [initialTab]);

  // Handle Record Gate Movement
  const handleRecordMovement = async (studentCode, action, remarks = '') => {
    try {
      setActionLoading(true);
      const res = await guardApi.recordGateMovement({
        student_code: studentCode.trim().toUpperCase(),
        action: action.toUpperCase(),
        remarks: remarks || `Gate ${action.toUpperCase()} recorded`,
      });
      setShowMovementModal(false);
      setFeedbackMsg({ type: 'success', text: res.message || `Student marked ${action}.` });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to record gate movement.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Issue Visitor Pass
  const handleRecordVisitor = async (e) => {
    e.preventDefault();
    if (!visitorForm.visitor_name || !visitorForm.visitor_phone) return;
    try {
      setActionLoading(true);
      await guardApi.recordVisitor({
        visitor_name: visitorForm.visitor_name.trim(),
        visitor_phone: visitorForm.visitor_phone.trim(),
        purpose: visitorForm.purpose.trim(),
        student_code: visitorForm.student_code.trim().toUpperCase() || undefined,
        vehicle_number: visitorForm.vehicle_number.trim() || undefined,
        id_proof_type: visitorForm.id_proof_type,
        remarks: visitorForm.remarks.trim() || undefined,
      });
      setShowVisitorModal(false);
      setVisitorForm({
        visitor_name: '',
        visitor_phone: '',
        purpose: 'Personal Visit',
        student_code: '',
        vehicle_number: '',
        id_proof_type: 'Aadhaar / ID',
        remarks: '',
      });
      setFeedbackMsg({ type: 'success', text: 'Visitor gate pass issued successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to issue visitor pass.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Visitor Exit
  const handleVisitorExit = async (visitorId) => {
    try {
      setActionLoading(true);
      const res = await guardApi.exitVisitor(visitorId);
      setFeedbackMsg({ type: 'success', text: res.message || 'Visitor clocked out of campus.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to clock out visitor.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Delivery Record
  const handleRecordDelivery = async (e) => {
    e.preventDefault();
    if (!deliveryForm.student_code) return;
    try {
      setActionLoading(true);
      await guardApi.recordDelivery({
        student_code: deliveryForm.student_code.trim().toUpperCase(),
        courier_name: deliveryForm.courier_name.trim(),
        package_type: deliveryForm.package_type.trim(),
      });
      setShowDeliveryModal(false);
      setDeliveryForm({
        student_code: '',
        courier_name: 'Amazon',
        package_type: 'Parcel Box',
      });
      setFeedbackMsg({ type: 'success', text: 'Inbound parcel delivery logged.' });
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to record parcel.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Incident Report
  const handleRecordIncident = async (e) => {
    e.preventDefault();
    if (!incidentForm.description) return;
    try {
      setActionLoading(true);
      await guardApi.recordIncident({
        incident_type: incidentForm.incident_type,
        description: incidentForm.description.trim(),
        student_code: incidentForm.student_code.trim().toUpperCase() || undefined,
        severity: incidentForm.severity,
      });
      setShowIncidentModal(false);
      setIncidentForm({
        incident_type: 'Gate Disciplinary Infraction',
        description: '',
        student_code: '',
        severity: 'Medium',
      });
      setFeedbackMsg({ type: 'success', text: 'Gate incident logged in security log.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to record incident.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Shift Note
  const handleAddShiftNote = async (e) => {
    e.preventDefault();
    if (!shiftNoteForm.note_text) return;
    try {
      setActionLoading(true);
      await guardApi.addShiftNote({
        note_text: shiftNoteForm.note_text.trim(),
      });
      setShowShiftNoteModal(false);
      setShiftNoteForm({ note_text: '' });
      setFeedbackMsg({ type: 'success', text: 'Shift handover note recorded.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to save shift note.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Filtered Student Directory
  const filteredStudents = useMemo(() => {
    return studentDirectory.filter((s) => {
      return (
        s.student_id?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        s.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        s.room?.toString().includes(searchQuery)
      );
    });
  }, [studentDirectory, searchQuery]);

  // Filtered Visitors
  const filteredVisitors = useMemo(() => {
    return visitors.filter((v) => {
      const matchesSearch =
        v.visitor_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        v.visitor_phone?.includes(searchQuery) ||
        v.student_code?.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesSearch;
    });
  }, [visitors, searchQuery]);

  if (loading) {
    return <LoadingSpinner message="Connecting to Main Gate security telemetry..." />;
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-5 py-4 rounded-2xl flex items-center justify-between">
          <div>
            <h3 className="font-bold text-sm">Gate Security Telemetry Offline</h3>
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
      {/* Header Command Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-slate-900 via-slate-800 to-blue-950 p-6 rounded-3xl text-white shadow-xl shadow-slate-900/10">
        <div>
          <div className="flex items-center gap-2 text-blue-400 text-xs font-semibold uppercase tracking-wider mb-1">
            <Shield className="w-4 h-4" />
            Main Gate Security Desk
          </div>
          <h2 className="text-2xl font-black tracking-tight">Perimeter Access & Movement Control</h2>
          <p className="text-xs text-slate-300 mt-1">
            Real-time student check-in/out, visitor passes, delivery parcels, and security incident handover.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => setShowMovementModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-blue-900/30 transition transform active:scale-95"
          >
            <ArrowLeftRight className="w-4 h-4" />
            Gate Movement
          </button>

          <button
            onClick={() => setShowVisitorModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-emerald-900/30 transition transform active:scale-95"
          >
            <UserCheck className="w-4 h-4" />
            Issue Visitor Pass
          </button>

          <button
            onClick={() => setShowDeliveryModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-purple-900/30 transition transform active:scale-95"
          >
            <Package className="w-4 h-4" />
            Log Parcel
          </button>

          <button
            onClick={() => setShowIncidentModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-amber-900/30 transition transform active:scale-95"
          >
            <AlertTriangle className="w-4 h-4" />
            Log Incident
          </button>

          <button
            onClick={loadData}
            title="Refresh Gate Status"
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
          <div className="flex items-center gap-2">
            {feedbackMsg.type === 'success' ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            ) : (
              <AlertCircle className="w-4 h-4 text-red-600" />
            )}
            <span>{feedbackMsg.text}</span>
          </div>
          <button
            onClick={() => setFeedbackMsg(null)}
            className="text-slate-400 hover:text-slate-600 font-bold ml-4"
          >
            &times;
          </button>
        </div>
      )}

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Inside Campus */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-emerald-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Inside Campus</span>
            <div className="w-9 h-9 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-emerald-600 tracking-tight">
              {stats?.inside_students || 0}
            </h3>
            <p className="text-xs text-slate-500 mt-1">
              Of {stats?.total_students || 0} registered residents
            </p>
          </div>
        </div>

        {/* Outside Campus */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-amber-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Outside Campus</span>
            <div className="w-9 h-9 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
              <LogOut className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-amber-600 tracking-tight">
              {stats?.outside_students || 0}
            </h3>
            <p className="text-xs text-slate-500 mt-1">
              {stats?.on_leave || 0} on authorized leaves
            </p>
          </div>
        </div>

        {/* Active Visitors */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-blue-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Active Visitors</span>
            <div className="w-9 h-9 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center">
              <UserCheck className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-blue-600 tracking-tight">
              {stats?.active_visitors || 0}
            </h3>
            <p className="text-xs text-slate-500 mt-1">Guests presently on-campus</p>
          </div>
        </div>

        {/* Curfew / Gate Movements */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-purple-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Curfew Protocol</span>
            <div
              className={`w-9 h-9 rounded-2xl flex items-center justify-center ${
                stats?.is_curfew ? 'bg-red-50 text-red-600' : 'bg-slate-100 text-slate-600'
              }`}
            >
              <Clock className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-black text-slate-800">
                {stats?.is_curfew ? 'Curfew Active' : 'Normal Gate'}
              </h3>
              <span
                className={`w-2.5 h-2.5 rounded-full ${
                  stats?.is_curfew ? 'bg-red-500 animate-pulse' : 'bg-emerald-500'
                }`}
              />
            </div>
            <p className="text-xs text-slate-500 mt-1">{stats?.curfew_time_str || '9:00 PM - 6:00 AM'}</p>
          </div>
        </div>
      </div>

      {/* Tabs & Search Navigation */}
      <div className="bg-white p-4 rounded-3xl border border-slate-100 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        {/* Navigation Tabs */}
        <div className="flex items-center gap-2 overflow-x-auto pb-1 md:pb-0">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'overview'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            Students Outside ({studentsOutside.length})
          </button>
          <button
            onClick={() => setActiveTab('directory')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'directory'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <ArrowLeftRight className="w-3.5 h-3.5" />
            Fast Gate Movement Logger ({studentDirectory.length})
          </button>
          <button
            onClick={() => setActiveTab('visitors')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'visitors'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <UserCheck className="w-3.5 h-3.5" />
            Visitor Passes ({visitors.length})
          </button>
          <button
            onClick={() => setActiveTab('incidents')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'incidents'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <ClipboardList className="w-3.5 h-3.5" />
            Shift Notes & Incidents
          </button>
        </div>

        {/* Search input */}
        <div className="flex items-center gap-2">
          <div className="relative flex-1 md:w-64">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search code, name, room..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white"
            />
          </div>

          {activeTab === 'visitors' && (
            <select
              value={visitorFilter}
              onChange={(e) => setVisitorFilter(e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="All">All Passes</option>
              <option value="Active">Active On-Campus</option>
              <option value="Checked Out">Checked Out</option>
            </select>
          )}
        </div>
      </div>

      {/* Tab 1: Students Outside Campus */}
      {activeTab === 'overview' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <LogOut className="w-4 h-4 text-amber-600" />
                Students Currently Checked Out of Campus
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Residents currently outside hostel gates with departure timestamp and quick Check-In action.
              </p>
            </div>
            <button
              onClick={() => setShowMovementModal(true)}
              className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow transition"
            >
              + Record Gate Movement
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Student</th>
                  <th className="py-2.5 px-3">Room</th>
                  <th className="py-2.5 px-3">Checked Out Time</th>
                  <th className="py-2.5 px-3">Reason / Remarks</th>
                  <th className="py-2.5 px-3 text-right">Quick Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {studentsOutside.map((st) => (
                  <tr key={st.student_code || st.student_id} className="hover:bg-slate-50/60">
                    <td className="py-3 px-3">
                      <div className="font-bold text-slate-800">{st.student_name || st.name}</div>
                      <div className="text-[10px] text-slate-400 font-mono">{st.student_code || st.student_id}</div>
                    </td>
                    <td className="py-3 px-3 font-semibold text-slate-700">Room {st.room_number || st.room || '—'}</td>
                    <td className="py-3 px-3 text-amber-700 font-medium">{st.out_time || st.timestamp || '—'}</td>
                    <td className="py-3 px-3 text-slate-500">{st.remarks || 'Outpass / Personal'}</td>
                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={() => handleRecordMovement(st.student_code || st.student_id, 'IN', 'Quick Check-in from desk')}
                        disabled={actionLoading}
                        className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition disabled:opacity-50"
                      >
                        Check IN
                      </button>
                    </td>
                  </tr>
                ))}
                {studentsOutside.length === 0 && (
                  <tr>
                    <td colSpan={5} className="py-8 text-center text-slate-400">
                      All registered students are currently safely inside campus.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 2: Fast Student Gate Scanner / Directory */}
      {activeTab === 'directory' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div>
            <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
              <ArrowLeftRight className="w-4 h-4 text-blue-600" />
              Student Directory & 1-Click Gate Entry / Exit
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Rapid search by ID code or resident name with immediate IN/OUT movement execution.
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Student ID</th>
                  <th className="py-2.5 px-3">Full Name</th>
                  <th className="py-2.5 px-3">Room & Bed</th>
                  <th className="py-2.5 px-3">Contact</th>
                  <th className="py-2.5 px-3">Current Status</th>
                  <th className="py-2.5 px-3 text-right">Gate Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredStudents.map((s) => {
                  const isInside = s.status === 'In Campus';
                  return (
                    <tr key={s.student_id} className="hover:bg-slate-50/60">
                      <td className="py-3 px-3 font-mono font-bold text-slate-800">{s.student_id}</td>
                      <td className="py-3 px-3 font-bold text-slate-800">{s.name}</td>
                      <td className="py-3 px-3 font-semibold text-slate-600">
                        Room {s.room} (Bed {s.bed})
                      </td>
                      <td className="py-3 px-3 text-slate-500">{s.phone}</td>
                      <td className="py-3 px-3">
                        <span
                          className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase ${
                            isInside
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-amber-50 text-amber-700'
                          }`}
                        >
                          {s.status}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-right space-x-1.5">
                        <button
                          onClick={() => handleRecordMovement(s.student_id, 'OUT', 'Gate Exit')}
                          disabled={actionLoading || !isInside}
                          className="px-2.5 py-1 bg-amber-500 hover:bg-amber-600 text-white text-[11px] font-bold rounded-lg shadow-sm transition disabled:opacity-30 disabled:hover:bg-amber-500"
                        >
                          Check OUT
                        </button>
                        <button
                          onClick={() => handleRecordMovement(s.student_id, 'IN', 'Gate Entry')}
                          disabled={actionLoading || isInside}
                          className="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition disabled:opacity-30 disabled:hover:bg-emerald-600"
                        >
                          Check IN
                        </button>
                      </td>
                    </tr>
                  );
                })}
                {filteredStudents.length === 0 && (
                  <tr>
                    <td colSpan={6} className="py-8 text-center text-slate-400">
                      No matching students found in directory.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: Visitor Passes */}
      {activeTab === 'visitors' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <UserCheck className="w-4 h-4 text-emerald-600" />
                Visitor Passes & Campus Entry Register
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Guest passes, purpose of visit, resident contacted, and 1-click checkout closure.
              </p>
            </div>
            <button
              onClick={() => setShowVisitorModal(true)}
              className="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow transition"
            >
              + Issue Visitor Pass
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Visitor Name</th>
                  <th className="py-2.5 px-3">Phone</th>
                  <th className="py-2.5 px-3">Purpose / Visiting</th>
                  <th className="py-2.5 px-3">Vehicle / ID</th>
                  <th className="py-2.5 px-3">Entry Time</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3 text-right">Pass Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredVisitors.map((v) => {
                  const isActive = v.status === 'Active' || !v.exit_time;
                  return (
                    <tr key={v.id} className="hover:bg-slate-50/60">
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-800">{v.visitor_name}</div>
                        <div className="text-[10px] text-slate-400">ID Proof: {v.id_proof || 'Aadhaar'}</div>
                      </td>
                      <td className="py-3 px-3 font-semibold text-slate-700">{v.visitor_phone}</td>
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-700">{v.purpose}</div>
                        {v.student_code && (
                          <div className="text-[10px] text-blue-600 font-mono">Resident: {v.student_code}</div>
                        )}
                      </td>
                      <td className="py-3 px-3 text-slate-600">
                        {v.vehicle_number ? (
                          <span className="font-mono text-slate-700 font-bold">{v.vehicle_number}</span>
                        ) : (
                          <span className="text-slate-400">On Foot</span>
                        )}
                      </td>
                      <td className="py-3 px-3 text-slate-500">
                        <div>{v.entry_time}</div>
                        {v.exit_time && <div className="text-[10px] text-slate-400">Exit: {v.exit_time}</div>}
                      </td>
                      <td className="py-3 px-3">
                        <span
                          className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase ${
                            isActive
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-slate-100 text-slate-600'
                          }`}
                        >
                          {v.status || (isActive ? 'Active' : 'Exited')}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-right">
                        {isActive ? (
                          <button
                            onClick={() => handleVisitorExit(v.id)}
                            disabled={actionLoading}
                            className="px-2.5 py-1 bg-red-600 hover:bg-red-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition disabled:opacity-50"
                          >
                            Clock Out
                          </button>
                        ) : (
                          <span className="text-[11px] text-slate-400 font-medium">Exited</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
                {filteredVisitors.length === 0 && (
                  <tr>
                    <td colSpan={7} className="py-8 text-center text-slate-400">
                      No visitor passes recorded matching filter.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 4: Shift Handover & Security Incidents */}
      {activeTab === 'incidents' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Shift Handover Notes */}
          <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                  <ClipboardList className="w-4 h-4 text-blue-600" />
                  Shift Handover Log
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Handover briefing notes left by outgoing and incoming guards.
                </p>
              </div>
              <button
                onClick={() => setShowShiftNoteModal(true)}
                className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow transition"
              >
                + Add Note
              </button>
            </div>

            <div className="space-y-3">
              {shiftNotes.map((n) => (
                <div key={n.id} className="bg-slate-50 p-4 rounded-2xl border border-slate-100 space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-800">{n.guard_name || 'Guard On Duty'}</span>
                    <span className="text-[10px] text-slate-400">{n.created_at}</span>
                  </div>
                  {n.shift && <div className="text-[10px] text-blue-600 font-semibold">{n.shift}</div>}
                  <p className="text-xs text-slate-700 leading-relaxed">{n.note}</p>
                </div>
              ))}
              {shiftNotes.length === 0 && (
                <EmptyState title="No shift notes" description="No handover notes recorded for this cycle." />
              )}
            </div>
          </div>

          {/* Security Incidents Log */}
          <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-600" />
                  Security Incident Register
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Perimeter breaches, curfew delays, or rule violations.
                </p>
              </div>
              <button
                onClick={() => setShowIncidentModal(true)}
                className="px-3 py-1.5 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow transition"
              >
                + Log Incident
              </button>
            </div>

            <div className="space-y-3">
              {incidents.map((inc) => (
                <div key={inc.id} className="bg-slate-50 p-4 rounded-2xl border border-slate-100 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-xs text-slate-800">{inc.incident_type}</span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-black uppercase ${
                        inc.severity === 'High'
                          ? 'bg-red-100 text-red-700'
                          : inc.severity === 'Medium'
                          ? 'bg-amber-100 text-amber-700'
                          : 'bg-blue-100 text-blue-700'
                      }`}
                    >
                      {inc.severity}
                    </span>
                  </div>
                  <p className="text-xs text-slate-700">{inc.description}</p>
                  <div className="flex items-center justify-between text-[10px] text-slate-400 pt-1 border-t border-slate-200/60">
                    <span>{inc.guard_name || 'Guard'}</span>
                    <span>{inc.created_at}</span>
                  </div>
                </div>
              ))}
              {incidents.length === 0 && (
                <EmptyState title="No incidents logged" description="Gate security is normal with zero infractions." />
              )}
            </div>
          </div>
        </div>
      )}

      {/* MODAL 1: Gate Movement */}
      {showMovementModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <ArrowLeftRight className="w-4 h-4 text-blue-600" />
                Record Student Gate Movement
              </h3>
              <button
                onClick={() => setShowMovementModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleRecordMovement(movementForm.student_code, movementForm.action, movementForm.remarks);
              }}
              className="space-y-4 pt-4 text-xs"
            >
              <div>
                <label className="block font-bold text-slate-700 mb-1">Student Roll / Code</label>
                <input
                  type="text"
                  placeholder="e.g. STU005"
                  required
                  value={movementForm.student_code}
                  onChange={(e) => setMovementForm({ ...movementForm, student_code: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 uppercase"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Gate Movement Action</label>
                <div className="grid grid-cols-2 gap-3">
                  <button
                    type="button"
                    onClick={() => setMovementForm({ ...movementForm, action: 'OUT' })}
                    className={`py-2 rounded-xl font-bold flex items-center justify-center gap-2 transition ${
                      movementForm.action === 'OUT'
                        ? 'bg-amber-600 text-white shadow-md'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    <LogOut className="w-4 h-4" /> Check OUT
                  </button>
                  <button
                    type="button"
                    onClick={() => setMovementForm({ ...movementForm, action: 'IN' })}
                    className={`py-2 rounded-xl font-bold flex items-center justify-center gap-2 transition ${
                      movementForm.action === 'IN'
                        ? 'bg-emerald-600 text-white shadow-md'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    <LogIn className="w-4 h-4" /> Check IN
                  </button>
                </div>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Remarks / Destination</label>
                <input
                  type="text"
                  placeholder="e.g. Market visit / Library"
                  value={movementForm.remarks}
                  onChange={(e) => setMovementForm({ ...movementForm, remarks: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowMovementModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold shadow-md shadow-blue-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Save Movement'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 2: Visitor Pass */}
      {showVisitorModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <UserCheck className="w-4 h-4 text-emerald-600" />
                Issue Visitor Gate Pass
              </h3>
              <button
                onClick={() => setShowVisitorModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleRecordVisitor} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Visitor Full Name</label>
                <input
                  type="text"
                  placeholder="e.g. Ramesh Kumar"
                  required
                  value={visitorForm.visitor_name}
                  onChange={(e) => setVisitorForm({ ...visitorForm, visitor_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Contact Phone</label>
                <input
                  type="tel"
                  placeholder="e.g. 9876543210"
                  required
                  value={visitorForm.visitor_phone}
                  onChange={(e) => setVisitorForm({ ...visitorForm, visitor_phone: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Purpose of Visit</label>
                <input
                  type="text"
                  placeholder="e.g. Parent meeting / Document handover"
                  required
                  value={visitorForm.purpose}
                  onChange={(e) => setVisitorForm({ ...visitorForm, purpose: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Student Roll (Optional)</label>
                  <input
                    type="text"
                    placeholder="e.g. STU005"
                    value={visitorForm.student_code}
                    onChange={(e) => setVisitorForm({ ...visitorForm, student_code: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 uppercase"
                  />
                </div>
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Vehicle # (Optional)</label>
                  <input
                    type="text"
                    placeholder="e.g. DL-01-AB-1234"
                    value={visitorForm.vehicle_number}
                    onChange={(e) => setVisitorForm({ ...visitorForm, vehicle_number: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">ID Proof Type</label>
                <select
                  value={visitorForm.id_proof_type}
                  onChange={(e) => setVisitorForm({ ...visitorForm, id_proof_type: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  <option value="Aadhaar / ID">Aadhaar Card</option>
                  <option value="Driving License">Driving License</option>
                  <option value="Voter ID">Voter ID</option>
                  <option value="Passport">Passport</option>
                  <option value="Other">Other Official ID</option>
                </select>
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowVisitorModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-bold shadow-md shadow-emerald-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Issuing...' : 'Issue Gate Pass'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 3: Inbound Parcel */}
      {showDeliveryModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <Package className="w-4 h-4 text-purple-600" />
                Log Inbound Courier Parcel
              </h3>
              <button
                onClick={() => setShowDeliveryModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleRecordDelivery} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Student Roll / Code</label>
                <input
                  type="text"
                  placeholder="e.g. STU005"
                  required
                  value={deliveryForm.student_code}
                  onChange={(e) => setDeliveryForm({ ...deliveryForm, student_code: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-purple-500 uppercase"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Courier Service</label>
                <input
                  type="text"
                  placeholder="e.g. Amazon, Flipkart, BlueDart"
                  required
                  value={deliveryForm.courier_name}
                  onChange={(e) => setDeliveryForm({ ...deliveryForm, courier_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Package Type</label>
                <input
                  type="text"
                  placeholder="e.g. Parcel Box, Document Envelope"
                  required
                  value={deliveryForm.package_type}
                  onChange={(e) => setDeliveryForm({ ...deliveryForm, package_type: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowDeliveryModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-xl font-bold shadow-md shadow-purple-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Logging...' : 'Log Delivery'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 4: Incident Report */}
      {showIncidentModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-600" />
                Log Security Incident / Infraction
              </h3>
              <button
                onClick={() => setShowIncidentModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleRecordIncident} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Incident Category</label>
                <input
                  type="text"
                  placeholder="e.g. Late Curfew Entry, Perimeter Check"
                  required
                  value={incidentForm.incident_type}
                  onChange={(e) => setIncidentForm({ ...incidentForm, incident_type: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Description / Observations</label>
                <textarea
                  rows={3}
                  placeholder="Detailed notes of the event..."
                  required
                  value={incidentForm.description}
                  onChange={(e) => setIncidentForm({ ...incidentForm, description: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Student Roll (Optional)</label>
                  <input
                    type="text"
                    placeholder="e.g. STU005"
                    value={incidentForm.student_code}
                    onChange={(e) => setIncidentForm({ ...incidentForm, student_code: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500 uppercase"
                  />
                </div>
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Severity</label>
                  <select
                    value={incidentForm.severity}
                    onChange={(e) => setIncidentForm({ ...incidentForm, severity: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                  >
                    <option value="Low">Low</option>
                    <option value="Medium">Medium</option>
                    <option value="High">High</option>
                    <option value="Critical">Critical</option>
                  </select>
                </div>
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowIncidentModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white rounded-xl font-bold shadow-md shadow-amber-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Logging...' : 'Log Incident'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 5: Shift Handover Note */}
      {showShiftNoteModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <ClipboardList className="w-4 h-4 text-blue-600" />
                Add Shift Handover Briefing
              </h3>
              <button
                onClick={() => setShowShiftNoteModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleAddShiftNote} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Handover Briefing Note</label>
                <textarea
                  rows={4}
                  placeholder="Key observations, perimeter checks, or pending items for the next guard shift..."
                  required
                  value={shiftNoteForm.note_text}
                  onChange={(e) => setShiftNoteForm({ note_text: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowShiftNoteModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold shadow-md shadow-blue-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Save Note'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
