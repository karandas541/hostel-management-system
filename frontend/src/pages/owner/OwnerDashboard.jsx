import React, { useState, useEffect, useCallback } from 'react';
import { ownerApi } from '../../api/ownerApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  Users,
  Building2,
  Bed,
  Shield,
  UserCheck,
  AlertTriangle,
  Wrench,
  CheckCircle2,
  Clock,
  PlusCircle,
  Megaphone,
  CreditCard,
  PieChart,
  RefreshCw,
  Trash2,
  Calendar,
  Layers,
} from 'lucide-react';

export default function OwnerDashboard() {
  const [metrics, setMetrics] = useState(null);
  const [expenses, setExpenses] = useState([]);
  const [wardens, setWardens] = useState([]);
  const [guards, setGuards] = useState([]);
  const [maintenanceTasks, setMaintenanceTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Quick Action States
  const [showExpenseModal, setShowExpenseModal] = useState(false);
  const [showNoticeModal, setShowNoticeModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Form states
  const [newExpense, setNewExpense] = useState({
    title: '',
    category: 'Utilities',
    amount: '',
    expense_date: new Date().toISOString().split('T')[0],
    paid_to: '',
    payment_mode: 'Bank Transfer',
    notes: '',
  });

  const [notice, setNotice] = useState({
    title: '',
    message: '',
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [metricsRes, expensesRes, wardensRes, guardsRes, tasksRes] = await Promise.all([
        ownerApi.getFinancialMetrics(),
        ownerApi.getExpenses(),
        ownerApi.getWardens(),
        ownerApi.getGuards(),
        ownerApi.getMaintenanceTasks(),
      ]);

      setMetrics(metricsRes.data || {});
      setExpenses(expensesRes.data || []);
      setWardens(wardensRes.data || []);
      setGuards(guardsRes.data || []);
      setMaintenanceTasks(tasksRes.data || []);
    } catch (err) {
      console.error('Failed to load owner dashboard:', err);
      setError(err?.response?.data?.detail || 'Failed to load executive dashboard data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleAddExpense = async (e) => {
    e.preventDefault();
    if (!newExpense.title || !newExpense.amount) return;
    try {
      setActionLoading(true);
      await ownerApi.addExpense({
        ...newExpense,
        amount: parseFloat(newExpense.amount),
      });
      setShowExpenseModal(false);
      setNewExpense({
        title: '',
        category: 'Utilities',
        amount: '',
        expense_date: new Date().toISOString().split('T')[0],
        paid_to: '',
        payment_mode: 'Bank Transfer',
        notes: '',
      });
      setFeedbackMsg({ type: 'success', text: 'Expense recorded successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to record expense.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleDeleteExpense = async (id) => {
    if (!window.confirm('Are you sure you want to delete this expense record?')) return;
    try {
      await ownerApi.deleteExpense(id);
      setFeedbackMsg({ type: 'success', text: 'Expense deleted successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to delete expense.',
      });
    }
  };

  const handleBroadcastNotice = async (e) => {
    e.preventDefault();
    if (!notice.title || !notice.message) return;
    try {
      setActionLoading(true);
      await ownerApi.broadcastNotice(notice.title, notice.message);
      setShowNoticeModal(false);
      setNotice({ title: '', message: '' });
      setFeedbackMsg({ type: 'success', text: 'Executive announcement broadcast to campus.' });
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to broadcast announcement.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleToggleStaff = async (type, id, currentStatus) => {
    try {
      if (type === 'warden') {
        await ownerApi.toggleWardenStatus(id, !currentStatus);
      } else {
        await ownerApi.toggleGuardStatus(id, !currentStatus);
      }
      setFeedbackMsg({ type: 'success', text: `Staff account status updated.` });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to update staff status.',
      });
    }
  };

  if (loading) {
    return <LoadingSpinner text="Aggregating executive financial & operational telemetry..." />;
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

  // Formatting helpers
  const formatINR = (val) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(val || 0);

  return (
    <div className="space-y-6 pb-12">
      {/* Executive Command Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-slate-900 via-slate-800 to-indigo-950 p-6 rounded-3xl text-white shadow-xl shadow-slate-900/10">
        <div>
          <div className="flex items-center gap-2 text-indigo-300 text-xs font-semibold uppercase tracking-wider mb-1">
            <Building2 className="w-4 h-4" />
            Executive Command Center
          </div>
          <h2 className="text-2xl font-black tracking-tight">Hostel Financial & Asset Health</h2>
          <p className="text-xs text-slate-300 mt-1">
            Portfolio metrics, collections, operational expenditures, and facility oversight.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => setShowExpenseModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-emerald-900/30 transition transform active:scale-95"
          >
            <PlusCircle className="w-4 h-4" />
            Record Expense
          </button>

          <button
            onClick={() => setShowNoticeModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-indigo-900/30 transition transform active:scale-95"
          >
            <Megaphone className="w-4 h-4" />
            Broadcast Notice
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
      {/* 1. Core KPIs: Students, Occupancy, Revenue, Pending Dues, Expenses */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* KPI 1: Total Revenue & Profit */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Total Fee Revenue
            </span>
            <div className="p-2.5 rounded-2xl bg-emerald-50 text-emerald-600">
              <DollarSign className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {formatINR(metrics?.total_revenue)}
            </div>
            <div className="flex items-center gap-1.5 mt-2 text-xs font-semibold text-emerald-600">
              <TrendingUp className="w-4 h-4" />
              <span>Net Profit: {formatINR(metrics?.net_profit)}</span>
              <span className="text-slate-400 font-normal">({metrics?.profit_margin_pct || 0}%)</span>
            </div>
          </div>
        </div>

        {/* KPI 2: Total Expenses */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Operating Expenses
            </span>
            <div className="p-2.5 rounded-2xl bg-amber-50 text-amber-600">
              <TrendingDown className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {formatINR(metrics?.total_expenses)}
            </div>
            <div className="flex items-center gap-1.5 mt-2 text-xs text-slate-500 font-medium">
              <Layers className="w-4 h-4 text-slate-400" />
              <span>Cost/Bed: {formatINR(metrics?.cost_per_bed)}</span>
            </div>
          </div>
        </div>

        {/* KPI 3: Occupancy & Beds */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Occupancy & Capacity
            </span>
            <div className="p-2.5 rounded-2xl bg-blue-50 text-blue-600">
              <Bed className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {metrics?.occupancy_rate || 0}%
            </div>
            <div className="flex items-center justify-between mt-2 text-xs text-slate-600">
              <span>{metrics?.occupied_beds || 0} Occupied</span>
              <span className="text-emerald-600 font-semibold">{metrics?.available_beds || 0} Available</span>
              <span className="text-slate-400">({metrics?.total_beds || 0} Total)</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-1.5 mt-2 overflow-hidden">
              <div
                className="bg-blue-600 h-1.5 rounded-full"
                style={{ width: `${Math.min(metrics?.occupancy_rate || 0, 100)}%` }}
              ></div>
            </div>
          </div>
        </div>

        {/* KPI 4: Students & Pending Dues */}
        <div className="bg-white p-5 rounded-3xl border border-slate-200/80 shadow-sm hover:shadow-md transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Residents & Dues
            </span>
            <div className="p-2.5 rounded-2xl bg-rose-50 text-rose-600">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="text-2xl font-black text-slate-900 tracking-tight">
              {metrics?.active_students || 0}{' '}
              <span className="text-xs font-normal text-slate-500">Residents</span>
            </div>
            <div className="flex items-center justify-between mt-2 text-xs">
              <span className="text-slate-500 font-medium">Overdue Dues:</span>
              <span className="text-rose-600 font-bold">{formatINR(metrics?.pending_dues)}</span>
            </div>
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 2. Visual Analytics: Expense Heads & Payment Modes                 */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Category Breakdown */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <PieChart className="w-5 h-5 text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Expenditure By Head</h3>
            </div>
            <span className="text-xs text-slate-500 font-medium">Total: {formatINR(metrics?.total_expenses)}</span>
          </div>

          <div className="space-y-3.5">
            {metrics?.category_breakdown?.length > 0 ? (
              metrics.category_breakdown.map((item, idx) => (
                <div key={idx} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-slate-700">{item.category}</span>
                    <span className="font-bold text-slate-900">
                      {formatINR(item.amount)}{' '}
                      <span className="text-slate-400 font-normal">({item.percent}%)</span>
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className={`h-2 rounded-full ${
                        idx === 0
                          ? 'bg-indigo-600'
                          : idx === 1
                          ? 'bg-blue-500'
                          : idx === 2
                          ? 'bg-emerald-500'
                          : idx === 3
                          ? 'bg-amber-500'
                          : 'bg-rose-500'
                      }`}
                      style={{ width: `${Math.min(item.percent, 100)}%` }}
                    ></div>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic py-4 text-center">No categorized expenditures recorded.</p>
            )}
          </div>
        </div>

        {/* Payment Modes */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <CreditCard className="w-5 h-5 text-emerald-600" />
              <h3 className="text-sm font-bold text-slate-900">Fee Payment Channels</h3>
            </div>
            <span className="text-xs text-slate-500 font-medium">Collections: {formatINR(metrics?.total_revenue)}</span>
          </div>

          <div className="space-y-3.5">
            {metrics?.payment_modes?.length > 0 ? (
              metrics.payment_modes.map((mode, idx) => (
                <div key={idx} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-slate-700">{mode.mode}</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] bg-slate-100 text-slate-600 font-medium">
                        {mode.count} txns
                      </span>
                    </div>
                    <span className="font-bold text-slate-900">
                      {formatINR(mode.amount)}{' '}
                      <span className="text-slate-400 font-normal">({mode.percent}%)</span>
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-emerald-500 h-2 rounded-full"
                      style={{ width: `${Math.min(mode.percent, 100)}%` }}
                    ></div>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic py-4 text-center">No payment transactions recorded.</p>
            )}
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* 3. Operational Expenses Ledger (Recent Records)                    */}
      {/* =================================================================== */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Recent Operating Expenses</h3>
            <p className="text-xs text-slate-500 mt-0.5">Audited operational vouchers and receipts</p>
          </div>
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-3 py-1 rounded-xl">
            {expenses.length} Records
          </span>
        </div>

        {expenses.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="pb-3 pl-2">Date</th>
                  <th className="pb-3">Title & Category</th>
                  <th className="pb-3">Recipient</th>
                  <th className="pb-3">Mode</th>
                  <th className="pb-3 text-right">Amount</th>
                  <th className="pb-3 pr-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
                {expenses.slice(0, 8).map((exp) => (
                  <tr key={exp.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 pl-2 whitespace-nowrap text-slate-500 flex items-center gap-1.5">
                      <Calendar className="w-3.5 h-3.5 text-slate-400" />
                      {exp.expense_date}
                    </td>
                    <td className="py-3">
                      <div className="font-bold text-slate-900">{exp.title}</div>
                      <span className="inline-block mt-0.5 px-2 py-0.5 rounded text-[10px] font-semibold bg-indigo-50 text-indigo-700 border border-indigo-100">
                        {exp.category}
                      </span>
                    </td>
                    <td className="py-3 text-slate-600">{exp.paid_to || '—'}</td>
                    <td className="py-3">
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-medium bg-slate-100 text-slate-600">
                        {exp.payment_mode || 'Cash'}
                      </span>
                    </td>
                    <td className="py-3 text-right font-bold text-slate-900">{formatINR(exp.amount)}</td>
                    <td className="py-3 pr-2 text-right">
                      <button
                        onClick={() => handleDeleteExpense(exp.id)}
                        className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition"
                        title="Delete Expense"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="No Expenses Recorded"
            description="Start recording hostel utility bills, ration orders, and staff salaries."
            actionLabel="Add Expense"
            onAction={() => setShowExpenseModal(true)}
          />
        )}
      </div>

      {/* =================================================================== */}
      {/* 4. Staff Overview & Facility Maintenance                           */}
      {/* =================================================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Staff Overview */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <UserCheck className="w-5 h-5 text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Hostel Staff & Personnel</h3>
            </div>
            <span className="text-xs text-slate-500 font-medium">
              {wardens.length} Wardens · {guards.length} Guards
            </span>
          </div>

          {/* Wardens List */}
          <div className="space-y-2.5">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Hostel Wardens</h4>
            {wardens.map((w) => (
              <div
                key={w.id}
                className="flex items-center justify-between p-3 rounded-2xl bg-slate-50 border border-slate-100 text-xs"
              >
                <div>
                  <div className="font-bold text-slate-900">{w.full_name || w.username}</div>
                  <div className="text-slate-500 text-[11px]">{w.email || w.phone || 'Hostel Administrator'}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                      w.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'
                    }`}
                  >
                    {w.is_active ? 'Active' : 'Inactive'}
                  </span>
                  <button
                    onClick={() => handleToggleStaff('warden', w.id, w.is_active)}
                    className="text-[11px] text-brand-600 hover:text-brand-800 font-semibold underline ml-1"
                  >
                    {w.is_active ? 'Deactivate' : 'Activate'}
                  </button>
                </div>
              </div>
            ))}

            {/* Guards List */}
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 pt-2">Security Guards</h4>
            {guards.slice(0, 4).map((g) => (
              <div
                key={g.id}
                className="flex items-center justify-between p-3 rounded-2xl bg-slate-50 border border-slate-100 text-xs"
              >
                <div>
                  <div className="font-bold text-slate-900">{g.full_name || g.username}</div>
                  <div className="text-slate-500 text-[11px]">{g.shift || 'Campus Security'}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                      g.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'
                    }`}
                  >
                    {g.is_active ? 'Active' : 'Inactive'}
                  </span>
                  <button
                    onClick={() => handleToggleStaff('guard', g.id, g.is_active)}
                    className="text-[11px] text-brand-600 hover:text-brand-800 font-semibold underline ml-1"
                  >
                    {g.is_active ? 'Deactivate' : 'Activate'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Maintenance Summary */}
        <div className="bg-white p-6 rounded-3xl border border-slate-200/80 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Wrench className="w-5 h-5 text-amber-600" />
              <h3 className="text-sm font-bold text-slate-900">Facility Maintenance Work Orders</h3>
            </div>
            <span className="text-xs text-slate-500 font-medium">
              {maintenanceTasks.length} Tickets
            </span>
          </div>

          <div className="space-y-2.5">
            {maintenanceTasks.length > 0 ? (
              maintenanceTasks.slice(0, 5).map((task) => (
                <div
                  key={task.id}
                  className="p-3.5 rounded-2xl border border-slate-100 bg-slate-50/60 hover:bg-slate-50 transition text-xs space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900">{task.facility_name}</span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        task.status === 'Completed'
                          ? 'bg-emerald-100 text-emerald-800'
                          : task.status === 'In Progress'
                          ? 'bg-blue-100 text-blue-800'
                          : 'bg-amber-100 text-amber-800'
                      }`}
                    >
                      {task.status}
                    </span>
                  </div>
                  <p className="text-slate-600 text-[11px] line-clamp-2">{task.issue_description}</p>
                  <div className="flex items-center justify-between pt-1 text-[11px] text-slate-500">
                    <span className="font-semibold text-slate-700">Priority: {task.priority}</span>
                    {task.estimated_cost > 0 && (
                      <span className="font-bold text-slate-800">Est. {formatINR(task.estimated_cost)}</span>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-400 italic py-6 text-center">No maintenance tasks pending.</p>
            )}
          </div>
        </div>
      </div>

      {/* =================================================================== */}
      {/* Expense Modal                                                      */}
      {/* =================================================================== */}
      {showExpenseModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Record Operational Expense</h3>
            <p className="text-xs text-slate-500 mb-4">Add a new operational expenditure voucher to the ledger.</p>

            <form onSubmit={handleAddExpense} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Title *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. October Mess Vegetables"
                  value={newExpense.title}
                  onChange={(e) => setNewExpense({ ...newExpense, title: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Category</label>
                  <select
                    value={newExpense.category}
                    onChange={(e) => setNewExpense({ ...newExpense, category: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  >
                    <option value="Utilities">Utilities</option>
                    <option value="Mess & Dining">Mess & Dining</option>
                    <option value="Staff Salaries">Staff Salaries</option>
                    <option value="Maintenance & Repairs">Maintenance & Repairs</option>
                    <option value="Internet & IT">Internet & IT</option>
                    <option value="Miscellaneous">Miscellaneous</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Amount (₹) *</label>
                  <input
                    type="number"
                    step="0.01"
                    min="1"
                    required
                    placeholder="5000"
                    value={newExpense.amount}
                    onChange={(e) => setNewExpense({ ...newExpense, amount: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Date</label>
                  <input
                    type="date"
                    required
                    value={newExpense.expense_date}
                    onChange={(e) => setNewExpense({ ...newExpense, expense_date: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Payment Mode</label>
                  <select
                    value={newExpense.payment_mode}
                    onChange={(e) => setNewExpense({ ...newExpense, payment_mode: e.target.value })}
                    className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                  >
                    <option value="Bank Transfer">Bank Transfer</option>
                    <option value="UPI">UPI</option>
                    <option value="Cash">Cash</option>
                    <option value="Cheque">Cheque</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Paid To / Vendor</label>
                <input
                  type="text"
                  placeholder="e.g. State Electricity Board"
                  value={newExpense.paid_to}
                  onChange={(e) => setNewExpense({ ...newExpense, paid_to: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-brand-500 outline-none"
                />
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowExpenseModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Save Expense'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* Broadcast Notice Modal                                             */}
      {/* =================================================================== */}
      {showNoticeModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-lg font-bold text-slate-900 mb-1">Campus Executive Notice</h3>
            <p className="text-xs text-slate-500 mb-4">
              Broadcast an official notification to all students and hostel staff.
            </p>

            <form onSubmit={handleBroadcastNotice} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Notice Title *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Annual Campus Maintenance Schedule"
                  value={notice.title}
                  onChange={(e) => setNotice({ ...notice, title: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Message Content *</label>
                <textarea
                  rows={4}
                  required
                  placeholder="Detail the announcement..."
                  value={notice.message}
                  onChange={(e) => setNotice({ ...notice, message: e.target.value })}
                  className="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none"
                ></textarea>
              </div>

              <div className="flex items-center justify-end gap-2.5 pt-3">
                <button
                  type="button"
                  onClick={() => setShowNoticeModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-5 py-2 text-xs font-bold bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl shadow-md transition disabled:opacity-50"
                >
                  {actionLoading ? 'Broadcasting...' : 'Broadcast Notice'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
