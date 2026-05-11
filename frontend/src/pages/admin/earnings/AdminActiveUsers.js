
import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../../../components/Layout";
import api from "../../../utils/api";
import { formatIndianCurrency } from "../../../utils/formatters";
import {
  ArrowLeft,
  Search,
  Download,
  User,
  ChevronDown,
  ChevronUp,
  RefreshCw,
  Percent,
  Edit2,
  Check,
  X,
  Clock,
  FileText,
  IndianRupee,
  Calendar,
  Wallet,
  TrendingUp,
  ArrowDownLeft,
  ArrowUpRight
} from "lucide-react";
import toast, { Toaster } from "react-hot-toast";

const AdminActiveUsers = () => {
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [activeUsers, setActiveUsers] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [sortConfig, setSortConfig] = useState({
    key: "totalSales",
    direction: "desc",
  });

  const [filters, setFilters] = useState({
    fromDate: "",
    toDate: "",
  });

  const [editingPercentage, setEditingPercentage] = useState(null);
  const [percentageValues, setPercentageValues] = useState({});
  const [savingPercentage, setSavingPercentage] = useState(false);

  const [editingLockIn, setEditingLockIn] = useState(null);
  const [lockInValues, setLockInValues] = useState({});
  const [savingLockIn, setSavingLockIn] = useState(false);

  // Modal State
  const [selectedUser, setSelectedUser] = useState(null);
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [userDetails, setUserDetails] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [activeTab, setActiveTab] = useState("overview");

  useEffect(() => {
    fetchActiveUsers();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (filters.fromDate || filters.toDate) {
        fetchActiveUsers();
      }
    }, 500);

    return () => clearTimeout(timer);
  }, [filters.fromDate, filters.toDate]);

  const fetchActiveUsers = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }

      const params = {};
      if (filters.fromDate) params.from_date = filters.fromDate;
      if (filters.toDate) params.to_date = filters.toDate;

      const res = await api.get("/admin/active-users", { params });

      if (res.data.success) {
        setActiveUsers(res.data.data || []);
        // Initialize values
        const initialPercentages = {};
        const initialLockIns = {};
        (res.data.data || []).forEach((user) => {
          initialPercentages[user.userId] = user.earningPercentage || 0;
          initialLockIns[user.userId] = user.earningsLockInPeriod || "weekly";
        });
        setPercentageValues(initialPercentages);
        setLockInValues(initialLockIns);
      }
    } catch (err) {
      console.error("Failed to fetch active users:", err);
      toast.error(err.response?.data?.detail || "Failed to load active users");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const fetchUserDetails = async (userId) => {
    setLoadingDetails(true);
    setUserDetails(null);
    try {
      const res = await api.get(`/admin/users/${userId}/details`);
      if (res.data.success) {
        setUserDetails(res.data.data);
      }
    } catch (err) {
      console.error("Failed to fetch user details:", err);
      toast.error("Failed to load user details");
    } finally {
      setLoadingDetails(false);
    }
  };

  const openUserModal = (user) => {
    setSelectedUser(user);
    setShowDetailsModal(true);
    setActiveTab("overview");
    fetchUserDetails(user.userId);
  };

  const handleRefresh = () => {
    fetchActiveUsers(true);
  };

  const handleDateChange = (field, value) => {
    setFilters((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const resetFilters = () => {
    setFilters({ fromDate: "", toDate: "" });
    setSearchQuery("");
    fetchActiveUsers();
  };

  const handleSort = (key) => {
    setSortConfig((prev) => ({
      key,
      direction: prev.key === key && prev.direction === "asc" ? "desc" : "asc",
    }));
  };

  const getSortedAndFilteredUsers = () => {
    let filtered = [...activeUsers];

    // Search filter
    if (searchQuery) {
      filtered = filtered.filter(
        (user) =>
          user.userName?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          user.userEmail?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          user.userPhone?.includes(searchQuery)
      );
    }

    // Sort
    filtered.sort((a, b) => {
      const aVal = a[sortConfig.key] || 0;
      const bVal = b[sortConfig.key] || 0;

      if (sortConfig.direction === "asc") {
        return aVal > bVal ? 1 : -1;
      } else {
        return aVal < bVal ? 1 : -1;
      }
    });

    return filtered;
  };

  const exportToCSV = () => {
    try {
      const headers = [
        "User Name",
        "Email",
        "Phone",
        "Earning %",
        "Lock-in Period",
        "Total Sales",
        "Total Cost",
        "Gross Profit",
        "Net Profit",
        "GST Sales",
        "GST Cost",
        "GST Profit",
      ];

      const rows = getSortedAndFilteredUsers().map((user) => [
        user.userName || "N/A",
        user.userEmail || "N/A",
        user.userPhone || "N/A",
        percentageValues[user.userId] || 0,
        lockInValues[user.userId] || "weekly",
        user.totalSales?.toFixed(2) || "0.00",
        user.totalCost?.toFixed(2) || "0.00",
        user.totalGrossProfit?.toFixed(2) || "0.00",
        user.totalNetProfit?.toFixed(2) || "0.00",
        user.totalGstSales?.toFixed(2) || "0.00",
        user.totalGstCost?.toFixed(2) || "0.00",
        user.totalGstProfit?.toFixed(2) || "0.00",
      ]);

      const csvContent = [
        headers.join(","),
        ...rows.map((row) => row.map((cell) => `"${cell}"`).join(",")),
      ].join("\n");

      const blob = new Blob([csvContent], { type: "text/csv" });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `active-users-${new Date().toISOString().split("T")[0]}.csv`;
      a.click();
      window.URL.revokeObjectURL(url);

      toast.success("Active users exported successfully");
    } catch (err) {
      console.error("Export failed:", err);
      toast.error("Failed to export data");
    }
  };

  const SortIcon = ({ columnKey }) => {
    if (sortConfig.key !== columnKey) return null;
    return sortConfig.direction === "asc" ? (
      <ChevronUp className="w-4 h-4" />
    ) : (
      <ChevronDown className="w-4 h-4" />
    );
  };

  const handlePercentageChange = (userId, value) => {
    // Allow empty string for clearing, otherwise parse to float
    const numValue = value === "" ? "" : parseFloat(value);
    setPercentageValues((prev) => ({
      ...prev,
      [userId]: numValue,
    }));
  };

  const handlePercentageSave = async (userId) => {
    try {
      setSavingPercentage(true);
      const percentage = parseFloat(percentageValues[userId]);

      // Validation
      if (isNaN(percentage)) {
        toast.error("Please enter a valid number");
        return;
      }

      if (percentage < 0 || percentage > 100) {
        toast.error("Percentage must be between 0 and 100");
        return;
      }

      // API call with correct endpoint
      const res = await api.put(`/admin/users/${userId}/earning-percentage`, {
        earningPercentage: percentage,
      });

      if (res.data.success) {
        toast.success(res.data.message || "Earning percentage updated successfully");
        setEditingPercentage(null);

        // Update local state with new value
        setActiveUsers((prevUsers) =>
          prevUsers.map((user) =>
            user.userId === userId
              ? { ...user, earningPercentage: percentage }
              : user
          )
        );
      }
    } catch (err) {
      console.error("Failed to update percentage:", err);
      const errorMsg = err.response?.data?.detail || "Failed to update earning percentage";
      toast.error(errorMsg);

      // Revert to original value on error
      const originalUser = activeUsers.find((u) => u.userId === userId);
      if (originalUser) {
        setPercentageValues((prev) => ({
          ...prev,
          [userId]: originalUser.earningPercentage || 0,
        }));
      }
    } finally {
      setSavingPercentage(false);
    }
  };

  const handlePercentageCancel = (userId) => {
    // Revert to original value
    const originalUser = activeUsers.find((u) => u.userId === userId);
    if (originalUser) {
      setPercentageValues((prev) => ({
        ...prev,
        [userId]: originalUser.earningPercentage || 0,
      }));
    }
    setEditingPercentage(null);
  };

  const handleLockInChange = (userId, value) => {
    setLockInValues((prev) => ({
      ...prev,
      [userId]: value,
    }));
  };

  const handleLockInSave = async (userId) => {
    try {
      setSavingLockIn(true);
      const period = lockInValues[userId];

      if (!period) {
        toast.error("Please select a period");
        return;
      }

      // API call to update lock-in period
      const res = await api.put(`/admin/users/${userId}/earning-period`, {
        requestedPeriod: period,
      });

      if (res.data.success) {
        // Also update the activeUsers array so the change persists across re-renders
        setActiveUsers((prevUsers) =>
          prevUsers.map((user) =>
            user.userId === userId
              ? { ...user, earningsLockInPeriod: period }
              : user
          )
        );

        toast.success(res.data.message || "Lock-in period updated successfully");
        setEditingLockIn(null);
      }
    } catch (err) {
      console.error("Failed to update lock-in period:", err);
      const errorMsg = err.response?.data?.detail || "Failed to update lock-in period";
      toast.error(errorMsg);

      // Revert
      const originalUser = activeUsers.find((u) => u.userId === userId);
      if (originalUser) {
        setLockInValues((prev) => ({
          ...prev,
          [userId]: originalUser.earningsLockInPeriod || "weekly",
        }));
      }
    } finally {
      setSavingLockIn(false);
    }
  };

  const handleLockInCancel = (userId) => {
    const originalUser = activeUsers.find((u) => u.userId === userId);
    if (originalUser) {
      setLockInValues((prev) => ({
        ...prev,
        [userId]: originalUser.earningsLockInPeriod || "weekly",
      }));
    }
    setEditingLockIn(null);
  };

  const filteredUsers = getSortedAndFilteredUsers();

  const totalStats = {
    totalSales: filteredUsers.reduce((sum, u) => sum + (u.totalSales || 0), 0),
    totalCost: filteredUsers.reduce((sum, u) => sum + (u.totalCost || 0), 0),
    totalGrossProfit: filteredUsers.reduce(
      (sum, u) => sum + (u.totalGrossProfit || 0),
      0
    ),
    totalNetProfit: filteredUsers.reduce(
      (sum, u) => sum + (u.totalNetProfit || 0),
      0
    ),
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <Toaster position="top-right" toastOptions={{ duration: 3000 }} />
      <div className="space-y-6">
        {/* Header */}
        <div>
          <button
            onClick={() => navigate("/admin/earnings")}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            <span>Back to Dashboard</span>
          </button>

          <div className="flex items-center justify-between flex-wrap gap-4">
            <div>
              <h1 className="text-3xl font-heading font-bold text-gray-900">
                Active Users
              </h1>
              <p className="text-gray-600 mt-1">
                Users with active deposits and earnings
              </p>
            </div>
            <button
              onClick={exportToCSV}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex items-center gap-2 transition-colors"
            >
              <Download className="w-5 h-5" />
              Export CSV
            </button>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow">
            <div className="flex items-center gap-2 mb-1">
              <User className="w-4 h-4 text-gray-500" />
              <p className="text-sm text-gray-600">Total Users</p>
            </div>
            <p className="text-2xl font-bold text-gray-900">
              {filteredUsers.length}
            </p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow">
            <p className="text-sm text-gray-600 mb-1">Total Sales</p>
            <p className="text-xl font-mono font-bold text-gray-900">
              {formatIndianCurrency(totalStats.totalSales)}
            </p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow">
            <p className="text-sm text-gray-600 mb-1">Total Cost</p>
            <p className="text-xl font-mono font-bold text-gray-900">
              {formatIndianCurrency(totalStats.totalCost)}
            </p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow">
            <p className="text-sm text-gray-600 mb-1">Net Profit</p>
            <p className="text-xl font-mono font-bold text-emerald-600">
              {formatIndianCurrency(totalStats.totalNetProfit)}
            </p>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-1">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Search Users
              </label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Name, email, or phone..."
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary transition-all"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                From Date
              </label>
              <input
                type="date"
                value={filters.fromDate}
                onChange={(e) => handleDateChange("fromDate", e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary transition-all"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                To Date
              </label>
              <input
                type="date"
                value={filters.toDate}
                onChange={(e) => handleDateChange("toDate", e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary transition-all"
              />
            </div>
          </div>

          <div className="flex gap-3 mt-4">
            <button
              onClick={resetFilters}
              className="px-4 py-2 text-sm text-primary font-medium border border-primary rounded-lg hover:bg-primary-light transition-colors"
            >
              Reset Filters
            </button>
            <button
              onClick={handleRefresh}
              disabled={refreshing}
              className="px-4 py-2 text-sm bg-primary text-white rounded-lg hover:bg-primary-hover disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
            >
              <RefreshCw
                className={`w-4 h-4 ${refreshing ? "animate-spin" : ""}`}
              />
              {refreshing ? "Refreshing..." : "Refresh"}
            </button>
          </div>
        </div>

        {/* Users Table */}
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    User Details
                  </th>
                  <th
                    onClick={() => handleSort("earningPercentage")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      <Percent className="w-3 h-3" />
                      Earning %
                      <SortIcon columnKey="earningPercentage" />
                    </div>
                  </th>
                  <th
                    onClick={() => handleSort("earningsLockInPeriod")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      Lock-in Period
                      <SortIcon columnKey="earningsLockInPeriod" />
                    </div>
                  </th>
                  <th
                    onClick={() => handleSort("totalSales")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      Total Sales
                      <SortIcon columnKey="totalSales" />
                    </div>
                  </th>
                  <th
                    onClick={() => handleSort("totalCost")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      Total Cost
                      <SortIcon columnKey="totalCost" />
                    </div>
                  </th>
                  <th
                    onClick={() => handleSort("totalGrossProfit")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      Gross Profit
                      <SortIcon columnKey="totalGrossProfit" />
                    </div>
                  </th>
                  <th
                    onClick={() => handleSort("totalNetProfit")}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                  >
                    <div className="flex items-center gap-1">
                      Net Profit
                      <SortIcon columnKey="totalNetProfit" />
                    </div>
                  </th>
                  <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredUsers.length === 0 ? (
                  <tr>
                    <td colSpan="8" className="px-6 py-12 text-center">
                      <User className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                      <p className="text-gray-500 font-medium">
                        No active users found
                      </p>
                      <p className="text-sm text-gray-400 mt-1">
                        Try adjusting your filters
                      </p>
                    </td>
                  </tr>
                ) : (
                  filteredUsers.map((user, index) => (
                    <tr
                      key={user.userId || index}
                      className="hover:bg-gray-50 transition-colors cursor-pointer"
                      onClick={() => openUserModal(user)}
                    >
                      <td className="px-6 py-4">
                        <div>
                          <p className="font-medium text-gray-900">
                            {user.userName || "N/A"}
                          </p>
                          <p className="text-sm text-gray-500">
                            {user.userEmail || "N/A"}
                          </p>
                          <p className="text-xs text-gray-400">
                            {user.userPhone || "N/A"}
                          </p>
                        </div>
                      </td>
                      <td className="px-6 py-4" onClick={(e) => e.stopPropagation()}>
                        {editingPercentage === user.userId ? (
                          <div className="flex items-center gap-2">
                            <input
                              type="number"
                              min="0"
                              max="100"
                              step="0.01"
                              value={percentageValues[user.userId] ?? ""}
                              onChange={(e) =>
                                handlePercentageChange(
                                  user.userId,
                                  e.target.value
                                )
                              }
                              className="w-20 px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary focus:border-primary"
                              autoFocus
                              disabled={savingPercentage}
                            />
                            <button
                              onClick={() => handlePercentageSave(user.userId)}
                              disabled={savingPercentage}
                              className="p-1 text-emerald-600 hover:bg-emerald-50 rounded disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                              title="Save"
                            >
                              {savingPercentage ? (
                                <RefreshCw className="w-4 h-4 animate-spin" />
                              ) : (
                                <Check className="w-4 h-4" />
                              )}
                            </button>
                            <button
                              onClick={() => handlePercentageCancel(user.userId)}
                              disabled={savingPercentage}
                              className="p-1 text-red-600 hover:bg-red-50 rounded disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                              title="Cancel"
                            >
                              <X className="w-4 h-4" />
                            </button>
                          </div>
                        ) : (
                          <button
                            onClick={() => setEditingPercentage(user.userId)}
                            className="cursor-pointer hover:bg-gray-100 px-3 py-1.5 rounded inline-flex items-center gap-2 transition-colors group"
                          >
                            <span className="font-semibold text-primary">
                              {percentageValues[user.userId] || 0}%
                            </span>
                            <Edit2 className="w-3 h-3 text-gray-400 group-hover:text-primary transition-colors" />
                          </button>
                        )}
                      </td>
                      <td className="px-6 py-4" onClick={(e) => e.stopPropagation()}>
                        {editingLockIn === user.userId ? (
                          <div className="flex items-center gap-2">
                            <select
                              value={lockInValues[user.userId]}
                              onChange={(e) => handleLockInChange(user.userId, e.target.value)}
                              className="w-28 px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary focus:border-primary"
                              disabled={savingLockIn}
                            >
                              <option value="weekly">Weekly</option>
                              <option value="monthly">Monthly</option>
                              <option value="bimonthly">Bimonthly</option>
                              <option value="quarterly">Quarterly</option>
                              <option value="halfyearly">Half-Yearly</option>
                              <option value="yearly">Yearly</option>
                            </select>
                            <button
                              onClick={() => handleLockInSave(user.userId)}
                              disabled={savingLockIn}
                              className="p-1 text-emerald-600 hover:bg-emerald-50 rounded disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                              title="Save"
                            >
                              {savingLockIn ? (
                                <RefreshCw className="w-4 h-4 animate-spin" />
                              ) : (
                                <Check className="w-4 h-4" />
                              )}
                            </button>
                            <button
                              onClick={() => handleLockInCancel(user.userId)}
                              disabled={savingLockIn}
                              className="p-1 text-red-600 hover:bg-red-50 rounded disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                              title="Cancel"
                            >
                              <X className="w-4 h-4" />
                            </button>
                          </div>
                        ) : (
                          <button
                            onClick={() => setEditingLockIn(user.userId)}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800 capitalize hover:bg-purple-200 transition-colors cursor-pointer group"
                          >
                            <Clock className="w-3 h-3" />
                            {lockInValues[user.userId] || "weekly"}
                            <Edit2 className="w-3 h-3 text-purple-400 group-hover:text-purple-600 transition-colors ml-1 opacity-0 group-hover:opacity-100" />
                          </button>
                        )}
                      </td>
                      <td className="px-6 py-4 font-mono text-sm">
                        {formatIndianCurrency(user.totalSales || 0)}
                      </td>
                      <td className="px-6 py-4 font-mono text-sm">
                        {formatIndianCurrency(user.totalCost || 0)}
                      </td>
                      <td className="px-6 py-4 font-mono text-sm text-emerald-600">
                        {formatIndianCurrency(user.totalGrossProfit || 0)}
                      </td>
                      <td className="px-6 py-4 font-mono text-sm font-semibold text-emerald-600">
                        {formatIndianCurrency(user.totalNetProfit || 0)}
                      </td>
                      <td className="px-6 py-4 text-center">
                        <button className="text-primary hover:text-primary-dark font-medium text-sm">
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* User Details Modal */}
      {showDetailsModal && selectedUser && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
          <div className="bg-white rounded-xl shadow-2xl w-full max-w-5xl h-[90vh] flex flex-col overflow-hidden">
            {/* Modal Header */}
            <div className="p-6 border-b border-gray-200 flex items-center justify-between bg-gray-50">
              <div className="flex items-center gap-4">
                <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold text-xl">
                  {selectedUser.userName?.charAt(0) || "U"}
                </div>
                <div>
                  <h2 className="text-xl font-bold text-gray-900">{selectedUser.userName}</h2>
                  <p className="text-gray-500 text-sm flex items-center gap-2">
                    {selectedUser.userEmail} &bull; {selectedUser.userPhone}
                  </p>
                </div>
              </div>
              <button
                onClick={() => setShowDetailsModal(false)}
                className="p-2 hover:bg-gray-200 rounded-full transition-colors"
              >
                <X className="w-6 h-6 text-gray-500" />
              </button>
            </div>

            {/* Modal Content */}
            <div className="flex-1 overflow-auto bg-gray-50/50">
              {loadingDetails ? (
                <div className="flex flex-col items-center justify-center h-full gap-3">
                  <div className="animate-spin rounded-full h-10 w-10 border-4 border-primary border-t-transparent" />
                  <p className="text-gray-500 animate-pulse">Loading user profile...</p>
                </div>
              ) : userDetails ? (
                <div className="p-6 space-y-6">

                  {/* Stats Grid */}
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                      <p className="text-xs text-gray-500 uppercase font-semibold mb-1">Current Balance</p>
                      <p className="text-2xl font-bold font-mono text-gray-900">
                        {formatIndianCurrency(userDetails.stats?.totalNetProfit || 0)}
                      </p>
                    </div>
                    <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                      <p className="text-xs text-gray-500 uppercase font-semibold mb-1">Total Sales</p>
                      <p className="text-2xl font-bold font-mono text-gray-900">
                        {formatIndianCurrency(userDetails.stats?.totalSales || 0)}
                      </p>
                    </div>
                    <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                      <p className="text-xs text-gray-500 uppercase font-semibold mb-1">Lock-in Period</p>
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800 capitalize mt-1">
                        <Clock className="w-4 h-4" />
                        {userDetails.user?.earningsLockInPeriod || "weekly"}
                      </span>
                    </div>
                    <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                      <p className="text-xs text-gray-500 uppercase font-semibold mb-1">Earning %</p>
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-emerald-100 text-emerald-800 mt-1">
                        <Percent className="w-4 h-4" />
                        {userDetails.user?.earningPercentage || 0}%
                      </span>
                    </div>
                  </div>

                  {/* Tabs */}
                  <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                    <div className="flex border-b border-gray-200">
                      <button
                        onClick={() => setActiveTab("earnings")}
                        className={`flex-1 py-4 text-sm font-medium text-center border-b-2 transition-colors ${activeTab === "earnings"
                          ? "border-primary text-primary bg-primary/5"
                          : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                          }`}
                      >
                        <div className="flex items-center justify-center gap-2">
                          <TrendingUp className="w-4 h-4" />
                          Earnings ({userDetails.recentEarnings?.length || 0})
                        </div>
                      </button>
                      <button
                        onClick={() => setActiveTab("deposits")}
                        className={`flex-1 py-4 text-sm font-medium text-center border-b-2 transition-colors ${activeTab === "deposits"
                          ? "border-primary text-primary bg-primary/5"
                          : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                          }`}
                      >
                        <div className="flex items-center justify-center gap-2">
                          <ArrowDownLeft className="w-4 h-4" />
                          Deposits ({userDetails.deposits?.length || 0})
                        </div>
                      </button>
                      <button
                        onClick={() => setActiveTab("withdrawals")}
                        className={`flex-1 py-4 text-sm font-medium text-center border-b-2 transition-colors ${activeTab === "withdrawals"
                          ? "border-primary text-primary bg-primary/5"
                          : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                          }`}
                      >
                        <div className="flex items-center justify-center gap-2">
                          <ArrowUpRight className="w-4 h-4" />
                          Withdrawals ({userDetails.withdrawals?.length || 0})
                        </div>
                      </button>
                    </div>

                    <div className="p-0">
                      {/* Earnings Tab */}
                      {activeTab === "earnings" && (
                        <div className="overflow-x-auto max-h-[400px]">
                          {userDetails.recentEarnings && userDetails.recentEarnings.length > 0 ? (
                            <table className="w-full text-sm text-left">
                              <thead className="bg-gray-50 text-gray-500 font-medium sticky top-0">
                                <tr>
                                  <th className="px-6 py-3">Date</th>
                                  <th className="px-6 py-3">Plan</th>
                                  <th className="px-6 py-3">Sales</th>
                                  <th className="px-6 py-3">Cost</th>
                                  <th className="px-6 py-3">Net Profit</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-gray-100">
                                {userDetails.recentEarnings.map((item, idx) => (
                                  <tr key={idx} className="hover:bg-gray-50">
                                    <td className="px-6 py-3 text-gray-900">
                                      {new Date(item.date).toLocaleDateString()}
                                    </td>
                                    <td className="px-6 py-3 capitalize">
                                      <span className="px-2 py-0.5 rounded text-xs bg-gray-100 border border-gray-200">
                                        {item.planType || "prime"}
                                      </span>
                                    </td>
                                    <td className="px-6 py-3 font-mono">{formatIndianCurrency(item.salesPrice)}</td>
                                    <td className="px-6 py-3 font-mono">{formatIndianCurrency(item.costPrice)}</td>
                                    <td className="px-6 py-3 font-mono text-emerald-600 font-medium">
                                      +{formatIndianCurrency(item.netProfit)}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          ) : (
                            <div className="p-8 text-center text-gray-500">No earning records found.</div>
                          )}
                        </div>
                      )}

                      {/* Deposits Tab */}
                      {activeTab === "deposits" && (
                        <div className="overflow-x-auto max-h-[400px]">
                          {userDetails.deposits && userDetails.deposits.length > 0 ? (
                            <table className="w-full text-sm text-left">
                              <thead className="bg-gray-50 text-gray-500 font-medium sticky top-0">
                                <tr>
                                  <th className="px-6 py-3">Date</th>
                                  <th className="px-6 py-3">Transaction ID</th>
                                  <th className="px-6 py-3">Amount</th>
                                  <th className="px-6 py-3">Status</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-gray-100">
                                {userDetails.deposits.map((item, idx) => (
                                  <tr key={idx} className="hover:bg-gray-50">
                                    <td className="px-6 py-3 text-gray-900">
                                      {new Date(item.createdAt).toLocaleDateString()}
                                    </td>
                                    <td className="px-6 py-3 font-mono text-xs text-gray-500">
                                      {item.transactionId || "N/A"}
                                    </td>
                                    <td className="px-6 py-3 font-mono font-medium">
                                      {formatIndianCurrency(item.amount)}
                                    </td>
                                    <td className="px-6 py-3">
                                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize
                                        ${item.status === 'approved' || item.status === 'active' ? 'bg-emerald-100 text-emerald-800' :
                                          item.status === 'pending' ? 'bg-yellow-100 text-yellow-800' : 'bg-red-100 text-red-800'}
                                      `}>
                                        {item.status}
                                      </span>
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          ) : (
                            <div className="p-8 text-center text-gray-500">No deposit records found.</div>
                          )}
                        </div>
                      )}

                      {/* Withdrawals Tab */}
                      {activeTab === "withdrawals" && (
                        <div className="overflow-x-auto max-h-[400px]">
                          {userDetails.withdrawals && userDetails.withdrawals.length > 0 ? (
                            <table className="w-full text-sm text-left">
                              <thead className="bg-gray-50 text-gray-500 font-medium sticky top-0">
                                <tr>
                                  <th className="px-6 py-3">Date</th>
                                  <th className="px-6 py-3">Amount</th>
                                  <th className="px-6 py-3">Type</th>
                                  <th className="px-6 py-3">Status</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-gray-100">
                                {userDetails.withdrawals.map((item, idx) => (
                                  <tr key={idx} className="hover:bg-gray-50">
                                    <td className="px-6 py-3 text-gray-900">
                                      {item.requestedAt ? new Date(item.requestedAt).toLocaleDateString() : 'N/A'}
                                    </td>
                                    <td className="px-6 py-3 font-mono font-medium">
                                      {formatIndianCurrency(item.amount)}
                                    </td>
                                    <td className="px-6 py-3 capitalize text-gray-600">
                                      {item.balanceType || "N/A"}
                                    </td>
                                    <td className="px-6 py-3">
                                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize
                                        ${item.status === 'approved' ? 'bg-emerald-100 text-emerald-800' :
                                          item.status === 'pending' ? 'bg-yellow-100 text-yellow-800' : 'bg-red-100 text-red-800'}
                                      `}>
                                        {item.status}
                                      </span>
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          ) : (
                            <div className="p-8 text-center text-gray-500">No withdrawal records found.</div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>

                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-full gap-3 text-gray-500">
                  <p>Failed to load user info.</p>
                </div>
              )}
            </div>

            {/* Modal Footer */}
            <div className="p-4 border-t border-gray-200 bg-gray-50 flex justify-end">
              <button
                onClick={() => setShowDetailsModal(false)}
                className="px-6 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 font-medium rounded-lg transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
};

export default AdminActiveUsers;