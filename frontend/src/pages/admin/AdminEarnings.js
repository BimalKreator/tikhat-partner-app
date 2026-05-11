import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Layout from "../../components/Layout";
import api from "../../utils/api";
import { formatIndianCurrency } from "../../utils/formatters";
import {
  RefreshCw,
  Download,
  TrendingUp,
  Calendar,
  AlertCircle,
  Crown,
  Star,
  Users,
  DollarSign,
  Plus,
  History,
  X
} from "lucide-react";
import toast, { Toaster } from "react-hot-toast";

const AdminEarnings = () => {
  const navigate = useNavigate();

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);

  const [filters, setFilters] = useState({
    fromDate: "",
    toDate: "",
  });

  // Platform-wide statistics
  const [platformStats, setPlatformStats] = useState({
    totalSales: 0,
    totalCost: 0,
    totalGrossProfit: 0,
    totalNetProfit: 0,
    totalGstSales: 0,
    totalGstCost: 0,
    totalGstProfit: 0,
    totalRecords: 0,
    uniqueUsersCount: 0,
    uniqueDepositsCount: 0,
  });

  // Backfill earnings states
  const [showBackfillModal, setShowBackfillModal] = useState(false);
  const [users, setUsers] = useState([]);
  const [userSearch, setUserSearch] = useState("");
  const [selectedUser, setSelectedUser] = useState(null);
  const [userDeposits, setUserDeposits] = useState([]);
  const [selectedDeposit, setSelectedDeposit] = useState(null);
  const [backfillData, setBackfillData] = useState({
    userId: "",
    depositId: "",
    startDate: "",
    endDate: new Date().toISOString().split("T")[0],
  });

  useEffect(() => {
    fetchPlatformStats();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (filters.fromDate || filters.toDate) {
        fetchPlatformStats();
      }
    }, 500);

    return () => clearTimeout(timer);
  }, [filters.fromDate, filters.toDate]);

  useEffect(() => {
    if (showBackfillModal && users.length === 0) {
      fetchUsers();
    }
  }, [showBackfillModal]);

  const fetchUsers = async () => {
    try {
      const res = await api.get("/admin/users");
      setUsers(res.data || []);
    } catch (err) {
      console.error("Failed to fetch users:", err);
    }
  };

  const fetchPlatformStats = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }

      const params = {};
      if (filters.fromDate) params.from_date = filters.fromDate;
      if (filters.toDate) params.to_date = filters.toDate;

      const res = await api.get("/admin/stats", { params });

      const data = res?.data || {};
      console.log("Platform stats:", data);

      if (data.success) {
        setPlatformStats(data.data || {});
      }

      setLastUpdate(new Date());
    } catch (err) {
      console.error("Failed to fetch platform stats:", err);
      toast.error("Failed to load platform statistics");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleRefresh = () => {
    fetchPlatformStats(true);
  };

  const handleDateChange = (field, value) => {
    setFilters((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const resetFilters = () => {
    setFilters({ fromDate: "", toDate: "" });
    fetchPlatformStats();
  };

  const exportToCSV = () => {
    try {
      const headers = [
        "Metric",
        "Value"
      ];

      const rows = [
        ["Total Sales", platformStats.totalSales.toFixed(2)],
        ["Total Cost", platformStats.totalCost.toFixed(2)],
        ["Gross Profit", platformStats.totalGrossProfit.toFixed(2)],
        ["Net Profit", platformStats.totalNetProfit.toFixed(2)],
        ["GST on Sales", platformStats.totalGstSales.toFixed(2)],
        ["GST on Cost", platformStats.totalGstCost.toFixed(2)],
        ["GST Profit", platformStats.totalGstProfit.toFixed(2)],
        ["Total Records", platformStats.totalRecords],
        ["Active Users", platformStats.uniqueUsersCount],
        ["Active Deposits", platformStats.uniqueDepositsCount],
      ];

      const csvContent = [
        headers.join(","),
        ...rows.map((row) => row.join(",")),
      ].join("\n");

      const blob = new Blob([csvContent], { type: "text/csv" });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `platform-earnings-${new Date().toISOString().split("T")[0]
        }.csv`;
      a.click();
      window.URL.revokeObjectURL(url);

      toast.success("Report exported successfully");
    } catch (err) {
      console.error("Export failed:", err);
      toast.error("Failed to export report");
    }
  };

  const processDaily = async () => {
    try {
      setRefreshing(true);
      const res = await api.post("/process-daily");

      if (res.data.success) {
        toast.success(`Processed ${res.data.data.processed} deposits. Total earnings: ${formatIndianCurrency(res.data.data.totalEarnings)}`);
        fetchPlatformStats();
      }
    } catch (err) {
      console.error("Failed to process daily:", err);
      toast.error("Failed to process daily earnings");
    } finally {
      setRefreshing(false);
    }
  };

  const handleBackfill = async (e) => {
    e.preventDefault();
    if (!backfillData.userId || !backfillData.depositId || !backfillData.startDate || !backfillData.endDate) {
      toast.error("Please select a user, deposit and dates");
      return;
    }

    try {
      setRefreshing(true);
      const res = await api.post("/admin/backfill-earnings", backfillData);

      if (res.data.success) {
        toast.success(res.data.message || `Backfilled ${res.data.processed} records`);
        setShowBackfillModal(false);
        setBackfillData({
          userId: "",
          depositId: "",
          startDate: "",
          endDate: new Date().toISOString().split("T")[0],
        });
        setSelectedUser(null);
        setSelectedDeposit(null);
        setUserDeposits([]);
        setUserSearch("");
        fetchPlatformStats();
      }
    } catch (err) {
      console.error("Backfill failed:", err);
      toast.error(err?.response?.data?.detail || "Failed to backfill earnings");
    } finally {
      setRefreshing(false);
    }
  };

  const fetchUserDeposits = async (userId) => {
    try {
      const res = await api.get(`/admin/users/${userId}/details`);
      if (res.data.success) {
        const deposits = res.data.data.deposits || [];
        setUserDeposits(deposits);
      }
    } catch (err) {
      console.error("Failed to fetch user deposits:", err);
      toast.error("Failed to load user deposits");
    }
  };

  const filteredUsers = users.filter(u =>
    u.name?.toLowerCase().includes(userSearch.toLowerCase()) ||
    u.email?.toLowerCase().includes(userSearch.toLowerCase()) ||
    u.phone?.includes(userSearch)
  );
  const handleActiveUsersClick = () => {
    navigate("/admin/earnings/activeusers");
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
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-heading font-bold text-gray-900">
                Daily Sales Report (Admin)
              </h1>
              <p className="text-gray-600 mt-1">
                Platform-wide earnings overview and statistics
              </p>
            </div>
            <button
              onClick={exportToCSV}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex items-center gap-2"
            >
              <Download className="w-5 h-5" />
              Export CSV
            </button>
          </div>
          {lastUpdate && (
            <p className="text-xs text-gray-500 mt-2">
              Last updated:{" "}
              {lastUpdate.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </p>
          )}
        </div>

        {/* No Data Warning */}
        {platformStats.totalRecords === 0 && !loading && (
          <div className="bg-yellow-50 border-l-4 border-yellow-500 rounded-lg p-4">
            <div className="flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-yellow-500 flex-shrink-0" />
              <div>
                <h3 className="font-semibold text-yellow-700">
                  No Earnings Data
                </h3>
                <p className="text-sm text-gray-700 mt-1">
                  Earnings are calculated daily at midnight for active deposits.
                  You can manually trigger processing below.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600 uppercase">
                Total Sales
              </p>
              <div className="p-3 bg-primary-light rounded-lg">
                <DollarSign className="w-6 h-6 text-primary" />
              </div>
            </div>
            <p className="text-2xl font-mono font-bold text-gray-900">
              {formatIndianCurrency(platformStats.totalSales)}
            </p>
            <p className="text-sm text-gray-600 mt-2">
              GST: {formatIndianCurrency(platformStats.totalGstSales)}
            </p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600 uppercase">
                Net Profit
              </p>
              <div className="p-3 bg-success-light rounded-lg">
                <TrendingUp className="w-6 h-6 text-success" />
              </div>
            </div>
            <p className="text-2xl font-mono font-bold text-gray-900">
              {formatIndianCurrency(platformStats.totalNetProfit)}
            </p>
            <p className="text-sm text-gray-600 mt-2">
              Gross: {formatIndianCurrency(platformStats.totalGrossProfit)}
            </p>
          </div>

          <div
            onClick={handleActiveUsersClick}
            className="bg-white rounded-lg border border-gray-200 p-6 cursor-pointer hover:shadow-lg hover:border-warning transition-all duration-200"
          >
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600 uppercase">
                Active Users
              </p>
              <div className="p-3 bg-warning-light rounded-lg">
                <Users className="w-6 h-6 text-warning" />
              </div>
            </div>
            <p className="text-3xl font-bold text-gray-900">
              {platformStats.uniqueUsersCount}
            </p>
            <p className="text-sm text-gray-600 mt-2">
              {platformStats.uniqueDepositsCount} active deposits
            </p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600 uppercase">
                Total Records
              </p>
              <div className="p-3 bg-error-light rounded-lg">
                <Calendar className="w-6 h-6 text-error" />
              </div>
            </div>
            <p className="text-3xl font-bold text-gray-900">
              {platformStats.totalRecords}
            </p>
            <p className="text-sm text-gray-600 mt-2">Earning entries</p>
          </div>
        </div>

        {/* Detailed Stats */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Detailed Breakdown</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p className="text-sm text-gray-600 mb-2">Cost Analysis</p>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Total Cost:</span>
                  <span className="text-sm font-mono font-semibold">
                    {formatIndianCurrency(platformStats.totalCost)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Cost GST:</span>
                  <span className="text-sm font-mono font-semibold">
                    {formatIndianCurrency(platformStats.totalGstCost)}
                  </span>
                </div>
              </div>
            </div>

            <div>
              <p className="text-sm text-gray-600 mb-2">Profit Analysis</p>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Gross Profit:</span>
                  <span className="text-sm font-mono font-semibold text-emerald-600">
                    {formatIndianCurrency(platformStats.totalGrossProfit)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Net Profit:</span>
                  <span className="text-sm font-mono font-semibold text-emerald-600">
                    {formatIndianCurrency(platformStats.totalNetProfit)}
                  </span>
                </div>
              </div>
            </div>

            <div>
              <p className="text-sm text-gray-600 mb-2">GST Summary</p>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Sales GST:</span>
                  <span className="text-sm font-mono font-semibold">
                    {formatIndianCurrency(platformStats.totalGstSales)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-700">Profit GST:</span>
                  <span className="text-sm font-mono font-semibold">
                    {formatIndianCurrency(platformStats.totalGstProfit)}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Calendar className="w-5 h-5 text-gray-500" />
              <h3 className="font-semibold text-gray-900">Date Filter</h3>
            </div>
            <button
              onClick={resetFilters}
              className="text-sm text-primary font-medium hover:underline"
            >
              Reset
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-gray-600 mb-2">
                From Date
              </label>
              <input
                type="date"
                value={filters.fromDate}
                onChange={(e) => handleDateChange("fromDate", e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-600 mb-2">
                To Date
              </label>
              <input
                type="date"
                value={filters.toDate}
                onChange={(e) => handleDateChange("toDate", e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"
              />
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="bg-primary hover:bg-primary-hover text-white font-semibold py-3 rounded-lg disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <RefreshCw
              className={`w-5 h-5 ${refreshing ? "animate-spin" : ""}`}
            />
            {refreshing ? "Refreshing..." : "Refresh Data"}
          </button>

          <button
            onClick={processDaily}
            disabled={refreshing}
            className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-3 rounded-lg disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <TrendingUp className="w-5 h-5" />
            Process Daily Earnings
          </button>

          <button
            onClick={() => setShowBackfillModal(true)}
            disabled={refreshing}
            className="bg-primary hover:bg-primary-hover text-white font-semibold py-3 rounded-lg disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <History className="w-5 h-5" />
            Backfill Earnings (Custom Range)
          </button>
        </div>

        {/* Backfill Modal */}
        {showBackfillModal && (
          <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden animate-in fade-in zoom-in duration-200">
              <div className="bg-primary px-6 py-4 flex items-center justify-between">
                <div className="flex items-center gap-2 text-white">
                  <History className="w-6 h-6" />
                  <h3 className="text-xl font-bold">Backfill Earnings</h3>
                </div>
                <button
                  onClick={() => setShowBackfillModal(false)}
                  className="text-white/80 hover:text-white"
                >
                  <X className="w-6 h-6" />
                </button>
              </div>

              <form onSubmit={handleBackfill} className="p-6 space-y-4">
                {/* User Search & Select */}
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">
                    Select User <span className="text-error">*</span>
                  </label>
                  {!selectedUser ? (
                    <div className="relative">
                      <input
                        type="text"
                        placeholder="Search by name, email, or phone..."
                        value={userSearch}
                        onChange={(e) => setUserSearch(e.target.value)}
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary"
                        autoFocus
                      />
                      {userSearch.length >= 2 && (
                        <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-xl shadow-xl max-h-60 overflow-y-auto">
                          {filteredUsers.length > 0 ? (
                            filteredUsers.map((u) => (
                              <button
                                key={u.id}
                                type="button"
                                onClick={() => {
                                  setSelectedUser(u);
                                  setBackfillData({ ...backfillData, userId: u.id });
                                  setUserSearch("");
                                  fetchUserDeposits(u.id);
                                }}
                                className="w-full text-left px-4 py-3 hover:bg-gray-50 flex flex-col border-b border-gray-100 last:border-b-0"
                              >
                                <span className="font-bold text-gray-900">{u.name}</span>
                                <span className="text-xs text-gray-500">{u.email} | {u.phone}</span>
                              </button>
                            ))
                          ) : (
                            <div className="px-4 py-3 text-gray-500 text-sm italic text-center">
                              No users found for "{userSearch}"
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="flex items-center justify-between bg-primary/5 border border-primary/20 p-4 rounded-xl">
                      <div>
                        <p className="font-bold text-gray-900">{selectedUser.name}</p>
                        <p className="text-xs text-gray-600">{selectedUser.email}</p>
                      </div>
                      <button
                        type="button"
                        onClick={() => {
                          setSelectedUser(null);
                          setSelectedDeposit(null);
                          setUserDeposits([]);
                          setBackfillData({ ...backfillData, userId: "", depositId: "" });
                        }}
                        className="text-sm font-bold text-primary hover:underline"
                      >
                        Change
                      </button>
                    </div>
                  )}
                </div>

                {/* Deposit Selection */}
                {selectedUser && (
                  <div className="animate-in slide-in-from-top-2 duration-200">
                    <label className="block text-sm font-semibold text-gray-700 mb-1">
                      Choose Deposit <span className="text-error">*</span>
                    </label>
                    <div className="space-y-2">
                      {userDeposits.length > 0 ? (
                        <div className="grid grid-cols-1 gap-2">
                          {userDeposits.map(dep => (
                            <button
                              key={dep.id}
                              type="button"
                              onClick={() => {
                                setSelectedDeposit(dep);
                                const date = new Date(dep.createdAt).toISOString().split('T')[0];
                                setBackfillData({
                                  ...backfillData,
                                  depositId: dep.id,
                                  startDate: date
                                });
                              }}
                              className={`w-full text-left p-3 rounded-xl border transition-all ${selectedDeposit?.id === dep.id
                                ? 'border-primary bg-primary/5 ring-1 ring-primary'
                                : 'border-gray-200 hover:border-primary-light hover:bg-gray-50'
                                }`}
                            >
                              <div className="flex justify-between items-center">
                                <div>
                                  <p className="font-bold text-gray-900">{formatIndianCurrency(dep.amount)}</p>
                                  <p className="text-[10px] text-gray-500">
                                    {new Date(dep.createdAt).toLocaleDateString('en-IN', {
                                      day: '2-digit',
                                      month: 'short',
                                      year: 'numeric'
                                    })}
                                  </p>
                                </div>
                                <div className="text-right">
                                  <span className="text-[10px] bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full uppercase font-bold">
                                    {dep.status}
                                  </span>
                                </div>
                              </div>
                            </button>
                          ))}
                        </div>
                      ) : (
                        <p className="text-sm text-error italic bg-error/5 p-3 rounded-xl border border-error/10">
                          No capital deposits found for this user.
                        </p>
                      )}
                    </div>
                  </div>
                )}

                {/* Date Range */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-1">
                      Start Date <span className="text-error">*</span>
                    </label>
                    <input
                      type="date"
                      required
                      value={backfillData.startDate}
                      onChange={(e) => setBackfillData({ ...backfillData, startDate: e.target.value })}
                      className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-1">
                      End Date <span className="text-error">*</span>
                    </label>
                    <input
                      type="date"
                      required
                      value={backfillData.endDate}
                      onChange={(e) => setBackfillData({ ...backfillData, endDate: e.target.value })}
                      className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary"
                    />
                  </div>
                </div>

                <div className="bg-blue-50 border border-blue-100 p-4 rounded-xl">
                  <p className="text-xs text-blue-700 flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                    This will generate earnings records for each day in the selected range if they don't already exist. Wallet balance will be updated automatically.
                  </p>
                </div>

                <div className="pt-4 flex gap-3">
                  <button
                    type="button"
                    onClick={() => setShowBackfillModal(false)}
                    className="flex-1 px-4 py-3 bg-gray-100 text-gray-700 font-bold rounded-xl hover:bg-gray-200 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={refreshing || !backfillData.userId || !backfillData.startDate}
                    className="flex-1 px-4 py-3 bg-primary text-white font-bold rounded-xl hover:bg-primary-hover transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed shadow-lg shadow-primary/20"
                  >
                    {refreshing ? "Processing..." : "Backfill Now"}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default AdminEarnings;