import React from 'react';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { ROLE_DISPLAY_NAMES, ROLE_NAV_ITEMS } from '../../utils/constants';
import { Menu, LogOut, User, ShieldCheck } from 'lucide-react';

export default function Topbar({ onToggleSidebar }) {
  const { user, role, logout } = useAuth();
  const location = useLocation();

  // Determine current page title from role nav items or default
  const navItems = (role && ROLE_NAV_ITEMS[role]) || [];
  const currentNav = navItems.find((item) => item.path === location.pathname);
  const pageTitle = currentNav ? currentNav.label : 'Dashboard';

  return (
    <header className="h-16 bg-white border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between shadow-sm sticky top-0 z-30">
      {/* Left section: Hamburger button + Page Title */}
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="md:hidden p-2 rounded-xl text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-colors"
          aria-label="Toggle navigation menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2">
          <h1 className="text-base sm:text-lg font-bold text-slate-900 tracking-tight">{pageTitle}</h1>
        </div>
      </div>

      {/* Right section: Profile Badge + Logout */}
      <div className="flex items-center gap-3 sm:gap-4">
        {/* User Card */}
        <div className="flex items-center gap-3 pl-3 border-l border-slate-200">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-brand-600 to-indigo-600 flex items-center justify-center text-white text-xs font-bold shadow-sm shadow-brand-500/20">
            {(user?.username || 'U').slice(0, 2).toUpperCase()}
          </div>

          <div className="hidden sm:flex flex-col text-right">
            <div className="flex items-center gap-1.5 justify-end">
              <span className="text-xs font-bold text-slate-900">{user?.full_name || user?.username}</span>
              <ShieldCheck className="w-3.5 h-3.5 text-brand-600" />
            </div>
            <span className="text-[11px] font-medium text-slate-500">
              {ROLE_DISPLAY_NAMES[role] || role}
            </span>
          </div>
        </div>

        {/* Sign Out Button */}
        <button
          onClick={logout}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-600 hover:text-red-600 hover:bg-red-50 border border-slate-200 hover:border-red-200 transition-colors shadow-sm"
          title="Sign Out"
        >
          <LogOut className="w-4 h-4 text-red-500" />
          <span className="hidden sm:inline">Sign Out</span>
        </button>
      </div>
    </header>
  );
}
