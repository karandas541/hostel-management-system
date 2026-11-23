import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { ShieldAlert, ArrowLeft } from 'lucide-react';
import { ROLE_DISPLAY_NAMES } from '../utils/constants';

export default function Unauthorized() {
  const { user, getDashboardRoute } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-slate-800 border border-slate-700 rounded-2xl p-8 text-center shadow-2xl">
        <div className="w-16 h-16 bg-red-900/40 border border-red-500/40 rounded-2xl flex items-center justify-center mx-auto mb-5">
          <ShieldAlert className="w-8 h-8 text-red-400" />
        </div>
        <h1 className="text-2xl font-bold text-white mb-2">Access Denied (403 Forbidden)</h1>
        <p className="text-slate-400 text-sm mb-6">
          Your active account (<span className="text-brand-400 font-semibold">{user?.username}</span> with role{' '}
          <span className="text-white font-medium">{ROLE_DISPLAY_NAMES[user?.role] || user?.role}</span>) is not authorized to access this restricted section.
        </p>
        <button
          onClick={() => navigate(getDashboardRoute())}
          className="w-full flex items-center justify-center gap-2 py-3 px-4 bg-brand-600 hover:bg-brand-500 text-white font-medium rounded-xl transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Return to Your Authorized Dashboard</span>
        </button>
      </div>
    </div>
  );
}
