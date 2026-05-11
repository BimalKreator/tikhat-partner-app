import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency } from '../../utils/formatters';
import {
  Users,
  Shield,
  TrendingUp,
  Clock,
  CheckCircle,
  CreditCard,
  DollarSign,
  ArrowUpRight,
  Headphones,
  Activity,
  FileText,
  Settings,
  ChevronRight,
  BarChart3,
} from 'lucide-react';

const StatCard = ({ label, value, sub, Icon, color, bg, onClick }) => (
  <div
    onClick={onClick}
    className={`bg-white rounded-xl border border-gray-200 p-5 hover:shadow-lg transition-all group ${onClick ? 'cursor-pointer' : ''}`}
  >
    <div className="flex items-center justify-between mb-3">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">{label}</p>
      <div className="p-2.5 rounded-xl" style={{ backgroundColor: bg }}>
        <Icon className="w-5 h-5" style={{ color }} />
      </div>
    </div>
    <p className="text-2xl font-bold text-gray-900">{value}</p>
    {sub && <p className="text-xs text-gray-500 mt-1">{sub}</p>}
    {onClick && (
      <div className="flex items-center gap-1 mt-3 text-xs font-semibold opacity-0 group-hover:opacity-100 transition-opacity" style={{ color }}>
        View details <ChevronRight className="w-3 h-3" />
      </div>
    )}
  </div>
);

const QuickAction = ({ href, Icon, title, desc, borderColor }) => {
  const navigate = useNavigate();
  return (
    <button
      onClick={() => navigate(href)}
      className="bg-white rounded-xl border-2 border-gray-200 p-5 hover:shadow-md transition-all text-left w-full group"
      style={{ '--hover-border': borderColor }}
      onMouseEnter={e => e.currentTarget.style.borderColor = borderColor}
      onMouseLeave={e => e.currentTarget.style.borderColor = '#e5e7eb'}
    >
      <div className="flex items-center gap-3 mb-2">
        <div className="p-2 rounded-lg" style={{ backgroundColor: `${borderColor}15` }}>
          <Icon className="w-5 h-5" style={{ color: borderColor }} />
        </div>
        <h3 className="font-semibold text-gray-900 text-sm">{title}</h3>
      </div>
      <p className="text-xs text-gray-500 leading-relaxed">{desc}</p>
    </button>
  );
};

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    totalUsers: 0,
    kycPending: 0,
    kycApproved: 0,
    totalDeposits: 0,
    totalInvested: 0,
    pendingWithdrawals: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchStats(); }, []);

  const fetchStats = async () => {
    try {
      const res = await api.get('/admin/system/stats');
      setStats(res.data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoading(false);
    }
  };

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
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-sm text-gray-500 mt-0.5">Platform overview and key metrics</p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => navigate('/admin/settings')}
              className="p-2.5 hover:bg-gray-100 rounded-xl transition-colors"
            >
              <Settings className="w-5 h-5 text-gray-500" />
            </button>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label="Total Users"
            value={stats.totalUsers}
            sub="Registered members"
            Icon={Users}
            color="#3b82f6"
            bg="#eff6ff"
            onClick={() => navigate('/admin/users')}
          />
          <StatCard
            label="KYC Pending"
            value={stats.kycPending}
            sub={`${stats.kycApproved || 0} approved`}
            Icon={Clock}
            color="#f59e0b"
            bg="#fffbeb"
            onClick={() => navigate('/admin/kyc')}
          />
          <StatCard
            label="Total Invested"
            value={formatIndianCurrency(stats.totalInvested || 0)}
            sub={`${stats.totalDeposits || 0} deposits`}
            Icon={TrendingUp}
            color="#22c55e"
            bg="#f0fdf4"
            onClick={() => navigate('/admin/deposits')}
          />
          <StatCard
            label="Pending Withdrawals"
            value={stats.pendingWithdrawals}
            sub="Awaiting approval"
            Icon={ArrowUpRight}
            color="#ef4444"
            bg="#fef2f2"
            onClick={() => navigate('/admin/withdrawals')}
          />
        </div>

        {/* Quick Actions */}
        <div>
          <h2 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wider">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <QuickAction
              href="/admin/users"
              Icon={Users}
              title="Users Management"
              desc="Search, create, and manage user accounts"
              borderColor="#3b82f6"
            />
            <QuickAction
              href="/admin/deposits"
              Icon={TrendingUp}
              title="Deposits"
              desc="Review and approve deposit requests"
              borderColor="#22c55e"
            />
            <QuickAction
              href="/admin/kyc"
              Icon={Shield}
              title="KYC Review"
              desc="Verify and approve KYC submissions"
              borderColor="#f59e0b"
            />
            <QuickAction
              href="/admin/earnings"
              Icon={DollarSign}
              title="Daily Sales Report"
              desc="View platform-wide earnings & statistics"
              borderColor="#10b981"
            />
            <QuickAction
              href="/admin/performance"
              Icon={BarChart3}
              title="Performance Periods"
              desc="Manage profit posting and commissions"
              borderColor="#6366f1"
            />
            <QuickAction
              href="/admin/withdrawals"
              Icon={CheckCircle}
              title="Withdrawals"
              desc="Approve and process withdrawal requests"
              borderColor="#0ea5e9"
            />
            <QuickAction
              href="/admin/support"
              Icon={Headphones}
              title="Support Tickets"
              desc="Manage user support and conversations"
              borderColor="#8b5cf6"
            />
            <QuickAction
              href="/admin/mlm-settings"
              Icon={Activity}
              title="MLM Settings"
              desc="Configure commission rates and rewards"
              borderColor="#f97316"
            />
            <QuickAction
              href="/admin/bank-details"
              Icon={CreditCard}
              title="Bank Accounts"
              desc="Manage payout bank / UPI beneficiaries"
              borderColor="#0A4683"
            />
            <QuickAction
              href="/admin/audit-logs"
              Icon={FileText}
              title="Audit Logs"
              desc="Track admin actions and system events"
              borderColor="#6b7280"
            />
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AdminDashboard;