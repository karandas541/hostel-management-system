import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { accountantApi } from '../../api/accountantApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  DollarSign,
  TrendingUp,
  Receipt,
  Users,
  AlertCircle,
  CheckCircle2,
  Clock,
  PlusCircle,
  Send,
  RefreshCw,
  Search,
  Filter,
  CreditCard,
  Building,
  Phone,
  Calendar,
  Layers,
  ArrowUpRight,
  ShieldAlert,
} from 'lucide-react';

export default function AccountantDashboard({ initialTab = 'overview' }) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [summary, setSummary] = useState(null);
  const [fees, setFees] = useState([]);
  const [defaulters, setDefaulters] = useState([]);
  const [receipts, setReceipts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Search & Filter
  const [searchQuery, setSearchQuery] = useState('');
  const [feeStatusFilter, setFeeStatusFilter] = useState('All');

  // Modals & Action States
  const [showAssignFeeModal, setShowAssignFeeModal] = useState(false);
  const [showCollectPaymentModal, setShowCollectPaymentModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Form: Assign Fee
  const [assignFeeForm, setAssignFeeForm] = useState({
    student_id: '',
    amount: '',
    due_date: new Date(Date.now() + 86400000 * 14).toISOString().split('T')[0],
  });

  // Form: Collect Payment
  const [paymentForm, setPaymentForm] = useState({
    fee_id: '',
    amount: '',
    payment_mode: 'Cash',
    receipt_number: '',
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [sumRes, feesRes, defRes, recRes] = await Promise.all([
        accountantApi.getSummary(),
        accountantApi.getFees(),
        accountantApi.getDefaulters(),
        accountantApi.getReceipts(),
      ]);

      setSummary(sumRes.data || null);
      setFees(feesRes.data || []);
      setDefaulters(defRes.data || []);
      setReceipts(recRes.data || []);
    } catch (err) {
      console.error('Failed to load accountant data:', err);
      setError(err?.response?.data?.detail || 'Failed to load financial records.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Keep activeTab in sync with prop if it changes
  useEffect(() => {
    if (initialTab) {
      setActiveTab(initialTab);
    }
  }, [initialTab]);

  // Currency Formatter
  const formatINR = (val) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(val || 0);

  // Handle Assign Fee
  const handleAssignFee = async (e) => {
    e.preventDefault();
    if (!assignFeeForm.student_id || !assignFeeForm.amount || !assignFeeForm.due_date) return;
    try {
      setActionLoading(true);
      await accountantApi.assignFee({
        student_id: assignFeeForm.student_id.trim().toUpperCase(),
        amount: parseFloat(assignFeeForm.amount),
        due_date: assignFeeForm.due_date,
      });
      setShowAssignFeeModal(false);
      setAssignFeeForm({
        student_id: '',
        amount: '',
        due_date: new Date(Date.now() + 86400000 * 14).toISOString().split('T')[0],
      });
      setFeedbackMsg({ type: 'success', text: 'Fee invoice assigned successfully.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to assign fee invoice.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Collect Payment
  const handleCollectPayment = async (e) => {
    e.preventDefault();
    if (!paymentForm.fee_id || !paymentForm.amount) return;
    try {
      setActionLoading(true);
      await accountantApi.collectPayment({
        fee_id: parseInt(paymentForm.fee_id, 10),
        amount: parseFloat(paymentForm.amount),
        payment_mode: paymentForm.payment_mode,
        receipt_number: paymentForm.receipt_number.trim() || undefined,
      });
      setShowCollectPaymentModal(false);
      setPaymentForm({
        fee_id: '',
        amount: '',
        payment_mode: 'Cash',
        receipt_number: '',
      });
      setFeedbackMsg({ type: 'success', text: 'Payment collected and official receipt generated.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to process fee payment.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Open Collect Modal with prefilled fee item
  const openPaymentForFee = (feeItem) => {
    // feeItem = [fee_id, student_id, student_name, amount, due_date, status, paid_amount, balance]
    const [fee_id, , , , , , , balance] = feeItem;
    setPaymentForm({
      fee_id: fee_id.toString(),
      amount: balance > 0 ? balance.toString() : '',
      payment_mode: 'Cash',
      receipt_number: '',
    });
    setShowCollectPaymentModal(true);
  };

  // Handle Bulk Reminders
  const handleSendReminders = async () => {
    if (!window.confirm('Send urgent fee reminder notices to all defaulter students?')) return;
    try {
      setActionLoading(true);
      const res = await accountantApi.sendReminders();
      setFeedbackMsg({
        type: 'success',
        text: res.message || `Dispatched ${res.count || 0} fee payment reminders.`,
      });
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to dispatch reminders.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Filtered Fees
  // fee item structure: [fee_id, student_id, student_name, amount, due_date, status, paid_amount, balance]
  const filteredFees = useMemo(() => {
    return fees.filter((f) => {
      const [, student_id, student_name, , , status] = f;
      const matchesSearch =
        student_id?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        student_name?.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesFilter = feeStatusFilter === 'All' || status === feeStatusFilter;
      return matchesSearch && matchesFilter;
    });
  }, [fees, searchQuery, feeStatusFilter]);

  // Filtered Defaulters
  const filteredDefaulters = useMemo(() => {
    return defaulters.filter((d) => {
      return (
        d.student_id?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        d.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        d.room_number?.toString().includes(searchQuery)
      );
    });
  }, [defaulters, searchQuery]);

  // Filtered Receipts
  // receipt item structure: [receipt_id, receipt_number, fee_id, student_id, student_name, amount, payment_mode, payment_date, fee_total, fee_status]
  const filteredReceipts = useMemo(() => {
    return receipts.filter((r) => {
      const [, receipt_number, , student_id, student_name] = r;
      return (
        receipt_number?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        student_id?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        student_name?.toLowerCase().includes(searchQuery.toLowerCase())
      );
    });
  }, [receipts, searchQuery]);

  if (loading) {
    return <LoadingSpinner message="Aggregating accounts and fee collections telemetry..." />;
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-5 py-4 rounded-2xl flex items-center justify-between">
          <div>
            <h3 className="font-bold text-sm">Financial Telemetry Offline</h3>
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
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-slate-900 via-slate-800 to-emerald-950 p-6 rounded-3xl text-white shadow-xl shadow-slate-900/10">
        <div>
          <div className="flex items-center gap-2 text-emerald-400 text-xs font-semibold uppercase tracking-wider mb-1">
            <DollarSign className="w-4 h-4" />
            Accounts & Bursar Operations
          </div>
          <h2 className="text-2xl font-black tracking-tight">Hostel Fee Management Desk</h2>
          <p className="text-xs text-slate-300 mt-1">
            Student fee invoicing, payment collections, overdue defaulter enforcement, and official receipts.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => setShowAssignFeeModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-emerald-900/30 transition transform active:scale-95"
          >
            <PlusCircle className="w-4 h-4" />
            Assign Fee
          </button>

          <button
            onClick={() => setShowCollectPaymentModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-blue-900/30 transition transform active:scale-95"
          >
            <CreditCard className="w-4 h-4" />
            Record Payment
          </button>

          <button
            onClick={handleSendReminders}
            disabled={actionLoading}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-amber-900/30 transition transform active:scale-95 disabled:opacity-50"
          >
            <Send className="w-4 h-4" />
            Remind Defaulters
          </button>

          <button
            onClick={loadData}
            title="Refresh Ledger"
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
        {/* Total Collected */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-emerald-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Total Collected</span>
            <div className="w-9 h-9 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <DollarSign className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-slate-800 tracking-tight">
              {formatINR(summary?.total_collected)}
            </h3>
            <div className="flex items-center gap-1.5 mt-2">
              <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                <div
                  className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                  style={{ width: `${Math.min(summary?.collection_rate || 0, 100)}%` }}
                />
              </div>
              <span className="text-xs font-black text-emerald-600 whitespace-nowrap">
                {summary?.collection_rate || 0}%
              </span>
            </div>
          </div>
        </div>

        {/* Pending Dues */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-red-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Outstanding Dues</span>
            <div className="w-9 h-9 rounded-2xl bg-red-50 text-red-600 flex items-center justify-center">
              <AlertCircle className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-red-600 tracking-tight">
              {formatINR(summary?.pending_dues)}
            </h3>
            <p className="text-xs text-slate-500 mt-1">
              From assessed {formatINR(summary?.total_assessed)}
            </p>
          </div>
        </div>

        {/* Defaulters Count */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-amber-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Active Defaulters</span>
            <div className="w-9 h-9 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-slate-800 tracking-tight">
              {summary?.defaulters_count || 0}
            </h3>
            <p className="text-xs text-amber-600 font-semibold mt-1">Residents with overdue balances</p>
          </div>
        </div>

        {/* Today's Collections */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-blue-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Today's Collections</span>
            <div className="w-9 h-9 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center">
              <Receipt className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-blue-600 tracking-tight">
              {formatINR(summary?.today_collected)}
            </h3>
            <p className="text-xs text-slate-500 mt-1">Collected in today's receipts</p>
          </div>
        </div>
      </div>

      {/* Tabs & Filter Bar */}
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
            Breakdown & Analytics
          </button>
          <button
            onClick={() => setActiveTab('fees')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'fees'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <CreditCard className="w-3.5 h-3.5" />
            Fee Invoices ({fees.length})
          </button>
          <button
            onClick={() => setActiveTab('defaulters')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'defaulters'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <ShieldAlert className="w-3.5 h-3.5" />
            Defaulters List ({defaulters.length})
          </button>
          <button
            onClick={() => setActiveTab('receipts')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'receipts'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Receipt className="w-3.5 h-3.5" />
            Receipts ({receipts.length})
          </button>
        </div>

        {/* Search input */}
        <div className="flex items-center gap-2">
          <div className="relative flex-1 md:w-64">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search by ID or name..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:bg-white"
            />
          </div>

          {activeTab === 'fees' && (
            <select
              value={feeStatusFilter}
              onChange={(e) => setFeeStatusFilter(e.target.value)}
              className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="All">All Statuses</option>
              <option value="Paid">Paid</option>
              <option value="Partial">Partial</option>
              <option value="Unpaid">Unpaid</option>
            </select>
          )}
        </div>
      </div>

      {/* Tab 1: Breakdown & Analytics */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Payment Modes Breakdown */}
          <div className="lg:col-span-1 bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
            <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
              <CreditCard className="w-4 h-4 text-emerald-600" />
              Collections by Mode
            </h3>
            <p className="text-xs text-slate-500">
              Distribution of recorded payments across approved channels.
            </p>

            <div className="space-y-3 pt-2">
              {summary?.modes_breakdown &&
                Object.entries(summary.modes_breakdown).map(([mode, amt]) => {
                  const pct = summary.total_collected > 0 ? ((amt / summary.total_collected) * 100).toFixed(1) : 0;
                  return (
                    <div key={mode} className="bg-slate-50 p-3.5 rounded-2xl border border-slate-100">
                      <div className="flex items-center justify-between text-xs font-bold text-slate-700">
                        <span>{mode}</span>
                        <span>{formatINR(amt)} ({pct}%)</span>
                      </div>
                      <div className="w-full bg-slate-200 h-1.5 rounded-full mt-2 overflow-hidden">
                        <div
                          className="bg-emerald-500 h-full rounded-full"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              {(!summary?.modes_breakdown || Object.keys(summary.modes_breakdown).length === 0) && (
                <EmptyState title="No modes recorded" description="No fee payments have been processed yet." />
              )}
            </div>
          </div>

          {/* Recent Collections Table */}
          <div className="lg:col-span-2 bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                  <Receipt className="w-4 h-4 text-blue-600" />
                  Recent Payment Transactions
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Latest 5 verified payment receipts.
                </p>
              </div>
              <button
                onClick={() => setActiveTab('receipts')}
                className="text-xs font-bold text-blue-600 hover:text-blue-700 flex items-center gap-1"
              >
                View All <ArrowUpRight className="w-3.5 h-3.5" />
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                    <th className="py-2.5 px-3">Receipt #</th>
                    <th className="py-2.5 px-3">Student</th>
                    <th className="py-2.5 px-3">Amount</th>
                    <th className="py-2.5 px-3">Mode</th>
                    <th className="py-2.5 px-3">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {receipts.slice(0, 5).map((r) => {
                    const [, receipt_number, , student_id, student_name, amount, payment_mode, payment_date] = r;
                    return (
                      <tr key={receipt_number} className="hover:bg-slate-50/60">
                        <td className="py-3 px-3 font-black text-slate-700">#{receipt_number}</td>
                        <td className="py-3 px-3">
                          <div className="font-bold text-slate-800">{student_name}</div>
                          <div className="text-[10px] text-slate-400 font-mono">{student_id}</div>
                        </td>
                        <td className="py-3 px-3 font-black text-emerald-600">{formatINR(amount)}</td>
                        <td className="py-3 px-3">
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-600">
                            {payment_mode}
                          </span>
                        </td>
                        <td className="py-3 px-3 text-slate-400">{payment_date}</td>
                      </tr>
                    );
                  })}
                  {receipts.length === 0 && (
                    <tr>
                      <td colSpan={5} className="py-8 text-center text-slate-400">
                        No payment transactions recorded yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Fee Invoices Ledger */}
      {activeTab === 'fees' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <CreditCard className="w-4 h-4 text-emerald-600" />
                Student Invoices Ledger
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                All assessed invoices, balances due, and direct payment action.
              </p>
            </div>
            <button
              onClick={() => setShowAssignFeeModal(true)}
              className="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow transition"
            >
              + Assign New Fee
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Fee ID</th>
                  <th className="py-2.5 px-3">Student</th>
                  <th className="py-2.5 px-3">Total Amount</th>
                  <th className="py-2.5 px-3">Paid Amount</th>
                  <th className="py-2.5 px-3">Balance</th>
                  <th className="py-2.5 px-3">Due Date</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredFees.map((f) => {
                  // f = [fee_id, student_id, student_name, amount, due_date, status, paid_amount, balance]
                  const [fee_id, student_id, student_name, amount, due_date, status, paid_amount, balance] = f;
                  const isPaid = status === 'Paid';
                  return (
                    <tr key={fee_id} className="hover:bg-slate-50/60">
                      <td className="py-3 px-3 font-black text-slate-700">#{fee_id}</td>
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-800">{student_name}</div>
                        <div className="text-[10px] text-slate-400 font-mono">{student_id}</div>
                      </td>
                      <td className="py-3 px-3 font-bold text-slate-700">{formatINR(amount)}</td>
                      <td className="py-3 px-3 font-semibold text-emerald-600">{formatINR(paid_amount)}</td>
                      <td className="py-3 px-3 font-black text-red-600">{formatINR(balance)}</td>
                      <td className="py-3 px-3 text-slate-500">{due_date}</td>
                      <td className="py-3 px-3">
                        <span
                          className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase ${
                            isPaid
                              ? 'bg-emerald-50 text-emerald-700'
                              : status === 'Partial'
                              ? 'bg-amber-50 text-amber-700'
                              : 'bg-red-50 text-red-700'
                          }`}
                        >
                          {status}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-right">
                        {!isPaid ? (
                          <button
                            onClick={() => openPaymentForFee(f)}
                            className="px-2.5 py-1 bg-blue-600 hover:bg-blue-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition"
                          >
                            Collect
                          </button>
                        ) : (
                          <span className="text-[11px] text-slate-400 font-medium">Cleared</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
                {filteredFees.length === 0 && (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-slate-400">
                      No invoices found matching criteria.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: Overdue Defaulters */}
      {activeTab === 'defaulters' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <ShieldAlert className="w-4 h-4 text-red-600" />
                Fee Defaulters & Outstanding Balances
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Students with unpaid dues, guardian contact details, and overdue enforcement.
              </p>
            </div>
            <button
              onClick={handleSendReminders}
              disabled={actionLoading}
              className="px-3.5 py-1.5 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow transition disabled:opacity-50"
            >
              Send Notices to All
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Student</th>
                  <th className="py-2.5 px-3">Room</th>
                  <th className="py-2.5 px-3">Contact</th>
                  <th className="py-2.5 px-3">Assessed Fee</th>
                  <th className="py-2.5 px-3">Paid Amount</th>
                  <th className="py-2.5 px-3">Pending Dues</th>
                  <th className="py-2.5 px-3">Due Date</th>
                  <th className="py-2.5 px-3 text-right">Quick Collect</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredDefaulters.map((d) => (
                  <tr key={d.fee_id} className="hover:bg-slate-50/60">
                    <td className="py-3 px-3">
                      <div className="font-bold text-slate-800">{d.name}</div>
                      <div className="text-[10px] text-slate-400 font-mono">{d.student_id}</div>
                    </td>
                    <td className="py-3 px-3 font-semibold text-slate-700">Room {d.room_number || '—'}</td>
                    <td className="py-3 px-3 text-slate-600">
                      <div className="flex items-center gap-1">
                        <Phone className="w-3 h-3 text-slate-400" />
                        <span>{d.phone || '—'}</span>
                      </div>
                      {d.parent_phone && d.parent_phone !== '—' && (
                        <div className="text-[10px] text-slate-400">Parent: {d.parent_phone}</div>
                      )}
                    </td>
                    <td className="py-3 px-3 font-bold text-slate-700">{formatINR(d.total_fee)}</td>
                    <td className="py-3 px-3 font-semibold text-emerald-600">{formatINR(d.paid_amount)}</td>
                    <td className="py-3 px-3 font-black text-red-600">{formatINR(d.pending_amount)}</td>
                    <td className="py-3 px-3 text-slate-500">
                      <div>{d.due_date}</div>
                      {d.days_overdue > 0 && (
                        <span className="text-[10px] text-red-600 font-bold">
                          {d.days_overdue} days overdue
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={() => {
                          setPaymentForm({
                            fee_id: d.fee_id.toString(),
                            amount: d.pending_amount.toString(),
                            payment_mode: 'Cash',
                            receipt_number: '',
                          });
                          setShowCollectPaymentModal(true);
                        }}
                        className="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition"
                      >
                        Record
                      </button>
                    </td>
                  </tr>
                ))}
                {filteredDefaulters.length === 0 && (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-slate-400">
                      No defaulters found! All student accounts are up to date.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 4: Official Receipts */}
      {activeTab === 'receipts' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div>
            <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
              <Receipt className="w-4 h-4 text-blue-600" />
              Official Payment Receipts Archive
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Verified bursar collection receipts with timestamp, payment channel, and fee invoice link.
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Receipt #</th>
                  <th className="py-2.5 px-3">Fee Invoice</th>
                  <th className="py-2.5 px-3">Student</th>
                  <th className="py-2.5 px-3">Amount Paid</th>
                  <th className="py-2.5 px-3">Payment Mode</th>
                  <th className="py-2.5 px-3">Payment Date</th>
                  <th className="py-2.5 px-3">Invoice Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredReceipts.map((r) => {
                  // r = [receipt_id, receipt_number, fee_id, student_id, student_name, amount, payment_mode, payment_date, fee_total, fee_status]
                  const [, receipt_number, fee_id, student_id, student_name, amount, payment_mode, payment_date, , fee_status] = r;
                  return (
                    <tr key={receipt_number} className="hover:bg-slate-50/60">
                      <td className="py-3 px-3 font-black text-blue-600">#{receipt_number}</td>
                      <td className="py-3 px-3 font-semibold text-slate-700">Invoice #{fee_id}</td>
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-800">{student_name}</div>
                        <div className="text-[10px] text-slate-400 font-mono">{student_id}</div>
                      </td>
                      <td className="py-3 px-3 font-black text-emerald-600">{formatINR(amount)}</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-600">
                          {payment_mode}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-slate-500">{payment_date}</td>
                      <td className="py-3 px-3">
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                            fee_status === 'Paid'
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-amber-50 text-amber-700'
                          }`}
                        >
                          {fee_status}
                        </span>
                      </td>
                    </tr>
                  );
                })}
                {filteredReceipts.length === 0 && (
                  <tr>
                    <td colSpan={7} className="py-8 text-center text-slate-400">
                      No payment receipts found matching search.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* MODAL 1: Assign Fee Invoice */}
      {showAssignFeeModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <PlusCircle className="w-4 h-4 text-emerald-600" />
                Assign New Student Fee Invoice
              </h3>
              <button
                onClick={() => setShowAssignFeeModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleAssignFee} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Student Roll / ID Code</label>
                <input
                  type="text"
                  placeholder="e.g. STU005"
                  required
                  value={assignFeeForm.student_id}
                  onChange={(e) => setAssignFeeForm({ ...assignFeeForm, student_id: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 uppercase"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Invoice Amount (₹ INR)</label>
                <input
                  type="number"
                  step="0.01"
                  min="1"
                  placeholder="e.g. 5000"
                  required
                  value={assignFeeForm.amount}
                  onChange={(e) => setAssignFeeForm({ ...assignFeeForm, amount: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Payment Due Date</label>
                <input
                  type="date"
                  required
                  value={assignFeeForm.due_date}
                  onChange={(e) => setAssignFeeForm({ ...assignFeeForm, due_date: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowAssignFeeModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-bold shadow-md shadow-emerald-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Assigning...' : 'Assign Invoice'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 2: Collect Fee Payment */}
      {showCollectPaymentModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <CreditCard className="w-4 h-4 text-blue-600" />
                Record Fee Payment
              </h3>
              <button
                onClick={() => setShowCollectPaymentModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleCollectPayment} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Fee Invoice ID</label>
                <input
                  type="number"
                  placeholder="e.g. 62"
                  required
                  value={paymentForm.fee_id}
                  onChange={(e) => setPaymentForm({ ...paymentForm, fee_id: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Payment Amount (₹ INR)</label>
                <input
                  type="number"
                  step="0.01"
                  min="1"
                  placeholder="e.g. 1500"
                  required
                  value={paymentForm.amount}
                  onChange={(e) => setPaymentForm({ ...paymentForm, amount: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Payment Channel / Mode</label>
                <select
                  value={paymentForm.payment_mode}
                  onChange={(e) => setPaymentForm({ ...paymentForm, payment_mode: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="Cash">Cash</option>
                  <option value="UPI">UPI / QR Code</option>
                  <option value="Bank Transfer">Bank Transfer (NEFT/IMPS)</option>
                  <option value="Cheque">Cheque</option>
                  <option value="Card">Debit / Credit Card</option>
                </select>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Receipt Number (Optional)</label>
                <input
                  type="text"
                  placeholder="Auto-generated if empty"
                  value={paymentForm.receipt_number}
                  onChange={(e) => setPaymentForm({ ...paymentForm, receipt_number: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowCollectPaymentModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold shadow-md shadow-blue-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Recording...' : 'Process Payment'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
