import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import {
  Settings,
  Power,
  CreditCard,
  Shield,
  AlertTriangle,
  ToggleLeft,
  ToggleRight,
  Building,
  Wallet,
  Loader2,
  CheckCircle,
} from 'lucide-react';
import toast, { Toaster } from 'react-hot-toast';

const ToggleSwitch = ({ enabled, onToggle, saving, colorOn = '#22c55e', colorOff = '#d1d5db' }) => (
  <button
    onClick={onToggle}
    disabled={saving}
    className="relative inline-flex h-7 w-12 items-center rounded-full transition-colors duration-300 disabled:opacity-60"
    style={{ backgroundColor: enabled ? colorOn : colorOff }}
  >
    <span
      className="inline-block h-5 w-5 transform rounded-full bg-white shadow-md transition-transform duration-300"
      style={{ transform: enabled ? 'translateX(24px)' : 'translateX(4px)' }}
    />
  </button>
);

const SettingRow = ({ title, desc, enabled, onToggle, saving, icon: Icon, iconColor, dangerMode }) => (
  <div className={`flex items-center justify-between p-4 rounded-xl border transition-all ${dangerMode && enabled
      ? 'border-red-200 bg-red-50'
      : enabled
        ? 'border-green-200 bg-green-50/50'
        : 'border-gray-200 bg-gray-50'
    }`}>
    <div className="flex items-center gap-3">
      <div
        className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0"
        style={{ backgroundColor: `${iconColor}15` }}
      >
        <Icon className="w-5 h-5" style={{ color: iconColor }} />
      </div>
      <div>
        <p className="text-sm font-semibold text-gray-900">{title}</p>
        <p className="text-xs text-gray-500">{desc}</p>
      </div>
    </div>
    <div className="flex items-center gap-2">
      <span className={`text-[10px] font-bold uppercase ${enabled ? (dangerMode ? 'text-red-500' : 'text-green-500') : 'text-gray-400'}`}>
        {enabled ? 'On' : 'Off'}
      </span>
      <ToggleSwitch
        enabled={enabled}
        onToggle={onToggle}
        saving={saving}
        colorOn={dangerMode ? '#ef4444' : '#22c55e'}
      />
    </div>
  </div>
);

const AdminSystemSettings = () => {
  const [config, setConfig] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => { fetchConfig(); }, []);

  const fetchConfig = async () => {
    try {
      const res = await api.get('/admin/config');
      setConfig(res.data);
    } catch (err) {
      console.error('Failed to fetch config:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleToggle = async (key, value) => {
    setSaving(true);
    try {
      await api.post('/admin/config', null, { params: { key, value } });
      setConfig({ ...config, [key]: value });
      toast.success(`${key.replace(/_/g, ' ')} ${value ? 'enabled' : 'disabled'}`);
    } catch (err) {
      toast.error('Failed to update setting');
    }
    setSaving(false);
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
      <Toaster position="top-right" />
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-gray-900">System Settings</h1>
          <p className="text-sm text-gray-500 mt-0.5">Configure platform behavior and features</p>
        </div>

        {/* Feature Flags */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Settings className="w-5 h-5 text-gray-500" />
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">Feature Flags</h2>
          </div>
          <div className="space-y-3">
            <SettingRow
              title="Commissions Enabled"
              desc="Enable/disable commission calculations globally"
              enabled={config.commissions_enabled}
              onToggle={() => handleToggle('commissions_enabled', !config.commissions_enabled)}
              saving={saving}
              icon={Wallet}
              iconColor="#22c55e"
            />
            <SettingRow
              title="Withdrawals Enabled"
              desc="Enable/disable withdrawal requests"
              enabled={config.withdrawals_enabled}
              onToggle={() => handleToggle('withdrawals_enabled', !config.withdrawals_enabled)}
              saving={saving}
              icon={Power}
              iconColor="#3b82f6"
            />
            <SettingRow
              title="Maintenance Mode"
              desc="Put platform in maintenance mode — users will see an offline page"
              enabled={config.maintenance_mode}
              onToggle={() => handleToggle('maintenance_mode', !config.maintenance_mode)}
              saving={saving}
              icon={AlertTriangle}
              iconColor="#ef4444"
              dangerMode
            />
          </div>
        </div>

        {/* Bank Details */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Building className="w-5 h-5 text-[#0A4683]" />
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">Platform Bank Account</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {[
              { label: 'Account Name', value: config.bank_account_name, Icon: CreditCard, color: '#3b82f6' },
              { label: 'Account Number', value: config.bank_account_number, Icon: Shield, color: '#6366f1' },
              { label: 'IFSC Code', value: config.bank_ifsc, Icon: Building, color: '#0A4683' },
              { label: 'UPI ID', value: config.upi_id, Icon: Wallet, color: '#22c55e' },
            ].map(({ label, value, Icon, color }) => (
              <div key={label} className="rounded-xl p-3.5 border border-gray-200 bg-gray-50">
                <div className="flex items-center gap-2 mb-1.5">
                  <Icon className="w-3.5 h-3.5" style={{ color }} />
                  <p className="text-[10px] text-gray-500 uppercase font-bold tracking-wider">{label}</p>
                </div>
                <p className="text-sm font-mono font-semibold text-gray-900">{value || '—'}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AdminSystemSettings;