import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency, formatIndianDateTime } from '../../utils/formatters';
import {
  TrendingUp, CheckCircle, XCircle, Search, Plus, Mail,
  User, Calendar, CreditCard, FileText, X, Send, Filter,
  DollarSign, Clock, Shield, AlertCircle, Trash2
} from 'lucide-react';
import toast from 'react-hot-toast';

const AdminDeposits = () => {
  const [deposits, setDeposits] = useState([]);
  const [filter, setFilter] = useState('pending');
  const [search, setSearch] = useState('');
  const [selectedDeposits, setSelectedDeposits] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [users, setUsers] = useState([]);
  const [userSearch, setUserSearch] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);
  const [sendingEmail, setSendingEmail] = useState({});

  // New deposit form state
  const [newDeposit, setNewDeposit] = useState({
    userId: '',
    amount: '',
    transactionId: '',
    adminRemark: '',
    createdAt: '',
    autoApprove: true
  });

  useEffect(() => {
    fetchDeposits();
  }, [filter]);

  useEffect(() => {
    // Fetch users for dropdown when creating deposit
    if (showCreateForm && users.length === 0) {
      fetchUsers();
    }
  }, [showCreateForm]);

  const fetchDeposits = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filter !== 'all') params.status = filter;
      if (search) params.search = search;

      const res = await api.get('/admin/deposits', { params });
      const normalized = (res.data || []).map(d => ({ remark: '', ...d }));
      setDeposits(normalized);
    } catch (err) {
      console.error('Failed to fetch deposits:', err);
      toast.error('Failed to fetch deposits');
    } finally {
      setLoading(false);
    }
  };

  const fetchUsers = async () => {
    try {
      const res = await api.get('/admin/users');
      setUsers(res.data || []);
    } catch (err) {
      console.error('Failed to fetch users:', err);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchDeposits();
  };

  const toggleSelect = (depositId) => {
    setSelectedDeposits(prev =>
      prev.includes(depositId) ? prev.filter(id => id !== depositId) : [...prev, depositId]
    );
  };

  const handleBulkApprove = async () => {
    if (selectedDeposits.length === 0) {
      toast.error('Please select deposits first');
      return;
    }

    try {
      const payload = selectedDeposits.map(id => {
        const d = deposits.find(x => x.id === id) || {};
        return { id, remark: d.remark || '' };
      });

      await api.post('/admin/deposits/bulk-approve', { items: payload, approve: true });
      toast.success('Bulk approval completed');
      setSelectedDeposits([]);
      fetchDeposits();
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Bulk approval failed');
    }
  };

  const handleApprove = async (depositId) => {
    try {
      const deposit = deposits.find(d => d.id === depositId) || {};
      await api.post(`/admin/deposits/${depositId}/approve`, { remark: deposit.remark || '' });
      toast.success('Deposit approved! Referral reward triggered if applicable.');
      fetchDeposits();
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Failed to approve deposit');
    }
  };

  const handleReject = async (depositId) => {
    try {
      const deposit = deposits.find(d => d.id === depositId) || {};
      await api.post(`/admin/deposits/${depositId}/reject`, { remark: deposit.remark || '' });
      toast.success('Deposit rejected successfully.');
      fetchDeposits();
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Failed to reject deposit');
    }
  };

  const handleDelete = async (depositId) => {
    if (!window.confirm("Are you sure you want to delete this manual deposit? This will also REVERT the user's wallet balance if it was approved/active.")) {
      return;
    }

    try {
      await api.delete(`/admin/deposits/${depositId}`);
      toast.success('Manual deposit deleted and retracted');
      fetchDeposits();
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Failed to delete deposit');
    }
  };

  const updateRemark = (depositId, value) => {
    setDeposits(prev => prev.map(d => (d.id === depositId ? { ...d, remark: value } : d)));
  };

  // Create manual deposit
  const handleCreateDeposit = async (e) => {
    e.preventDefault();

    if (!selectedUser) {
      toast.error('Please select a user');
      return;
    }

    if (!newDeposit.amount || newDeposit.amount < 20000) {
      toast.error('Minimum deposit amount is ₹20,000');
      return;
    }

    if (!newDeposit.transactionId) {
      toast.error('Transaction ID is required');
      return;
    }

    try {
      const payload = {
        userId: selectedUser.id,
        amount: parseFloat(newDeposit.amount),
        transactionId: newDeposit.transactionId,
        adminRemark: newDeposit.adminRemark || null,
        autoApprove: newDeposit.autoApprove
      };

      if (newDeposit.createdAt) {
        payload.createdAt = new Date(newDeposit.createdAt).toISOString();
      }

      const res = await api.post('/admin/deposits/create-manual', payload);
      toast.success(res.data.message || 'Deposit created successfully');

      // Reset form
      setNewDeposit({
        userId: '',
        amount: '',
        transactionId: '',
        adminRemark: '',
        createdAt: '',
        autoApprove: true
      });
      setSelectedUser(null);
      setShowCreateForm(false);
      fetchDeposits();
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Failed to create deposit');
    }
  };

  // Send email notification
  const handleSendEmail = async (depositId) => {
    setSendingEmail(prev => ({ ...prev, [depositId]: true }));

    try {
      const res = await api.post(`/admin/deposits/${depositId}/send-email`, {});
      if (res.data.success) {
        toast.success(res.data.message);
      } else {
        toast.error(res.data.message || 'Failed to send email');
      }
    } catch (err) {
      console.error(err);
      toast.error(err.response?.data?.detail || 'Failed to send email');
    } finally {
      setSendingEmail(prev => ({ ...prev, [depositId]: false }));
    }
  };

  // Filter users based on search
  const filteredUsers = users.filter(u => {
    const searchLower = userSearch.toLowerCase();
    return (
      (u.name || '').toLowerCase().includes(searchLower) ||
      (u.taiId || '').toLowerCase().includes(searchLower) ||
      (u.email || '').toLowerCase().includes(searchLower)
    );
  }).slice(0, 10);

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="bg-gradient-to-r from-emerald-600 via-green-600 to-teal-600 rounded-2xl p-6 shadow-lg">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 bg-white/20 backdrop-blur-sm rounded-xl flex items-center justify-center">
                <DollarSign className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">Deposits Management</h1>
                <p className="text-emerald-100">Review, approve, and create manual deposits</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <span className="text-white/80">Total: {deposits.length} deposits</span>
              <button
                onClick={() => setShowCreateForm(!showCreateForm)}
                className="flex items-center gap-2 bg-white/20 hover:bg-white/30 backdrop-blur-sm text-white px-4 py-2.5 rounded-xl font-medium transition-all duration-200"
              >
                {showCreateForm ? <X className="w-5 h-5" /> : <Plus className="w-5 h-5" />}
                {showCreateForm ? 'Cancel' : 'Create Manual Deposit'}
              </button>
            </div>
          </div>
        </div>

        {/* Create Manual Deposit Form */}
        {showCreateForm && (
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden animate-in slide-in-from-top-2 duration-200">
            <div className="bg-gradient-to-r from-emerald-50 to-green-50 px-6 py-4 border-b border-gray-100">
              <h2 className="text-lg font-semibold text-gray-800 flex items-center gap-2">
                <CreditCard className="w-5 h-5 text-emerald-600" />
                Create Manual Deposit
              </h2>
              <p className="text-sm text-gray-500 mt-1">Admin/Subadmin can create deposits for users with custom dates</p>
            </div>

            <form onSubmit={handleCreateDeposit} className="p-6 space-y-6">
              {/* User Selection */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-700">Select User *</label>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                  <input
                    type="text"
                    value={userSearch}
                    onChange={(e) => setUserSearch(e.target.value)}
                    placeholder="Search by name, TAI ID, or email..."
                    className="w-full pl-10 pr-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                  />
                </div>

                {userSearch && filteredUsers.length > 0 && !selectedUser && (
                  <div className="bg-white border border-gray-200 rounded-xl shadow-lg max-h-48 overflow-y-auto">
                    {filteredUsers.map(user => (
                      <button
                        key={user.id}
                        type="button"
                        onClick={() => {
                          setSelectedUser(user);
                          setUserSearch('');
                        }}
                        className="w-full px-4 py-3 text-left hover:bg-emerald-50 flex items-center gap-3 border-b last:border-0"
                      >
                        <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-green-600 rounded-full flex items-center justify-center text-white font-semibold text-sm">
                          {user.name?.charAt(0)?.toUpperCase() || 'U'}
                        </div>
                        <div>
                          <p className="font-medium text-gray-900">{user.name}</p>
                          <p className="text-xs text-gray-500">{user.taiId || 'No TAI ID'} • {user.email}</p>
                        </div>
                      </button>
                    ))}
                  </div>
                )}

                {selectedUser && (
                  <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-4 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-12 h-12 bg-gradient-to-br from-emerald-500 to-green-600 rounded-full flex items-center justify-center text-white font-semibold">
                        {selectedUser.name?.charAt(0)?.toUpperCase() || 'U'}
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900">{selectedUser.name}</p>
                        <p className="text-sm text-gray-600">{selectedUser.taiId || 'No TAI ID'} • {selectedUser.email}</p>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setSelectedUser(null)}
                      className="text-gray-400 hover:text-gray-600"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  </div>
                )}
              </div>

              {/* Amount & Transaction ID */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Amount (₹) *</label>
                  <input
                    type="number"
                    placeholder="Min ₹20,000"
                    value={newDeposit.amount}
                    onChange={(e) => setNewDeposit({ ...newDeposit, amount: e.target.value })}
                    className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                    min="20000"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Transaction ID *</label>
                  <input
                    type="text"
                    placeholder="Enter transaction ID"
                    value={newDeposit.transactionId}
                    onChange={(e) => setNewDeposit({ ...newDeposit, transactionId: e.target.value })}
                    className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                    required
                  />
                </div>
              </div>

              {/* Created At & Auto Approve */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">
                    Deposit Date <span className="text-gray-400 font-normal">(Optional - for backdating)</span>
                  </label>
                  <input
                    type="datetime-local"
                    value={newDeposit.createdAt}
                    onChange={(e) => setNewDeposit({ ...newDeposit, createdAt: e.target.value })}
                    className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium text-gray-700">Auto Approve</label>
                  <div className="flex items-center gap-3 mt-2">
                    <button
                      type="button"
                      onClick={() => setNewDeposit({ ...newDeposit, autoApprove: true })}
                      className={`px-4 py-2 rounded-lg font-medium transition-all ${newDeposit.autoApprove
                        ? 'bg-emerald-600 text-white'
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                        }`}
                    >
                      Yes (Active)
                    </button>
                    <button
                      type="button"
                      onClick={() => setNewDeposit({ ...newDeposit, autoApprove: false })}
                      className={`px-4 py-2 rounded-lg font-medium transition-all ${!newDeposit.autoApprove
                        ? 'bg-amber-500 text-white'
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                        }`}
                    >
                      No (Pending)
                    </button>
                  </div>
                </div>
              </div>

              {/* Admin Remark */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-700">Admin Remark (Optional)</label>
                <textarea
                  placeholder="Add any notes or remarks for this deposit..."
                  value={newDeposit.adminRemark}
                  onChange={(e) => setNewDeposit({ ...newDeposit, adminRemark: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                  rows={3}
                />
              </div>

              {/* Submit Button */}
              <div className="flex justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="px-6 py-3 bg-gray-100 text-gray-700 rounded-xl font-medium hover:bg-gray-200 transition-all"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-6 py-3 bg-gradient-to-r from-emerald-600 to-green-600 text-white rounded-xl font-semibold hover:from-emerald-700 hover:to-green-700 transition-all shadow-md"
                >
                  Create Deposit
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Filters & Search */}
        <div className="flex flex-col gap-4">
          {/* Filter Buttons */}
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 bg-white rounded-xl p-1.5 shadow-sm border border-gray-100">
              <Filter className="w-4 h-4 text-gray-400 ml-2" />
              {['pending', 'active', 'rejected', 'all'].map((status) => (
                <button
                  key={status}
                  onClick={() => setFilter(status)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${filter === status
                    ? status === 'pending'
                      ? 'bg-amber-500 text-white'
                      : status === 'active'
                        ? 'bg-emerald-500 text-white'
                        : status === 'rejected'
                          ? 'bg-red-500 text-white'
                          : 'bg-indigo-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                >
                  {status.charAt(0).toUpperCase() + status.slice(1)}
                </button>
              ))}
            </div>
          </div>

          {/* Search */}
          <form onSubmit={handleSearch} className="flex gap-2">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by name, TAI ID, or email..."
                className="w-full pl-12 pr-4 py-3 bg-white border border-gray-200 rounded-xl shadow-sm focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
              />
            </div>
            <button
              type="submit"
              className="bg-emerald-600 hover:bg-emerald-700 text-white font-medium px-6 py-3 rounded-xl shadow-sm transition-all"
            >
              Search
            </button>
          </form>
        </div>

        {/* Bulk Actions */}
        {selectedDeposits.length > 0 && (
          <div className="bg-gradient-to-r from-emerald-50 to-green-50 border border-emerald-200 rounded-xl p-4 animate-in slide-in-from-top-2">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-emerald-700 flex items-center gap-2">
                <CheckCircle className="w-5 h-5" />
                {selectedDeposits.length} deposits selected
              </span>
              <button
                onClick={handleBulkApprove}
                className="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-2 rounded-lg font-semibold transition-all"
              >
                Bulk Approve All
              </button>
            </div>
          </div>
        )}

        {/* Deposits List */}
        <div className="space-y-4">
          {loading && (
            <div className="text-center py-12">
              <div className="w-12 h-12 border-4 border-emerald-200 border-t-emerald-600 rounded-full animate-spin mx-auto"></div>
              <p className="text-gray-500 mt-4">Loading deposits...</p>
            </div>
          )}

          {!loading && deposits.length === 0 && (
            <div className="text-center py-12 bg-white rounded-2xl border border-gray-100">
              <DollarSign className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500 text-lg">No deposits found</p>
              <p className="text-gray-400 text-sm">Try adjusting your filters or search</p>
            </div>
          )}

          {deposits.map((deposit) => (
            <div
              key={deposit.id}
              className={`bg-white rounded-2xl border shadow-sm overflow-hidden transition-all hover:shadow-md ${deposit.isManualDeposit ? 'border-emerald-200' : 'border-gray-100'
                }`}
            >
              {/* Manual Deposit Badge */}
              {deposit.isManualDeposit && (
                <div className="bg-gradient-to-r from-emerald-500 to-green-500 text-white text-xs font-semibold px-4 py-1 flex items-center gap-2">
                  <Shield className="w-3 h-3" />
                  Manual Deposit by {deposit.createdByName || 'Admin'}
                </div>
              )}

              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-start gap-3">
                    {deposit.status === 'pending' && (
                      <input
                        type="checkbox"
                        checked={selectedDeposits.includes(deposit.id)}
                        onChange={() => toggleSelect(deposit.id)}
                        className="mt-1 w-5 h-5 text-emerald-600 border-gray-300 rounded focus:ring-emerald-500"
                      />
                    )}
                    <div className="w-12 h-12 bg-gradient-to-br from-emerald-500 to-green-600 rounded-full flex items-center justify-center text-white font-semibold">
                      {deposit.userName?.charAt(0)?.toUpperCase() || 'U'}
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900 text-lg">{deposit.userName}</h3>
                      <p className="text-sm text-gray-500">{deposit.userEmail}</p>
                      {deposit.userTaiId && (
                        <p className="text-xs text-emerald-600 font-medium mt-0.5">TAI ID: {deposit.userTaiId}</p>
                      )}
                    </div>
                  </div>
                  <span className={`px-3 py-1.5 rounded-full text-xs font-semibold ${deposit.status === 'active' ? 'bg-emerald-100 text-emerald-700' :
                    deposit.status === 'pending' ? 'bg-amber-100 text-amber-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                    {deposit.status.toUpperCase()}
                  </span>
                </div>

                {/* Deposit Info Grid */}
                <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-4">
                  <div className="bg-gray-50 rounded-xl p-3">
                    <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                      <CreditCard className="w-3 h-3" /> Plan
                    </p>
                    <p className="font-semibold text-gray-900">{deposit.planName || '-'}</p>
                  </div>
                  <div className="bg-emerald-50 rounded-xl p-3">
                    <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                      <DollarSign className="w-3 h-3" /> Amount
                    </p>
                    <p className="text-lg font-bold text-emerald-600">
                      {formatIndianCurrency(deposit.amount)}
                    </p>
                  </div>
                  <div className="bg-gray-50 rounded-xl p-3">
                    <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                      <FileText className="w-3 h-3" /> Transaction ID
                    </p>
                    <p className="font-mono text-xs text-gray-900 break-all">{deposit.transactionId}</p>
                  </div>
                  <div className="bg-gray-50 rounded-xl p-3">
                    <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                      <Calendar className="w-3 h-3" /> Created
                    </p>
                    <p className="text-xs text-gray-900">{formatIndianDateTime(deposit.createdAt)}</p>
                  </div>
                  {deposit.createdByName && (
                    <div className="bg-blue-50 rounded-xl p-3">
                      <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                        <User className="w-3 h-3" /> Created By
                      </p>
                      <p className="text-sm font-medium text-blue-700">{deposit.createdByName}</p>
                    </div>
                  )}
                </div>

                {/* Admin Remark Display */}
                {deposit.adminRemark && (
                  <div className="bg-blue-50 border border-blue-200 rounded-xl p-3 mb-4">
                    <p className="text-xs text-blue-600 font-medium mb-1 flex items-center gap-1">
                      <AlertCircle className="w-3 h-3" /> Admin Remark
                    </p>
                    <p className="text-sm text-gray-900">{deposit.adminRemark}</p>
                  </div>
                )}

                {/* Remark display for existing remarks */}
                {deposit.remark && !deposit.adminRemark && (
                  <div className="bg-gray-50 border border-gray-200 rounded-xl p-3 mb-4">
                    <p className="text-xs text-gray-600 mb-1">Remark</p>
                    <p className="text-sm text-gray-900 whitespace-pre-wrap">{deposit.remark}</p>
                  </div>
                )}

                {/* Actions */}
                <div className="flex flex-wrap gap-3">
                  {/* Send Email Button - Always visible for active deposits */}
                  {deposit.status === 'active' && (
                    <button
                      onClick={() => handleSendEmail(deposit.id)}
                      disabled={sendingEmail[deposit.id]}
                      className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium transition-all disabled:opacity-50"
                    >
                      {sendingEmail[deposit.id] ? (
                        <>
                          <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                          Sending...
                        </>
                      ) : (
                        <>
                          <Mail className="w-4 h-4" />
                          Send Email Notification
                        </>
                      )}
                    </button>
                  )}

                  {/* Pending deposit actions */}
                  {deposit.status === 'pending' && (
                    <>
                      <textarea
                        placeholder="Add remark (optional)"
                        className="flex-1 min-w-[200px] border border-gray-300 rounded-lg p-3 focus:ring-2 focus:ring-emerald-500 text-sm"
                        value={deposit.remark || ''}
                        onChange={(e) => updateRemark(deposit.id, e.target.value)}
                        rows={2}
                      />

                      <div className="flex gap-2">
                        <button
                          onClick={() => handleApprove(deposit.id)}
                          className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-3 px-6 rounded-lg transition-all"
                        >
                          <CheckCircle className="w-5 h-5" />
                          Approve
                        </button>
                        <button
                          onClick={() => handleReject(deposit.id)}
                          className="flex items-center gap-2 bg-red-600 hover:bg-red-700 text-white font-semibold py-3 px-6 rounded-lg transition-all"
                        >
                          <XCircle className="w-5 h-5" />
                          Reject
                        </button>
                      </div>
                    </>
                  )}

                  {/* Delete manual deposit option */}
                  {deposit.isManualDeposit && (
                    <button
                      onClick={() => handleDelete(deposit.id)}
                      className="flex items-center gap-2 text-red-600 hover:bg-red-50 px-4 py-2 rounded-lg font-medium transition-all ml-auto border border-red-200"
                      title="Delete Manual Entry"
                    >
                      <Trash2 className="w-4 h-4" />
                      Delete Entry
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
};

export default AdminDeposits;
