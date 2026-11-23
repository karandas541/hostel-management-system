import React from 'react';
import { useAuth } from '../context/AuthContext';
import { ROLE_DISPLAY_NAMES } from '../utils/constants';
import { CheckCircle2, Shield, Layers, FileCode2 } from 'lucide-react';

export default function PlaceholderView({
  title,
  description,
  stage = 'Stage 3+',
  endpoints = [],
}) {
  const { user, role } = useAuth();

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Header Banner */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-brand-50 text-brand-700 border border-brand-200/60">
              {stage} Module
            </span>
            <span className="text-xs text-slate-400">•</span>
            <span className="text-xs font-medium text-slate-500">
              {ROLE_DISPLAY_NAMES[role] || role}
            </span>
          </div>
          <h2 className="text-xl sm:text-2xl font-bold text-slate-900 mt-1 tracking-tight">{title}</h2>
          <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-2xl">
            {description || 'This module layout shell is configured and ready for business component integration.'}
          </p>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-100 border border-slate-200 text-xs font-semibold text-slate-700">
            <Shield className="w-3.5 h-3.5 text-brand-600" />
            <span>Role: {role}</span>
          </div>
        </div>
      </div>

      {/* Architecture Card */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
        <div className="flex items-center gap-2 text-sm font-bold text-slate-900 mb-3">
          <Layers className="w-4 h-4 text-brand-600" />
          <span>Stage 2 Navigation & Shell Integration Verified</span>
        </div>
        <p className="text-xs text-slate-600 mb-4">
          The layout shell, role-based sidebar routing, Topbar context, and active navigation highlights are active.
        </p>

        {endpoints.length > 0 && (
          <div className="mt-4 pt-4 border-t border-slate-100">
            <div className="text-xs font-semibold text-slate-700 mb-2 flex items-center gap-1.5">
              <FileCode2 className="w-3.5 h-3.5 text-slate-500" />
              <span>Mapped Backend REST Endpoints:</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {endpoints.map((ep, idx) => (
                <span
                  key={idx}
                  className="font-mono text-[11px] bg-slate-100 text-slate-700 border border-slate-200 px-2.5 py-1 rounded-lg"
                >
                  {ep}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
