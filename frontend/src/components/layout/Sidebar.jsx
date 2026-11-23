import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { ROLE_NAV_ITEMS, ROLE_DISPLAY_NAMES } from '../../utils/constants';
import {
  Building2,
  LayoutDashboard,
  Receipt,
  Users,
  ScrollText,
  BedDouble,
  CalendarCheck,
  AlertCircle,
  FileText,
  User,
  CreditCard,
  Utensils,
  UserX,
  Shield,
  ArrowLeftRight,
  UserCheck,
  Package,
  ClipboardList,
  UtensilsCrossed,
  Calendar,
  Boxes,
  MessageSquareHeart,
  Clock,
  FileSignature,
  HelpCircle,
  X,
  LogOut,
} from 'lucide-react';

const ICON_MAP = {
  LayoutDashboard,
  Receipt,
  Users,
  ScrollText,
  BedDouble,
  CalendarCheck,
  AlertCircle,
  FileText,
  User,
  CreditCard,
  Utensils,
  UserX,
  Shield,
  ArrowLeftRight,
  UserCheck,
  Package,
  ClipboardList,
  UtensilsCrossed,
  Calendar,
  Boxes,
  MessageSquareHeart,
  Clock,
  FileSignature,
  HelpCircle,
};

export default function Sidebar({ isOpen, onClose }) {
  const { user, role, logout } = useAuth();
  const navItems = (role && ROLE_NAV_ITEMS[role]) || [];

  return (
    <>
      {/* Mobile Backdrop Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm z-40 md:hidden transition-opacity"
          onClick={onClose}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed md:static inset-y-0 left-0 z-50 w-64 bg-slate-900 border-r border-slate-800 flex flex-col transition-transform duration-300 ease-in-out md:translate-x-0 ${
          isOpen ? 'translate-x-0 shadow-2xl' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 flex items-center justify-between px-5 border-b border-slate-800/80 bg-slate-950/40">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center text-white flex-shrink-0 shadow-md shadow-brand-600/30">
              <Building2 className="w-5 h-5" />
            </div>
            <div className="flex flex-col truncate">
              <span className="font-bold text-sm text-white tracking-tight truncate">
                Hostel Management System
              </span>
              <span className="text-[11px] text-brand-400 font-medium">Enterprise Portal</span>
            </div>
          </div>

          {/* Close button for mobile */}
          <button
            onClick={onClose}
            className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Role Badge Indicator */}
        <div className="px-5 py-3 bg-slate-900/60 border-b border-slate-800/60">
          <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Current Workspace</div>
          <div className="text-xs font-semibold text-slate-200 mt-0.5 truncate">
            {ROLE_DISPLAY_NAMES[role] || role}
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {navItems.map((item) => {
            const IconComponent = ICON_MAP[item.icon] || LayoutDashboard;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.end}
                onClick={() => onClose && onClose()}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-brand-600 text-white shadow-md shadow-brand-600/20 font-semibold'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                  }`
                }
              >
                <IconComponent className="w-4 h-4 flex-shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* User Footer Panel */}
        <div className="p-3 border-t border-slate-800/80 bg-slate-950/40">
          <div className="flex items-center justify-between p-2 rounded-xl bg-slate-800/40 border border-slate-800/60">
            <div className="flex items-center gap-2.5 overflow-hidden">
              <div className="w-8 h-8 rounded-lg bg-slate-700 flex items-center justify-center text-xs font-bold text-slate-200 flex-shrink-0">
                {(user?.username || 'U').slice(0, 2).toUpperCase()}
              </div>
              <div className="flex flex-col truncate">
                <span className="text-xs font-semibold text-white truncate">{user?.username}</span>
                <span className="text-[10px] text-slate-400 truncate">ID: #{user?.id}</span>
              </div>
            </div>

            <button
              onClick={logout}
              title="Sign Out"
              className="p-1.5 rounded-lg text-slate-400 hover:text-red-400 hover:bg-red-950/30 transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
