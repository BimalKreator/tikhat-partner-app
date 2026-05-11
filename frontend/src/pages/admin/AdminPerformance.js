import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency, formatIndianDate } from '../../utils/formatters';
import {
  TrendingUp,
  Plus,
  X,
  Calendar,
  BarChart3,
  CheckCircle,
  Clock,
  FileText,
  Loader2,
  AlertCircle,
  Zap,
} from 'lucide-react';
import toast, { Toaster } from 'react-hot-toast';

const STATUS_CONFIG = {
  closed: { color: '#22c55e', bg: '#f0fdf4', border: '#bbf7d0', label: 'CLOSED', Icon: CheckCircle },
  active: { color: '#3b82f6', bg: '#eff6ff', border: '#bfdbfe', label: 'ACTIVE', Icon: Zap },
  draft: { color: '#f59e0b', bg: '#fffbeb', border: '#fde68a', label: 'DRAFT', Icon: FileText },
};

const AdminPerformance = () => {
  const [periods, setPeriods] = useState([]);
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [formData, setFormData] = useState({ planId: '', periodStart: '', periodEnd: '', performancePercent: '' });
  const [creating, setCreating] = useState(false);

  useEffect(() => { fetchData(); }, []);

  const fetchData = async () => {
    try {
      const [periodsRes, plansRes] = await Promise.all([
        api.get('/admin/performance-periods'),
        api.get('/plans'),
      ]);
      setPeriods(periodsRes.data);
      setPlans(plansRes.data);
    } catch (err) {
      console.error('Failed to fetch data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setCreating(true);
    try {
      await api.post('/admin/performance-periods', {
        planId: formData.planId,
        periodStart: new Date(formData.periodStart).toISOString(),
        periodEnd: new Date(formData.periodEnd).toISOString(),
        performancePercent: parseFloat(formData.performancePercent),
      });
      toast.success('Performance period created!');
      setShowCreateForm(false);
      setFormData({ planId: '', periodStart: '', periodEnd: '', performancePercent: '' });
      fetchData();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to create period');
    }
    setCreating(false);
  };

  const handleClosePeriod = async (periodId) => {
    if (!window.confirm('This will post profits and commissions. Continue?')) return;
    try {
      const res = await api.post(`/admin/performance-periods/${periodId}/close`);
      toast.success(`${res.data.total_deposits} deposits processed, ₹${res.data.total_profits.toFixed(2)} profits posted!`);
      fetchData();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to close period');
    }
  };

  const selectedPlan = plans.find(p => p.id === formData.planId);

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-500 border-t-transparent" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <Toaster position="top-right" />
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Performance Periods</h1>
            <p className="text-sm text-gray-500 mt-0.5">Manage profit posting and commissions</p>
          </div>
          <button
            onClick={() => setShowCreateForm(!showCreateForm)}
            className={`flex items-center gap-2 font-semibold text-sm px-4 py-2.5 rounded-xl transition-all shadow-md ${showCreateForm
                ? 'bg-gray-200 text-gray-700 hover:bg-gray-300 shadow-none'
                : 'bg-[#0A4683] text-white hover:bg-[#083a6e]'
              }`}
          >
            {showCreateForm ? <X className="w-4 h-4" /> : <Plus className="w-4 h-4" />}
            {showCreateForm ? 'Cancel' : 'Create Period'}
          </button>
        </div>

        {/* Create Form */}
        {showCreateForm && (
          <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider mb-4">New Performance Period</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">Plan</label>
                  <select
                    value={formData.planId}
                    onChange={(e) => setFormData({ ...formData, planId: e.target.value })}
                    required
                    className="w-full px-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white"
                  >
                    <option value="">Select Plan</option>
                    {plans.map(plan => (
                      <option key={plan.id} value={plan.id}>
                        {plan.name} (Max: {plan.maxMonthlyReturnPercent}%)
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">Performance %</label>
                  <div className="relative">
                    <BarChart3 className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                      type="number"
                      step="0.1"
                      max={selectedPlan?.maxMonthlyReturnPercent || 100}
                      value={formData.performancePercent}
                      onChange={(e) => setFormData({ ...formData, performancePercent: e.target.value })}
                      placeholder="e.g. 5.5"
                      required
                      className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">Period Start</label>
                  <div className="relative">
                    <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                      type="date"
                      value={formData.periodStart}
                      onChange={(e) => setFormData({ ...formData, periodStart: e.target.value })}
                      required
                      className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">Period End</label>
                  <div className="relative">
                    <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                      type="date"
                      value={formData.periodEnd}
                      onChange={(e) => setFormData({ ...formData, periodEnd: e.target.value })}
                      required
                      className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white"
                    />
                  </div>
                </div>
              </div>

              <button
                type="submit"
                disabled={creating}
                className="w-full bg-gradient-to-r from-green-500 to-emerald-600 text-white font-semibold py-3 rounded-xl shadow-lg disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {creating ? (
                  <><Loader2 className="w-4 h-4 animate-spin" /> Creating...</>
                ) : (
                  <><Plus className="w-4 h-4" /> Create Period</>
                )}
              </button>
            </form>
          </div>
        )}

        {/* Periods List */}
        <div className="space-y-4">
          {periods.map((period) => {
            const sc = STATUS_CONFIG[period.status] || STATUS_CONFIG.draft;
            const StatusIcon = sc.Icon;
            return (
              <div
                key={period.id}
                className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm hover:shadow-md transition-all"
              >
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="font-bold text-gray-900">{period.planName}</h3>
                    <div className="flex items-center gap-1.5 mt-1 text-xs text-gray-500">
                      <Calendar className="w-3 h-3" />
                      {formatIndianDate(period.periodStart)} — {formatIndianDate(period.periodEnd)}
                    </div>
                  </div>
                  <span
                    className="text-[10px] font-bold px-2.5 py-1 rounded-full flex items-center gap-1"
                    style={{ backgroundColor: sc.bg, color: sc.color, border: `1px solid ${sc.border}` }}
                  >
                    <StatusIcon className="w-3 h-3" />
                    {sc.label}
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3 mb-4">
                  <div className="rounded-xl p-3 bg-blue-50 border border-blue-200">
                    <p className="text-[10px] text-blue-600 uppercase font-bold">Performance %</p>
                    <p className="text-xl font-bold text-blue-700 mt-1">{period.performancePercent}%</p>
                  </div>
                  <div className="rounded-xl p-3 bg-gray-50 border border-gray-200">
                    <p className="text-[10px] text-gray-500 uppercase font-bold">Status</p>
                    <p className="text-lg font-bold text-gray-900 capitalize mt-1">{period.status}</p>
                  </div>
                </div>

                {period.status === 'draft' && (
                  <button
                    onClick={() => handleClosePeriod(period.id)}
                    className="w-full bg-gradient-to-r from-green-500 to-emerald-600 text-white font-semibold py-3 rounded-xl shadow-md hover:shadow-lg transition-all flex items-center justify-center gap-2"
                  >
                    <CheckCircle className="w-4 h-4" />
                    Close Period & Post Profits
                  </button>
                )}
              </div>
            );
          })}

          {periods.length === 0 && (
            <div className="text-center py-16 bg-white rounded-xl border border-gray-200">
              <TrendingUp className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-700 font-semibold">No performance periods yet</p>
              <p className="text-sm text-gray-400 mt-1">Create your first period to start posting profits</p>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
};

export default AdminPerformance;