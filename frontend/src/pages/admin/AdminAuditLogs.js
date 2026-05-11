import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianDateTime } from '../../utils/formatters';
import {
  FileText,
  Download,
  Search,
  Filter,
  User,
  Shield,
  Clock,
  ChevronDown,
  Activity,
  Eye,
} from 'lucide-react';

const ACTION_COLORS = {
  approve: { color: '#22c55e', bg: '#f0fdf4' },
  reject: { color: '#ef4444', bg: '#fef2f2' },
  create: { color: '#3b82f6', bg: '#eff6ff' },
  update: { color: '#f59e0b', bg: '#fffbeb' },
  delete: { color: '#ef4444', bg: '#fef2f2' },
  login: { color: '#6366f1', bg: '#eef2ff' },
};

const getActionColor = (action) => {
  if (!action) return { color: '#6b7280', bg: '#f9fafb' };
  const lower = action.toLowerCase();
  for (const [key, val] of Object.entries(ACTION_COLORS)) {
    if (lower.includes(key)) return val;
  }
  return { color: '#6b7280', bg: '#f9fafb' };
};

const timeAgo = (d) => {
  if (!d) return '';
  const diff = (Date.now() - new Date(d).getTime()) / 1000;
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return formatIndianDateTime(d);
};

const AdminAuditLogs = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [expandedId, setExpandedId] = useState(null);

  useEffect(() => { fetchLogs(); }, []);

  const fetchLogs = async () => {
    try {
      const res = await api.get('/admin/audit-logs');
      setLogs(res.data);
    } catch (err) {
      console.error('Failed to fetch audit logs:', err);
      setLogs([]);
    } finally {
      setLoading(false);
    }
  };

  const handleExportCSV = () => {
    const csv = [
      ['Timestamp', 'Admin', 'Action', 'Resource Type', 'Resource ID'].join(','),
      ...logs.map(log => [
        new Date(log.createdAt).toLocaleString(),
        log.adminName,
        log.action,
        log.resourceType,
        log.resourceId
      ].join(','))
    ].join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `audit_logs_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
  };

  const filtered = logs.filter(l =>
    !search ||
    l.adminName?.toLowerCase().includes(search.toLowerCase()) ||
    l.action?.toLowerCase().includes(search.toLowerCase()) ||
    l.resourceType?.toLowerCase().includes(search.toLowerCase())
  );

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
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Audit Logs</h1>
            <p className="text-sm text-gray-500 mt-0.5">{logs.length} recorded actions</p>
          </div>
          <button
            onClick={handleExportCSV}
            className="flex items-center gap-2 bg-[#0A4683] hover:bg-[#083a6e] text-white font-semibold text-sm px-4 py-2.5 rounded-xl transition-colors shadow-md"
          >
            <Download className="w-4 h-4" />
            Export CSV
          </button>
        </div>

        {/* Search */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search by admin, action, or resource..."
            className="w-full pl-10 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-200 outline-none bg-white"
          />
        </div>

        {/* Logs */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          {/* Desktop Table */}
          <div className="hidden lg:block overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-5 py-3 text-left text-[10px] font-bold text-gray-500 uppercase tracking-wider">Time</th>
                  <th className="px-5 py-3 text-left text-[10px] font-bold text-gray-500 uppercase tracking-wider">Admin</th>
                  <th className="px-5 py-3 text-left text-[10px] font-bold text-gray-500 uppercase tracking-wider">Action</th>
                  <th className="px-5 py-3 text-left text-[10px] font-bold text-gray-500 uppercase tracking-wider">Resource</th>
                  <th className="px-5 py-3 text-left text-[10px] font-bold text-gray-500 uppercase tracking-wider">Changes</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {filtered.length > 0 ? (
                  filtered.map((log) => {
                    const ac = getActionColor(log.action);
                    return (
                      <tr key={log.id} className="hover:bg-gray-50 transition-colors">
                        <td className="px-5 py-3.5">
                          <p className="text-xs text-gray-900">{timeAgo(log.createdAt)}</p>
                          <p className="text-[10px] text-gray-400">{formatIndianDateTime(log.createdAt)}</p>
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="flex items-center gap-2">
                            <div className="w-7 h-7 rounded-full bg-gray-100 flex items-center justify-center">
                              <User className="w-3.5 h-3.5 text-gray-500" />
                            </div>
                            <span className="text-sm font-medium text-gray-900">{log.adminName}</span>
                          </div>
                        </td>
                        <td className="px-5 py-3.5">
                          <span
                            className="text-[10px] font-bold px-2.5 py-1 rounded-full"
                            style={{ backgroundColor: ac.bg, color: ac.color }}
                          >
                            {log.action}
                          </span>
                        </td>
                        <td className="px-5 py-3.5">
                          <p className="text-sm text-gray-900">{log.resourceType}</p>
                          <p className="text-[10px] text-gray-400 font-mono">{log.resourceId}</p>
                        </td>
                        <td className="px-5 py-3.5">
                          {log.changes ? (
                            <button
                              onClick={() => setExpandedId(expandedId === log.id ? null : log.id)}
                              className="text-[10px] text-blue-600 font-semibold hover:underline flex items-center gap-1"
                            >
                              <Eye className="w-3 h-3" />
                              {expandedId === log.id ? 'Hide' : 'View'}
                            </button>
                          ) : (
                            <span className="text-[10px] text-gray-400">—</span>
                          )}
                          {expandedId === log.id && log.changes && (
                            <pre className="mt-2 text-[10px] bg-gray-50 rounded-lg p-2 max-w-xs overflow-auto font-mono text-gray-600">
                              {JSON.stringify(log.changes, null, 2)}
                            </pre>
                          )}
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan="5" className="px-6 py-16 text-center">
                      <Activity className="w-10 h-10 text-gray-300 mx-auto mb-3" />
                      <p className="text-gray-500 font-medium">No audit logs found</p>
                      <p className="text-gray-400 text-sm mt-1">Actions will appear here as they happen</p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Mobile Cards */}
          <div className="lg:hidden divide-y divide-gray-100">
            {filtered.length > 0 ? (
              filtered.map((log) => {
                const ac = getActionColor(log.action);
                return (
                  <div key={log.id} className="px-4 py-3.5">
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center shrink-0">
                          <User className="w-4 h-4 text-gray-500" />
                        </div>
                        <div>
                          <p className="text-sm font-semibold text-gray-900">{log.adminName}</p>
                          <p className="text-[10px] text-gray-400">{timeAgo(log.createdAt)}</p>
                        </div>
                      </div>
                      <span
                        className="text-[10px] font-bold px-2 py-0.5 rounded-full shrink-0"
                        style={{ backgroundColor: ac.bg, color: ac.color }}
                      >
                        {log.action}
                      </span>
                    </div>
                    <p className="text-xs text-gray-600 mt-2">
                      {log.resourceType} <span className="text-gray-400 font-mono">· {log.resourceId}</span>
                    </p>
                  </div>
                );
              })
            ) : (
              <div className="px-6 py-16 text-center">
                <Activity className="w-10 h-10 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-400 text-sm">No logs found</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AdminAuditLogs;