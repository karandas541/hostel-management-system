import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { messApi } from '../../api/messApi';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';
import {
  Utensils,
  Calendar,
  Boxes,
  MessageSquareHeart,
  Star,
  AlertTriangle,
  CheckCircle2,
  Clock,
  PlusCircle,
  RefreshCw,
  Search,
  Megaphone,
  RotateCcw,
  Edit3,
  Trash2,
  Coffee,
  Sun,
  Sunset,
  Moon,
  HeartPulse,
  Layers,
  ArrowUpRight,
  TrendingDown,
  AlertCircle,
} from 'lucide-react';

export default function MessDashboard({ initialTab = 'overview' }) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [stats, setStats] = useState(null);
  const [menu, setMenu] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [feedback, setFeedback] = useState([]);
  const [specialDiets, setSpecialDiets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Search & Filter
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDay, setSelectedDay] = useState('Monday');
  const [inventoryCategoryFilter, setInventoryCategoryFilter] = useState('All');

  // Modals
  const [showEditMenuModal, setShowEditMenuModal] = useState(false);
  const [showAddInventoryModal, setShowAddInventoryModal] = useState(false);
  const [showUpdateStockModal, setShowUpdateStockModal] = useState(false);
  const [showSpecialDietModal, setShowSpecialDietModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Form States
  const [editMenuForm, setEditMenuForm] = useState({
    day: 'Monday',
    breakfast: '',
    lunch: '',
    snacks: '',
    dinner: '',
  });

  const [inventoryForm, setInventoryForm] = useState({
    item_name: '',
    category: 'Grains & Pulses',
    current_stock: '',
    unit: 'kg',
    min_threshold: '',
    cost_per_unit: '',
    supplier_name: 'Local Mandi',
    remarks: '',
  });

  const [stockUpdateItem, setStockUpdateItem] = useState({
    id: null,
    item_name: '',
    current_stock: 0,
    new_stock: '',
    unit: 'kg',
  });

  const [specialDietForm, setSpecialDietForm] = useState({
    student_id: '',
    student_name: '',
    room_number: '',
    diet_type: 'No Onion No Garlic',
    reason: 'Religious / Fasting',
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 86400000 * 7).toISOString().split('T')[0],
  });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [statsRes, menuRes, invRes, feedRes, dietsRes] = await Promise.all([
        messApi.getStats(),
        messApi.getMenu(),
        messApi.getInventory(),
        messApi.getFeedback(),
        messApi.getSpecialDiets(),
      ]);

      setStats(statsRes.data || null);
      setMenu(menuRes.data || []);
      setInventory(invRes.data || []);
      setFeedback(feedRes.data || []);
      setSpecialDiets(dietsRes.data || []);
      if (statsRes.data?.today_day) {
        setSelectedDay(statsRes.data.today_day);
      }
    } catch (err) {
      console.error('Failed to load mess data:', err);
      setError(err?.response?.data?.detail || 'Failed to load dining and mess telemetry.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  useEffect(() => {
    if (initialTab) {
      setActiveTab(initialTab);
    }
  }, [initialTab]);

  // Open Edit Menu Modal
  const openEditMenuForDay = (dayItem) => {
    setEditMenuForm({
      day: dayItem.day_of_week,
      breakfast: dayItem.breakfast,
      lunch: dayItem.lunch,
      snacks: dayItem.snacks,
      dinner: dayItem.dinner,
    });
    setShowEditMenuModal(true);
  };

  // Handle Update Menu
  const handleUpdateMenu = async (e) => {
    e.preventDefault();
    try {
      setActionLoading(true);
      await messApi.updateDayMenu(editMenuForm.day, {
        breakfast: editMenuForm.breakfast,
        lunch: editMenuForm.lunch,
        snacks: editMenuForm.snacks,
        dinner: editMenuForm.dinner,
      });
      setShowEditMenuModal(false);
      setFeedbackMsg({ type: 'success', text: `Menu for ${editMenuForm.day} updated successfully.` });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to update day menu.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Broadcast Menu
  const handleBroadcastMenu = async (day) => {
    try {
      setActionLoading(true);
      const res = await messApi.broadcastMenu(day);
      setFeedbackMsg({ type: 'success', text: res.message || `Broadcasted ${day} menu to all residents.` });
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to broadcast menu.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Reset Menu
  const handleResetMenu = async () => {
    if (!window.confirm('Reset weekly menu back to hostel standard default meals?')) return;
    try {
      setActionLoading(true);
      const res = await messApi.resetMenu();
      setFeedbackMsg({ type: 'success', text: res.message || 'Weekly menu reset to defaults.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to reset menu.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Add Inventory Item
  const handleAddInventory = async (e) => {
    e.preventDefault();
    if (!inventoryForm.item_name || !inventoryForm.current_stock) return;
    try {
      setActionLoading(true);
      await messApi.addInventoryItem({
        item_name: inventoryForm.item_name.trim(),
        category: inventoryForm.category,
        current_stock: parseFloat(inventoryForm.current_stock),
        unit: inventoryForm.unit,
        min_threshold: parseFloat(inventoryForm.min_threshold) || 10,
        cost_per_unit: parseFloat(inventoryForm.cost_per_unit) || 0,
        supplier_name: inventoryForm.supplier_name.trim() || 'Local Mandi',
        remarks: inventoryForm.remarks.trim() || '',
      });
      setShowAddInventoryModal(false);
      setInventoryForm({
        item_name: '',
        category: 'Grains & Pulses',
        current_stock: '',
        unit: 'kg',
        min_threshold: '',
        cost_per_unit: '',
        supplier_name: 'Local Mandi',
        remarks: '',
      });
      setFeedbackMsg({ type: 'success', text: 'Inventory ration item added.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to add inventory item.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Open Stock Update Modal
  const openUpdateStock = (item) => {
    setStockUpdateItem({
      id: item.id,
      item_name: item.item_name,
      current_stock: item.current_stock,
      new_stock: item.current_stock.toString(),
      unit: item.unit,
    });
    setShowUpdateStockModal(true);
  };

  // Handle Update Stock
  const handleUpdateStock = async (e) => {
    e.preventDefault();
    try {
      setActionLoading(true);
      await messApi.updateInventoryStock(stockUpdateItem.id, parseFloat(stockUpdateItem.new_stock));
      setShowUpdateStockModal(false);
      setFeedbackMsg({ type: 'success', text: `Stock level for ${stockUpdateItem.item_name} updated.` });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to update stock.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Delete Inventory Item
  const handleDeleteInventory = async (itemId, itemName) => {
    if (!window.confirm(`Delete "${itemName}" from mess ration inventory?`)) return;
    try {
      setActionLoading(true);
      await messApi.deleteInventoryItem(itemId);
      setFeedbackMsg({ type: 'success', text: `Deleted "${itemName}".` });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to delete inventory item.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Handle Add Special Diet
  const handleAddSpecialDiet = async (e) => {
    e.preventDefault();
    if (!specialDietForm.student_id || !specialDietForm.diet_type) return;
    try {
      setActionLoading(true);
      await messApi.addSpecialDiet({
        student_id: specialDietForm.student_id.trim().toUpperCase(),
        student_name: specialDietForm.student_name.trim(),
        room_number: specialDietForm.room_number.trim(),
        diet_type: specialDietForm.diet_type.trim(),
        reason: specialDietForm.reason.trim(),
        start_date: specialDietForm.start_date,
        end_date: specialDietForm.end_date,
      });
      setShowSpecialDietModal(false);
      setSpecialDietForm({
        student_id: '',
        student_name: '',
        room_number: '',
        diet_type: 'No Onion No Garlic',
        reason: 'Religious / Fasting',
        start_date: new Date().toISOString().split('T')[0],
        end_date: new Date(Date.now() + 86400000 * 7).toISOString().split('T')[0],
      });
      setFeedbackMsg({ type: 'success', text: 'Special dietary requirement registered.' });
      loadData();
    } catch (err) {
      setFeedbackMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to register special diet.',
      });
    } finally {
      setActionLoading(false);
    }
  };

  // Filtered Inventory
  const filteredInventory = useMemo(() => {
    return inventory.filter((item) => {
      const matchesSearch =
        item.item_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.supplier_name?.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory =
        inventoryCategoryFilter === 'All' || item.category === inventoryCategoryFilter;
      return matchesSearch && matchesCategory;
    });
  }, [inventory, searchQuery, inventoryCategoryFilter]);

  // Inventory Categories List
  const categories = useMemo(() => {
    const set = new Set(inventory.map((i) => i.category).filter(Boolean));
    return ['All', ...Array.from(set)];
  }, [inventory]);

  if (loading) {
    return <LoadingSpinner message="Loading dining hall telemetry and kitchen inventory..." />;
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-5 py-4 rounded-2xl flex items-center justify-between">
          <div>
            <h3 className="font-bold text-sm">Mess Telemetry Offline</h3>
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
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-gradient-to-r from-slate-900 via-slate-800 to-amber-950 p-6 rounded-3xl text-white shadow-xl shadow-slate-900/10">
        <div>
          <div className="flex items-center gap-2 text-amber-400 text-xs font-semibold uppercase tracking-wider mb-1">
            <Utensils className="w-4 h-4" />
            Kitchen & Dining Operations
          </div>
          <h2 className="text-2xl font-black tracking-tight">Mess Management Command Desk</h2>
          <p className="text-xs text-slate-300 mt-1">
            Weekly 7-day dining schedule, ration pantry inventory, resident meal ratings, and dietary needs.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => handleBroadcastMenu(stats?.today_day || 'Monday')}
            disabled={actionLoading}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-amber-900/30 transition transform active:scale-95 disabled:opacity-50"
          >
            <Megaphone className="w-4 h-4" />
            Broadcast Today's Menu
          </button>

          <button
            onClick={() => setShowAddInventoryModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-emerald-900/30 transition transform active:scale-95"
          >
            <PlusCircle className="w-4 h-4" />
            Add Ration Item
          </button>

          <button
            onClick={() => setShowSpecialDietModal(true)}
            className="inline-flex items-center gap-2 px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-blue-900/30 transition transform active:scale-95"
          >
            <HeartPulse className="w-4 h-4" />
            Register Diet
          </button>

          <button
            onClick={handleResetMenu}
            disabled={actionLoading}
            title="Reset Weekly Menu to Defaults"
            className="p-2 bg-white/10 hover:bg-white/20 text-white rounded-xl transition"
          >
            <RotateCcw className="w-4 h-4" />
          </button>

          <button
            onClick={loadData}
            title="Refresh Dining Data"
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
        {/* Expected Diners */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-emerald-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Projected Diners</span>
            <div className="w-9 h-9 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Utensils className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-2xl font-black text-slate-800 tracking-tight">
              {stats?.expected_diners || 0}
            </h3>
            <p className="text-xs text-slate-500 mt-1">
              {stats?.on_leave_count || 0} residents away on leave
            </p>
          </div>
        </div>

        {/* Active Meal Status */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-amber-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Current Serving</span>
            <div className="w-9 h-9 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
              <Clock className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <h3 className="text-sm font-black text-slate-800 truncate">
              {stats?.active_meal || 'Dining Active'}
            </h3>
            <p className="text-xs text-amber-700 font-medium truncate mt-1">
              {stats?.active_dishes || 'See daily schedule'}
            </p>
          </div>
        </div>

        {/* Inventory Stock Count */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-blue-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Ration Supplies</span>
            <div className="w-9 h-9 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center">
              <Boxes className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="flex items-center gap-2">
              <h3 className="text-2xl font-black text-slate-800 tracking-tight">
                {stats?.total_items_count || inventory.length} Items
              </h3>
              {stats?.low_stock_count > 0 && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-black bg-red-100 text-red-700">
                  {stats.low_stock_count} Low
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500 mt-1">Stocked pantry ingredients</p>
          </div>
        </div>

        {/* Meal Rating */}
        <div className="bg-white p-5 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden group hover:border-purple-200 transition">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Resident Satisfaction</span>
            <div className="w-9 h-9 rounded-2xl bg-purple-50 text-purple-600 flex items-center justify-center">
              <Star className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-3">
            <div className="flex items-center gap-2">
              <h3 className="text-2xl font-black text-slate-800 tracking-tight">
                {stats?.avg_rating || 4.5}
              </h3>
              <div className="flex items-center text-amber-400">
                <Star className="w-4 h-4 fill-amber-400" />
              </div>
            </div>
            <p className="text-xs text-slate-500 mt-1">From {stats?.total_reviews || feedback.length} reviews</p>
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
            <Calendar className="w-3.5 h-3.5" />
            7-Day Weekly Menu Planner
          </button>
          <button
            onClick={() => setActiveTab('inventory')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'inventory'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Boxes className="w-3.5 h-3.5" />
            Ration & Food Stock ({inventory.length})
          </button>
          <button
            onClick={() => setActiveTab('feedback')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'feedback'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <MessageSquareHeart className="w-3.5 h-3.5" />
            Resident Meal Feedback ({feedback.length})
          </button>
          <button
            onClick={() => setActiveTab('diets')}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'diets'
                ? 'bg-slate-900 text-white shadow-md'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            }`}
          >
            <HeartPulse className="w-3.5 h-3.5" />
            Special Diets ({specialDiets.length})
          </button>
        </div>

        {/* Search input */}
        <div className="flex items-center gap-2">
          {activeTab === 'inventory' && (
            <>
              <div className="relative flex-1 md:w-56">
                <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search item or supplier..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:bg-white"
                />
              </div>
              <select
                value={inventoryCategoryFilter}
                onChange={(e) => setInventoryCategoryFilter(e.target.value)}
                className="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-amber-500"
              >
                {categories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </>
          )}
        </div>
      </div>

      {/* Tab 1: Weekly Menu Planner */}
      {activeTab === 'overview' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between bg-white p-4 rounded-3xl border border-slate-100 shadow-sm">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <Calendar className="w-4 h-4 text-amber-600" />
                Standard 7-Day Cycle Schedule
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Manage Breakfast, Lunch, Evening Snacks, and Dinner for each day of the week.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={handleResetMenu}
                disabled={actionLoading}
                className="px-3.5 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold rounded-xl transition disabled:opacity-50"
              >
                Reset to Standard
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {menu.map((dayItem) => {
              const isToday = dayItem.day_of_week === stats?.today_day;
              return (
                <div
                  key={dayItem.day_of_week}
                  className={`bg-white rounded-3xl p-5 border shadow-sm transition hover:shadow-md flex flex-col justify-between ${
                    isToday ? 'border-amber-400 ring-2 ring-amber-400/20' : 'border-slate-100'
                  }`}
                >
                  <div>
                    <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-3">
                      <div className="flex items-center gap-2">
                        <span className="font-black text-slate-800 text-sm">{dayItem.day_of_week}</span>
                        {isToday && (
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-black bg-amber-500 text-white uppercase">
                            Today
                          </span>
                        )}
                      </div>
                      <button
                        onClick={() => openEditMenuForDay(dayItem)}
                        title="Edit Meals"
                        className="p-1.5 rounded-lg text-slate-400 hover:text-amber-600 hover:bg-amber-50 transition"
                      >
                        <Edit3 className="w-4 h-4" />
                      </button>
                    </div>

                    <div className="space-y-3 text-xs">
                      {/* Breakfast */}
                      <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
                        <div className="flex items-center gap-1.5 text-slate-400 font-bold text-[10px] uppercase mb-1">
                          <Coffee className="w-3.5 h-3.5 text-amber-500" /> Breakfast
                        </div>
                        <p className="text-slate-800 font-medium leading-snug">{dayItem.breakfast}</p>
                      </div>

                      {/* Lunch */}
                      <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
                        <div className="flex items-center gap-1.5 text-slate-400 font-bold text-[10px] uppercase mb-1">
                          <Sun className="w-3.5 h-3.5 text-amber-600" /> Lunch
                        </div>
                        <p className="text-slate-800 font-medium leading-snug">{dayItem.lunch}</p>
                      </div>

                      {/* Snacks */}
                      <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
                        <div className="flex items-center gap-1.5 text-slate-400 font-bold text-[10px] uppercase mb-1">
                          <Sunset className="w-3.5 h-3.5 text-orange-500" /> Evening Snacks
                        </div>
                        <p className="text-slate-800 font-medium leading-snug">{dayItem.snacks}</p>
                      </div>

                      {/* Dinner */}
                      <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
                        <div className="flex items-center gap-1.5 text-slate-400 font-bold text-[10px] uppercase mb-1">
                          <Moon className="w-3.5 h-3.5 text-indigo-500" /> Dinner
                        </div>
                        <p className="text-slate-800 font-medium leading-snug">{dayItem.dinner}</p>
                      </div>
                    </div>
                  </div>

                  <div className="pt-3 mt-3 border-t border-slate-100 flex items-center justify-between text-[10px] text-slate-400">
                    <span>{dayItem.updated_by_name || 'Hostel Chef'}</span>
                    <button
                      onClick={() => handleBroadcastMenu(dayItem.day_of_week)}
                      className="text-amber-600 font-bold hover:underline"
                    >
                      Broadcast
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Tab 2: Ration & Pantry Stock */}
      {activeTab === 'inventory' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <Boxes className="w-4 h-4 text-emerald-600" />
                Pantry Ingredients & Food Supply Ledger
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Track food inventory levels, threshold alerts, restocking dates, and vendor suppliers.
              </p>
            </div>
            <button
              onClick={() => setShowAddInventoryModal(true)}
              className="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow transition"
            >
              + Add Ration Item
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Item Name</th>
                  <th className="py-2.5 px-3">Category</th>
                  <th className="py-2.5 px-3">Current Stock</th>
                  <th className="py-2.5 px-3">Min Threshold</th>
                  <th className="py-2.5 px-3">Supplier</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3 text-right">Stock Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredInventory.map((item) => {
                  const isLow = item.current_stock <= item.min_threshold;
                  return (
                    <tr key={item.id} className="hover:bg-slate-50/60">
                      <td className="py-3 px-3">
                        <div className="font-bold text-slate-800">{item.item_name}</div>
                        {item.remarks && <div className="text-[10px] text-slate-400">{item.remarks}</div>}
                      </td>
                      <td className="py-3 px-3 font-semibold text-slate-600">{item.category}</td>
                      <td className="py-3 px-3">
                        <span className="font-black text-slate-800">
                          {item.current_stock} {item.unit}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-slate-500">
                        {item.min_threshold} {item.unit}
                      </td>
                      <td className="py-3 px-3 text-slate-600">{item.supplier_name}</td>
                      <td className="py-3 px-3">
                        <span
                          className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase ${
                            isLow
                              ? 'bg-red-50 text-red-700'
                              : 'bg-emerald-50 text-emerald-700'
                          }`}
                        >
                          {isLow ? 'Low Stock' : 'Adequate'}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-right space-x-1.5">
                        <button
                          onClick={() => openUpdateStock(item)}
                          className="px-2.5 py-1 bg-blue-600 hover:bg-blue-500 text-white text-[11px] font-bold rounded-lg shadow-sm transition"
                        >
                          Adjust
                        </button>
                        <button
                          onClick={() => handleDeleteInventory(item.id, item.item_name)}
                          className="p-1 text-slate-400 hover:text-red-600 transition"
                          title="Delete item"
                        >
                          <Trash2 className="w-3.5 h-3.5 inline" />
                        </button>
                      </td>
                    </tr>
                  );
                })}
                {filteredInventory.length === 0 && (
                  <tr>
                    <td colSpan={7} className="py-8 text-center text-slate-400">
                      No pantry inventory records found matching search.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: Meal Feedback */}
      {activeTab === 'feedback' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div>
            <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
              <MessageSquareHeart className="w-4 h-4 text-purple-600" />
              Resident Dining Reviews & Taste Ratings
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Verified dining hall feedback on food taste, cleanliness, and portions.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {feedback.map((f) => (
              <div key={f.id} className="bg-slate-50 p-4 rounded-2xl border border-slate-100 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-slate-800 text-xs">{f.student_name}</span>
                    <span className="text-[10px] text-slate-400 font-mono">({f.student_id})</span>
                  </div>
                  <div className="flex items-center gap-1 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full text-amber-700 font-black text-xs">
                    <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
                    <span>{f.rating}</span>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-[10px] text-slate-500">
                  <span className="font-bold text-slate-700">{f.meal_type}</span>
                  <span>•</span>
                  <span>{f.meal_date}</span>
                </div>

                <p className="text-xs text-slate-700 leading-relaxed italic">"{f.comment}"</p>

                {f.action_taken && (
                  <div className="text-[10px] text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-xl font-medium border border-emerald-100">
                    Action taken: {f.action_taken}
                  </div>
                )}
              </div>
            ))}
            {feedback.length === 0 && (
              <div className="col-span-2">
                <EmptyState title="No feedback logged" description="Resident dining ratings will show here." />
              </div>
            )}
          </div>
        </div>
      )}

      {/* Tab 4: Special Diets */}
      {activeTab === 'diets' && (
        <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-black text-slate-800 text-sm tracking-tight flex items-center gap-2">
                <HeartPulse className="w-4 h-4 text-blue-600" />
                Special Medical & Religious Dietary Registry
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Residents requiring fasting meals, allergy exceptions, or religious diets.
              </p>
            </div>
            <button
              onClick={() => setShowSpecialDietModal(true)}
              className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-xl shadow transition"
            >
              + Register Special Diet
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-100 text-slate-400 uppercase font-black tracking-wider">
                  <th className="py-2.5 px-3">Student</th>
                  <th className="py-2.5 px-3">Room</th>
                  <th className="py-2.5 px-3">Diet Type</th>
                  <th className="py-2.5 px-3">Reason</th>
                  <th className="py-2.5 px-3">Duration</th>
                  <th className="py-2.5 px-3 text-right">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {specialDiets.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50/60">
                    <td className="py-3 px-3">
                      <div className="font-bold text-slate-800">{d.student_name}</div>
                      <div className="text-[10px] text-slate-400 font-mono">{d.student_id}</div>
                    </td>
                    <td className="py-3 px-3 font-semibold text-slate-700">Room {d.room_number || '—'}</td>
                    <td className="py-3 px-3 font-bold text-blue-600">{d.diet_type}</td>
                    <td className="py-3 px-3 text-slate-600">{d.reason}</td>
                    <td className="py-3 px-3 text-slate-500">
                      {d.start_date} to {d.end_date}
                    </td>
                    <td className="py-3 px-3 text-right">
                      <span className="px-2.5 py-1 rounded-full text-[10px] font-black uppercase bg-emerald-50 text-emerald-700">
                        {d.status || 'Active'}
                      </span>
                    </td>
                  </tr>
                ))}
                {specialDiets.length === 0 && (
                  <tr>
                    <td colSpan={6} className="py-8 text-center text-slate-400">
                      No special dietary restrictions registered.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* MODAL 1: Edit Menu */}
      {showEditMenuModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl border border-slate-100 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <Calendar className="w-4 h-4 text-amber-600" />
                Update Menu for {editMenuForm.day}
              </h3>
              <button
                onClick={() => setShowEditMenuModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleUpdateMenu} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Breakfast (07:30 - 09:30 AM)</label>
                <input
                  type="text"
                  required
                  value={editMenuForm.breakfast}
                  onChange={(e) => setEditMenuForm({ ...editMenuForm, breakfast: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Lunch (12:30 - 02:30 PM)</label>
                <input
                  type="text"
                  required
                  value={editMenuForm.lunch}
                  onChange={(e) => setEditMenuForm({ ...editMenuForm, lunch: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Evening Snacks (05:00 - 06:30 PM)</label>
                <input
                  type="text"
                  required
                  value={editMenuForm.snacks}
                  onChange={(e) => setEditMenuForm({ ...editMenuForm, snacks: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Dinner (08:00 - 10:00 PM)</label>
                <input
                  type="text"
                  required
                  value={editMenuForm.dinner}
                  onChange={(e) => setEditMenuForm({ ...editMenuForm, dinner: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-amber-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowEditMenuModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white rounded-xl font-bold shadow-md shadow-amber-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Save Meals'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 2: Add Inventory Item */}
      {showAddInventoryModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <Boxes className="w-4 h-4 text-emerald-600" />
                Add New Pantry Supply Item
              </h3>
              <button
                onClick={() => setShowAddInventoryModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleAddInventory} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Item Name</label>
                <input
                  type="text"
                  placeholder="e.g. Mustard Oil / Wheat Flour"
                  required
                  value={inventoryForm.item_name}
                  onChange={(e) => setInventoryForm({ ...inventoryForm, item_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Category</label>
                  <select
                    value={inventoryForm.category}
                    onChange={(e) => setInventoryForm({ ...inventoryForm, category: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="Grains & Pulses">Grains & Pulses</option>
                    <option value="Dairy & Milk">Dairy & Milk</option>
                    <option value="Vegetables & Greens">Vegetables & Greens</option>
                    <option value="Oils & Spices">Oils & Spices</option>
                    <option value="Beverages & Tea">Beverages & Tea</option>
                    <option value="Snacks & Bakery">Snacks & Bakery</option>
                  </select>
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">Stock Unit</label>
                  <select
                    value={inventoryForm.unit}
                    onChange={(e) => setInventoryForm({ ...inventoryForm, unit: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="kg">Kilograms (kg)</option>
                    <option value="L">Liters (L)</option>
                    <option value="packets">Packets</option>
                    <option value="tins">Tins / Cans</option>
                    <option value="pcs">Pieces</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Current Stock Level</label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    placeholder="e.g. 50"
                    required
                    value={inventoryForm.current_stock}
                    onChange={(e) => setInventoryForm({ ...inventoryForm, current_stock: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>

                <div>
                  <label className="block font-bold text-slate-700 mb-1">Low Threshold Level</label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    placeholder="e.g. 10"
                    value={inventoryForm.min_threshold}
                    onChange={(e) => setInventoryForm({ ...inventoryForm, min_threshold: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Supplier Name</label>
                <input
                  type="text"
                  placeholder="e.g. Kisan Mandi Traders"
                  value={inventoryForm.supplier_name}
                  onChange={(e) => setInventoryForm({ ...inventoryForm, supplier_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowAddInventoryModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-bold shadow-md shadow-emerald-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Saving...' : 'Add Item'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 3: Update Stock Level */}
      {showUpdateStockModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-sm w-full p-6 shadow-2xl border border-slate-100">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <Boxes className="w-4 h-4 text-blue-600" />
                Adjust Stock: {stockUpdateItem.item_name}
              </h3>
              <button
                onClick={() => setShowUpdateStockModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleUpdateStock} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">
                  New Current Stock ({stockUpdateItem.unit})
                </label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  required
                  value={stockUpdateItem.new_stock}
                  onChange={(e) => setStockUpdateItem({ ...stockUpdateItem, new_stock: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 text-base font-bold"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowUpdateStockModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold shadow-md shadow-blue-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Updating...' : 'Update Stock'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 4: Register Special Diet */}
      {showSpecialDietModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-100 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <h3 className="font-black text-slate-800 text-sm flex items-center gap-2">
                <HeartPulse className="w-4 h-4 text-blue-600" />
                Register Special Dietary Restriction
              </h3>
              <button
                onClick={() => setShowSpecialDietModal(false)}
                className="text-slate-400 hover:text-slate-600 font-bold"
              >
                &times;
              </button>
            </div>

            <form onSubmit={handleAddSpecialDiet} className="space-y-4 pt-4 text-xs">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Student Roll / ID</label>
                <input
                  type="text"
                  placeholder="e.g. STU005"
                  required
                  value={specialDietForm.student_id}
                  onChange={(e) => setSpecialDietForm({ ...specialDietForm, student_id: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 uppercase"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Student Name</label>
                  <input
                    type="text"
                    placeholder="e.g. Nitin Rawat"
                    required
                    value={specialDietForm.student_name}
                    onChange={(e) => setSpecialDietForm({ ...specialDietForm, student_name: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Room #</label>
                  <input
                    type="text"
                    placeholder="e.g. 102"
                    required
                    value={specialDietForm.room_number}
                    onChange={(e) => setSpecialDietForm({ ...specialDietForm, room_number: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Diet Type</label>
                <input
                  type="text"
                  placeholder="e.g. No Onion No Garlic / Diabetic / Gluten-Free"
                  required
                  value={specialDietForm.diet_type}
                  onChange={(e) => setSpecialDietForm({ ...specialDietForm, diet_type: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Medical / Religious Reason</label>
                <input
                  type="text"
                  placeholder="e.g. Navratri Fast / Doctor Prescription"
                  required
                  value={specialDietForm.reason}
                  onChange={(e) => setSpecialDietForm({ ...specialDietForm, reason: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Start Date</label>
                  <input
                    type="date"
                    required
                    value={specialDietForm.start_date}
                    onChange={(e) => setSpecialDietForm({ ...specialDietForm, start_date: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block font-bold text-slate-700 mb-1">End Date</label>
                  <input
                    type="date"
                    required
                    value={specialDietForm.end_date}
                    onChange={(e) => setSpecialDietForm({ ...specialDietForm, end_date: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowSpecialDietModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl font-bold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold shadow-md shadow-blue-900/20 transition disabled:opacity-50"
                >
                  {actionLoading ? 'Registering...' : 'Register Diet'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
