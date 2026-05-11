import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import toast, { Toaster } from 'react-hot-toast';
import { formatIndianCurrency } from '../../utils/formatters';
import { Users, Search, Plus, Ban, Check, X, Shield, UserPlus, Filter, ChevronDown, Percent } from 'lucide-react';

const AdminUsers = () => {
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [roleFilter, setRoleFilter] = useState('all'); // New: filter by role
  const [tfpIdSearch, setTfpIdSearch] = useState(''); // New: search by TFP ID
  const [selectedUsers, setSelectedUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newUser, setNewUser] = useState({ name: '', email: '', phone: '', password: '', createdAt: '', earningPercentage: '' });

  useEffect(() => {
    fetchUsers();
  }, [filter, roleFilter, tfpIdSearch]);

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const res = await api.get('/admin/users', { params: search ? { search } : {} });
      let allUsers = res.data;

      // Apply status filter
      if (filter === 'pending') {
        allUsers = allUsers.filter(u => u.status === 'pending');
      } else if (filter === 'approved') {
        allUsers = allUsers.filter(u => u.status === 'approved');
      }

      // Apply role filter
      if (roleFilter !== 'all') {
        allUsers = allUsers.filter(u => u.role === roleFilter);
      }

      // Apply TFP ID search
      if (tfpIdSearch.trim()) {
        allUsers = allUsers.filter(u =>
          u.taiId && u.taiId.toLowerCase().includes(tfpIdSearch.toLowerCase().trim())
        );
      }

      setUsers(allUsers);
    } catch (err) {
      toast.error('Failed to fetch users');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchUsers();
  };

  const validateUserForm = () => {
    if (!newUser.name.trim()) return 'Name is required';
    if (!newUser.email.trim()) return 'Email is required';
    if (!/\S+@\S+\.\S+/.test(newUser.email)) return 'Invalid email address';
    if (!/^\d{10}$/.test(newUser.phone)) return 'Phone number must be 10 digits';
    if (!newUser.password || newUser.password.length < 6)
      return 'Password must be at least 6 characters';
    return null;
  };

  const handleCreateUser = async (e) => {
    e.preventDefault();
    const validationError = validateUserForm();
    if (validationError) {
      toast.error(validationError);
      return;
    }

    try {
      const payload = {
        name: newUser.name,
        email: newUser.email,
        phone: newUser.phone,
        password: newUser.password,
      };

      if (newUser.createdAt) {
        payload.createdAt = new Date(newUser.createdAt).toISOString();
      }

      if (newUser.earningPercentage !== '' && newUser.earningPercentage !== null) {
        const pct = parseFloat(newUser.earningPercentage);
        if (!isNaN(pct) && pct >= 0 && pct <= 100) {
          payload.earningPercentage = pct;
        }
      }

      const res = await api.post('/admin/users/create', payload);
      toast.success(res.data?.message || 'User created successfully!');
      setShowCreateForm(false);
      setNewUser({ name: '', email: '', phone: '', password: '', createdAt: '', earningPercentage: '' });
      fetchUsers();
    } catch (err) {
      const message = err.response?.data?.detail || 'Failed to create user';
      toast.error(message);
    }
  };

  const handleBulkAction = async (action) => {
    if (selectedUsers.length === 0) return toast.error('Please select users first');
    if (!window.confirm(`Are you sure to ${action} ${selectedUsers.length} users?`)) return;

    try {
      await api.post('/admin/users/bulk-action', { user_ids: selectedUsers, action });
      toast.success(`Bulk ${action} completed successfully`);
      setSelectedUsers([]);
      fetchUsers();
    } catch {
      toast.error(`Failed to ${action} users`);
    }
  };

  const toggleSelectUser = (userId) => {
    setSelectedUsers(prev =>
      prev.includes(userId) ? prev.filter(id => id !== userId) : [...prev, userId]
    );
  };

  const toggleSelectAll = () => {
    setSelectedUsers(
      selectedUsers.length === users.length ? [] : users.map(u => u.id)
    );
  };

  const handleApproveRegistration = async (userId, approve) => {
    try {
      await api.post(`/admin/users/${userId}/approve-registration`, null, { params: { approve } });
      toast.success(`User ${approve ? 'approved' : 'rejected'} successfully`);
      fetchUsers();
    } catch {
      toast.error('Failed to process registration');
    }
  };

  const handleToggleActive = async (userId, active) => {
    try {
      const res = await api.post(`/admin/users/${userId}/toggle-active`, null, { params: { active } });
      const taiId = res.data?.taiId;
      const status = res.data?.status ?? (active ? 'approved' : 'pending');

      setUsers(prev =>
        prev.map(u =>
          u.id === userId ? { ...u, active, status, taiId: taiId ?? u.taiId } : u
        )
      );

      toast.success(`User ${active ? 'activated' : 'deactivated'} successfully`);
    } catch (err) {
      console.error(err);
      const message = err.response?.data?.detail || 'Failed to update user status';
      toast.error(message);
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    try {
      const res = await api.post(`/admin/users/${userId}/update-role`, { role: newRole });

      setUsers(prev =>
        prev.map(u =>
          u.id === userId ? { ...u, role: newRole } : u
        )
      );

      toast.success(res.data?.message || `Role updated to ${newRole}`);
    } catch (err) {
      console.error(err);
      const message = err.response?.data?.detail || 'Failed to update user role';
      toast.error(message);
    }
  };

  const getRoleBadgeStyle = (role) => {
    switch (role) {
      case 'admin':
        return 'bg-gradient-to-r from-purple-500 to-purple-600 text-white';
      case 'subadmin':
        return 'bg-gradient-to-r from-blue-500 to-blue-600 text-white';
      default:
        return 'bg-gray-100 text-gray-700 border border-gray-300';
    }
  };

  const getStatusBadgeStyle = (status) => {
    switch (status) {
      case 'approved':
        return 'bg-emerald-100 text-emerald-700 border border-emerald-200';
      case 'pending':
        return 'bg-amber-100 text-amber-700 border border-amber-200';
      case 'rejected':
        return 'bg-red-100 text-red-700 border border-red-200';
      default:
        return 'bg-gray-100 text-gray-600 border border-gray-200';
    }
  };

  const getKycBadgeStyle = (kycStatus) => {
    switch (kycStatus) {
      case 'Approved':
        return 'bg-emerald-100 text-emerald-700';
      case 'Pending':
        return 'bg-amber-100 text-amber-700';
      default:
        return 'bg-gray-100 text-gray-600';
    }
  };

  return (
    <Layout>
      <Toaster position="top-right" toastOptions={{ duration: 4000 }} />
      <div className="space-y-6 p-2">

        {/* Header Section */}
        <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500 rounded-2xl p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-white/20 backdrop-blur-sm rounded-xl">
                <Users className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-2xl md:text-3xl font-bold text-white">Users Management</h1>
                <p className="text-white/80 mt-1">
                  {users.length} total users
                </p>
              </div>
            </div>
            <button
              onClick={() => setShowCreateForm(!showCreateForm)}
              className="flex items-center gap-2 bg-white text-indigo-600 hover:bg-indigo-50 font-semibold px-5 py-2.5 rounded-xl shadow-md transition-all duration-200 hover:shadow-lg"
            >
              {showCreateForm ? <X className="w-5 h-5" /> : <UserPlus className="w-5 h-5" />}
              <span className="hidden sm:inline">{showCreateForm ? 'Cancel' : 'Create User'}</span>
            </button>
          </div>
        </div>

        {/* Create User Form */}
        {showCreateForm && (
          <div className="bg-white rounded-2xl border border-gray-100 p-6 shadow-lg animate-in slide-in-from-top-2 duration-300">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 bg-indigo-100 rounded-lg">
                <UserPlus className="w-5 h-5 text-indigo-600" />
              </div>
              <h2 className="text-xl font-bold text-gray-900">Create New User</h2>
            </div>
            <form onSubmit={handleCreateUser} className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700">Full Name</label>
                <input
                  type="text"
                  placeholder="Enter full name"
                  value={newUser.name}
                  onChange={(e) => setNewUser({ ...newUser, name: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700">Email Address</label>
                <input
                  type="email"
                  placeholder="Enter email"
                  value={newUser.email}
                  onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700">Phone Number</label>
                <input
                  type="tel"
                  placeholder="10 digit phone number"
                  value={newUser.phone}
                  onChange={(e) => setNewUser({ ...newUser, phone: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700">Password</label>
                <input
                  type="password"
                  placeholder="Min 6 characters"
                  value={newUser.password}
                  onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700">
                  Registration Date <span className="text-gray-400 font-normal">(Optional)</span>
                </label>
                <input
                  type="datetime-local"
                  value={newUser.createdAt}
                  onChange={(e) => setNewUser({ ...newUser, createdAt: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium text-gray-700 flex items-center gap-1.5">
                  <Percent className="w-4 h-4 text-indigo-500" />
                  Earning % <span className="text-gray-400 font-normal">(Optional)</span>
                </label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  step="0.01"
                  placeholder="e.g. 4 or 8"
                  value={newUser.earningPercentage}
                  onChange={(e) => setNewUser({ ...newUser, earningPercentage: e.target.value })}
                  className="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
                />
                <p className="text-xs text-gray-400">Set the earning percentage (0-100) for this user</p>
              </div>
              <button
                type="submit"
                className="md:col-span-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold py-3 rounded-xl shadow-md transition-all duration-200 hover:shadow-lg"
              >
                Create User
              </button>
            </form>
          </div>
        )}

        {/* Filters & Search Row */}
        <div className="flex flex-col gap-4">
          {/* First Row: Status & Role Filters */}
          <div className="flex flex-wrap items-center gap-3">
            {/* Status Filter */}
            <div className="flex items-center gap-2 bg-white rounded-xl p-1.5 shadow-sm border border-gray-100">
              <span className="text-xs font-medium text-gray-500 ml-2">Status:</span>
              {['all', 'pending', 'approved'].map((f) => (
                <button
                  key={f}
                  onClick={() => setFilter(f)}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${filter === f
                      ? f === 'pending'
                        ? 'bg-amber-500 text-white shadow-sm'
                        : f === 'approved'
                          ? 'bg-emerald-500 text-white shadow-sm'
                          : 'bg-indigo-600 text-white shadow-sm'
                      : 'text-gray-600 hover:bg-gray-100'
                    }`}
                >
                  {f === 'all' ? 'All' : f.charAt(0).toUpperCase() + f.slice(1)}
                </button>
              ))}
            </div>

            {/* Role Filter */}
            <div className="flex items-center gap-2 bg-white rounded-xl p-1.5 shadow-sm border border-gray-100">
              <span className="text-xs font-medium text-gray-500 ml-2">Role:</span>
              {['all', 'user', 'subadmin', 'admin'].map((r) => (
                <button
                  key={r}
                  onClick={() => setRoleFilter(r)}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${roleFilter === r
                      ? r === 'admin'
                        ? 'bg-purple-600 text-white shadow-sm'
                        : r === 'subadmin'
                          ? 'bg-blue-500 text-white shadow-sm'
                          : r === 'user'
                            ? 'bg-gray-600 text-white shadow-sm'
                            : 'bg-indigo-600 text-white shadow-sm'
                      : 'text-gray-600 hover:bg-gray-100'
                    }`}
                >
                  {r === 'all' ? 'All' : r.charAt(0).toUpperCase() + r.slice(1)}
                </button>
              ))}
            </div>

            {/* TFP ID Search */}
            <div className="flex items-center gap-2 bg-white rounded-xl px-3 py-1.5 shadow-sm border border-gray-100">
              <span className="text-xs font-medium text-gray-500 whitespace-nowrap">TFP ID:</span>
              <input
                type="text"
                value={tfpIdSearch}
                onChange={(e) => setTfpIdSearch(e.target.value)}
                placeholder="Search TFP ID..."
                className="w-32 px-2 py-1 text-sm bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
              {tfpIdSearch && (
                <button
                  onClick={() => setTfpIdSearch('')}
                  className="p-1 hover:bg-gray-100 rounded-full"
                >
                  <X className="w-3 h-3 text-gray-400" />
                </button>
              )}
            </div>
          </div>

          {/* Second Row: General Search */}
          <form onSubmit={handleSearch} className="flex gap-2">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by name, email, phone, or referral code..."
                className="w-full pl-12 pr-4 py-3 bg-white border border-gray-200 rounded-xl shadow-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-all"
              />
            </div>
            <button
              type="submit"
              className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-6 py-3 rounded-xl shadow-sm transition-all duration-200"
            >
              Search
            </button>
          </form>
        </div>

        {/* Bulk Actions */}
        {selectedUsers.length > 0 && (
          <div className="bg-gradient-to-r from-indigo-50 to-purple-50 border border-indigo-200 rounded-xl p-4 flex flex-wrap justify-between items-center gap-4 shadow-sm animate-in slide-in-from-top-2 duration-200">
            <span className="font-semibold text-indigo-700 flex items-center gap-2">
              <Check className="w-5 h-5" />
              {selectedUsers.length} users selected
            </span>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => handleBulkAction('approve')} className="bg-emerald-500 hover:bg-emerald-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-sm">
                Approve
              </button>
              <button onClick={() => handleBulkAction('activate')} className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-sm">
                Activate
              </button>
              <button onClick={() => handleBulkAction('deactivate')} className="bg-amber-500 hover:bg-amber-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-sm">
                Deactivate
              </button>
              <button onClick={() => handleBulkAction('delete')} className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-sm">
                Delete
              </button>
            </div>
          </div>
        )}

        {/* Users Table */}
        <div className="bg-white rounded-2xl border border-gray-100 shadow-lg overflow-hidden">
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="animate-spin rounded-full h-10 w-10 border-4 border-indigo-200 border-t-indigo-600"></div>
            </div>
          ) : users.length === 0 ? (
            <div className="text-center py-20">
              <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500 text-lg">No users found</p>
              <p className="text-gray-400 text-sm">Try adjusting your search or filters</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[900px]">
                <thead>
                  <tr className="bg-gradient-to-r from-gray-50 to-gray-100 border-b border-gray-200">
                    <th className="px-4 py-4 w-12">
                      <input
                        type="checkbox"
                        checked={selectedUsers.length === users.length && users.length > 0}
                        onChange={toggleSelectAll}
                        className="w-4 h-4 text-indigo-600 rounded border-gray-300 focus:ring-indigo-500"
                      />
                    </th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">User</th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">Contact</th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">Status</th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">KYC</th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">Role</th>
                    <th className="px-4 py-4 text-left text-xs font-bold text-gray-600 uppercase tracking-wider">TFP ID</th>
                    <th className="px-4 py-4 text-right text-xs font-bold text-gray-600 uppercase tracking-wider">Invested</th>
                    <th className="px-4 py-4 text-right text-xs font-bold text-gray-600 uppercase tracking-wider">Balance</th>
                    <th className="px-4 py-4 text-center text-xs font-bold text-gray-600 uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {users.map((user, index) => (
                    <tr
                      key={user.id}
                      className={`hover:bg-indigo-50/50 transition-colors duration-150 ${index % 2 === 0 ? 'bg-white' : 'bg-gray-50/30'}`}
                    >
                      <td className="px-4 py-4">
                        <input
                          type="checkbox"
                          checked={selectedUsers.includes(user.id)}
                          onChange={() => toggleSelectUser(user.id)}
                          className="w-4 h-4 text-indigo-600 rounded border-gray-300 focus:ring-indigo-500"
                        />
                      </td>
                      <td className="px-4 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white font-bold text-sm shadow-sm">
                            {user.name?.charAt(0)?.toUpperCase() || 'U'}
                          </div>
                          <div>
                            <p className="font-semibold text-gray-900 text-sm">{user.name}</p>
                            <p className="text-xs text-gray-500 font-mono">{user.referralCode}</p>
                          </div>
                        </div>
                      </td>
                      <td className="px-4 py-4">
                        <p className="text-sm text-gray-700">{user.email}</p>
                        <p className="text-xs text-gray-500">{user.phone}</p>
                      </td>
                      <td className="px-4 py-4">
                        <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-semibold ${getStatusBadgeStyle(user.status)}`}>
                          {user.status ?? 'pending'}
                        </span>
                      </td>
                      <td className="px-4 py-4">
                        <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-semibold ${getKycBadgeStyle(user.kycStatus)}`}>
                          {user.kycStatus ?? 'Not Started'}
                        </span>
                      </td>
                      <td className="px-4 py-4">
                        <select
                          value={user.role || 'user'}
                          onChange={(e) => handleRoleChange(user.id, e.target.value)}
                          className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer focus:ring-2 focus:ring-indigo-500 focus:outline-none transition-all ${getRoleBadgeStyle(user.role)}`}
                        >
                          <option value="user" className="bg-white text-gray-700">User</option>
                          <option value="subadmin" className="bg-white text-gray-700">Subadmin</option>
                          <option value="admin" className="bg-white text-gray-700">Admin</option>
                        </select>
                      </td>
                      <td className="px-4 py-4">
                        <span className="font-mono text-sm text-gray-600 bg-gray-100 px-2 py-1 rounded">
                          {user.taiId ?? '-'}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-right">
                        <span className="font-mono text-sm font-medium text-gray-900">
                          {formatIndianCurrency(user.totalInvested || 0)}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-right">
                        <span className="font-mono text-sm font-medium text-emerald-600">
                          {formatIndianCurrency((user.capitalBalance || 0) + (user.earningsBalance || 0))}
                        </span>
                      </td>
                      <td className="px-4 py-4">
                        <div className="flex items-center justify-center gap-1.5">
                          {user.status === 'pending' ? (
                            <>
                              <button
                                onClick={() => handleApproveRegistration(user.id, true)}
                                className="p-2 bg-emerald-100 text-emerald-600 rounded-lg hover:bg-emerald-500 hover:text-white transition-all duration-200"
                                title="Approve"
                              >
                                <Check className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleApproveRegistration(user.id, false)}
                                className="p-2 bg-red-100 text-red-600 rounded-lg hover:bg-red-500 hover:text-white transition-all duration-200"
                                title="Reject"
                              >
                                <X className="w-4 h-4" />
                              </button>
                            </>
                          ) : (
                            <button
                              onClick={() => handleToggleActive(user.id, !(user.active ?? true))}
                              className={`p-2 rounded-lg transition-all duration-200 ${user.active === false
                                ? 'bg-emerald-100 text-emerald-600 hover:bg-emerald-500 hover:text-white'
                                : 'bg-red-100 text-red-600 hover:bg-red-500 hover:text-white'
                                }`}
                              title={user.active === false ? 'Activate' : 'Deactivate'}
                            >
                              {user.active === false ? <Check className="w-4 h-4" /> : <Ban className="w-4 h-4" />}
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
};

export default AdminUsers;
