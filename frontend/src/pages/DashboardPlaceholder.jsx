import React from 'react';
import { useAuth } from '../context/AuthContext';
import { LogOut, User, CheckCircle2, Shield } from 'lucide-react';
import { ROLE_DISPLAY_NAMES } from '../utils/constants';

export default function DashboardPlaceholder({ roleTitle }) {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-slate-100 flex flex-col">
      {/* Top Bar */}
      <header className="bg-slate-900 text-white border-b border-slate-800 px-6 py-4 flex items-center justify-between shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center font-bold text-white shadow">
            H
          </div>
          <div>
            <h1 className="font-bold text-base tracking-tight">{roleTitle}</h1>
            <p className="text-xs text-slate-400">Hostel Management System</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden sm:flex flex-col text-right">
            <span className="text-sm font-semibold text-white">{user?.full_name || user?.username}</span>
            <span className="text-xs text-brand-400 font-medium">{ROLE_DISPLAY_NAMES[user?.role] || user?.role}</span>
          </div>
          <button
            onClick={logout}
            className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors"
          >
            <LogOut className="w-4 h-4 text-red-400" />
            <span>Sign Out</span>
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-5xl w-full mx-auto p-6 flex flex-col justify-center">
        <div className="bg-white border border-slate-200 rounded-2xl p-8 shadow-sm text-center">
          <div className="w-16 h-16 bg-emerald-50 text-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-4 border border-emerald-200">
            <CheckCircle2 className="w-8 h-8" />
          </div>
          <h2 className="text-2xl font-bold text-slate-900 mb-2">{roleTitle} Authenticated</h2>
          <p className="text-slate-600 text-sm max-w-lg mx-auto mb-6">
            Stage 1 authentication, session management, and RBAC route protection are working as expected.
          </p>

          <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 max-w-md mx-auto text-left text-sm space-y-2.5">
            <div className="flex justify-between items-center py-1 border-b border-slate-200">
              <span className="text-slate-500 flex items-center gap-2"><User className="w-4 h-4" /> Username:</span>
              <span className="font-semibold text-slate-800">{user?.username}</span>
            </div>
            <div className="flex justify-between items-center py-1 border-b border-slate-200">
              <span className="text-slate-500 flex items-center gap-2"><Shield className="w-4 h-4" /> Role Value (Database):</span>
              <span className="font-mono bg-slate-200 px-2 py-0.5 rounded text-xs text-slate-800">{user?.role}</span>
            </div>
            <div className="flex justify-between items-center py-1">
              <span className="text-slate-500">User ID:</span>
              <span className="font-mono text-slate-700">{user?.id}</span>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
