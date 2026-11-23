import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Compass, ArrowLeft } from 'lucide-react';

export default function NotFound() {
  const { getDashboardRoute } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-slate-800 border border-slate-700 rounded-2xl p-8 text-center shadow-2xl">
        <div className="w-16 h-16 bg-slate-700/60 rounded-2xl flex items-center justify-center mx-auto mb-5">
          <Compass className="w-8 h-8 text-slate-300" />
        </div>
        <h1 className="text-2xl font-bold text-white mb-2">Page Not Found (404)</h1>
        <p className="text-slate-400 text-sm mb-6">
          The requested URL path does not exist in the Hostel Management System portal.
        </p>
        <button
          onClick={() => navigate(getDashboardRoute())}
          className="w-full flex items-center justify-center gap-2 py-3 px-4 bg-slate-700 hover:bg-slate-600 text-white font-medium rounded-xl transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </button>
      </div>
    </div>
  );
}
