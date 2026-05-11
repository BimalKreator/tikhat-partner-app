import {
  ArrowUpRight,
  CheckCircle,
  XCircle,
  Clock,
  Calendar,
  User,
  Mail,
  ChevronRight,
  RefreshCw,
  AlertCircle,
  Search,
  Users,
  Download,
  Percent,
  Edit2,
  Check,
  X,
  FileText,
  IndianRupee,
  Wallet,
  TrendingUp,
  ArrowDownLeft,
  ChevronDown,
  ChevronUp,
  Plus,
  Trash2
} from "lucide-react";
import toast, { Toaster } from "react-hot-toast";
import React, { useState, useEffect } from "react";
import Layout from "../../components/Layout";
import api from "../../utils/api";
import {
  formatIndianCurrency,
  formatIndianDateTime,
  formatTimeAgo,
} from "../../utils/formatters";



// Component for Withdrawals Tab
const WithdrawalsTab = () => {
  const [withdrawals, setWithdrawals] = useState([]);
  const [filter, setFilter] = useState("pending");
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(null);
  const [paymentRefs, setPaymentRefs] = useState({});

  // Manual withdrawal states
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [users, setUsers] = useState([]);
  const [userSearch, setUserSearch] = useState("");
  const [selectedUser, setSelectedUser] = useState(null);
  const [newWithdrawal, setNewWithdrawal] = useState({
    userId: "",
    type: "earnings",
    amount: "",
    remarks: "",
    createdAt: "",
    autoApprove: true,
    paymentReference: ""
  });

  useEffect(() => {
    fetchWithdrawals();
  }, [filter]);

  useEffect(() => {
    // Fetch users for dropdown when creating withdrawal
    if (showCreateForm && users.length === 0) {
      fetchUsers();
    }
  }, [showCreateForm]);

  const fetchUsers = async () => {
    try {
      const res = await api.get('/admin/users');
      setUsers(res.data || []);
    } catch (err) {
      console.error('Failed to fetch users:', err);
    }
  };

  const handleCreateManualWithdrawal = async (e) => {
    e.preventDefault();
    if (!newWithdrawal.userId || !newWithdrawal.amount) {
      toast.error("Please select a user and enter amount");
      return;
    }

    try {
      setProcessing("creating");
      await api.post("/admin/withdrawals/create-manual", newWithdrawal);
      toast.success("Manual withdrawal created successfully");
      setShowCreateForm(false);

      // Reset form
      setNewWithdrawal({
        userId: "",
        type: "earnings",
        amount: "",
        remarks: "",
        createdAt: "",
        autoApprove: true,
        paymentReference: ""
      });
      setSelectedUser(null);
      setUserSearch("");

      fetchWithdrawals();
    } catch (err) {
      console.error(err);
      toast.error(err?.response?.data?.detail || "Failed to create manual withdrawal");
    } finally {
      setProcessing(null);
    }
  };

  const handleDeleteManualEntry = async (withdrawalId) => {
    if (!window.confirm("Are you sure you want to delete this manual withdrawal entry? This will revert the user's wallet balance and delete the transaction record.")) {
      return;
    }

    try {
      setProcessing(withdrawalId);
      await api.delete(`/admin/withdrawals/${withdrawalId}`);
      toast.success("Manual entry deleted and balance reverted");
      fetchWithdrawals();
    } catch (err) {
      console.error(err);
      toast.error(err?.response?.data?.detail || "Failed to delete entry");
    } finally {
      setProcessing(null);
    }
  };

  const filteredUsers = users.filter(user =>
    user.name?.toLowerCase().includes(userSearch.toLowerCase()) ||
    user.email?.toLowerCase().includes(userSearch.toLowerCase()) ||
    user.phone?.includes(userSearch)
  ).slice(0, 10);

  const fetchWithdrawals = async () => {
    setLoading(true);
    try {
      const res = await api.get("/admin/withdrawals", {
        params: filter !== "all" ? { status: filter } : {},
      });
      setWithdrawals(res.data || []);
    } catch (err) {
      console.error("Failed to fetch withdrawals:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (withdrawalId, status) => {
    setProcessing(withdrawalId);

    const currentRef = (paymentRefs[withdrawalId] || "").trim();

    if (status === "rejected") {
      const ok = window.confirm(
        "Are you sure you want to reject this withdrawal?"
      );
      if (!ok) {
        setProcessing(null);
        return;
      }
    }

    try {
      await api.post(`/admin/withdrawals/${withdrawalId}/approve`, {
        status,
        remarks: "",
        paymentReference:
          status === "approved" && currentRef ? currentRef : undefined,
      });

      alert(`Withdrawal ${status} successfully!`);

      setPaymentRefs((prev) => ({
        ...prev,
        [withdrawalId]: "",
      }));

      await fetchWithdrawals();
    } catch (err) {
      console.error(err);
      alert(err?.response?.data?.detail || `Failed to ${status} withdrawal`);
    } finally {
      setProcessing(null);
    }
  };

  const renderStatusChip = (status) => {
    const base = "px-3 py-1 rounded-full text-xs font-semibold";
    switch (status) {
      case "paid":
        return `${base} bg-success-light text-success`;
      case "approved":
        return `${base} bg-primary-light text-primary`;
      case "rejected":
        return `${base} bg-error-light text-error`;
      default:
        return `${base} bg-warning-light text-warning`;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Filters and Actions */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          {["pending", "approved", "paid", "all"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${filter === f
                ? "bg-primary text-white"
                : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
            >
              {f.charAt(0).toUpperCase() + f.slice(1)}
              {filter === f && (
                <span className="ml-2 bg-white/20 px-2 py-0.5 rounded-full text-xs">
                  {withdrawals.length}
                </span>
              )}
            </button>
          ))}
        </div>

        <button
          onClick={() => setShowCreateForm(true)}
          className="flex items-center gap-2 bg-primary text-white px-4 py-2 rounded-lg hover:bg-primary-dark transition-colors shadow-lg shadow-primary/20"
        >
          <Plus className="w-5 h-5" />
          Create Manual Withdrawal
        </button>
      </div>

      {/* Create Manual Withdrawal Modal */}
      {showCreateForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50 overflow-y-auto">
          <div className="bg-white rounded-xl w-full max-w-xl p-6 shadow-2xl my-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold text-gray-900">Create Manual Withdrawal</h2>
              <button
                onClick={() => setShowCreateForm(false)}
                className="text-gray-400 hover:text-gray-600 p-1"
              >
                <XCircle className="w-6 h-6" />
              </button>
            </div>

            <form onSubmit={handleCreateManualWithdrawal} className="space-y-4">
              {/* User Selection */}
              <div className="relative">
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Step 1: Select User
                </label>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Search by name, email or phone..."
                    value={userSearch}
                    onChange={(e) => {
                      setUserSearch(e.target.value);
                      setSelectedUser(null);
                    }}
                    className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                  />
                </div>

                {userSearch && !selectedUser && (
                  <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-xl max-h-60 overflow-y-auto">
                    {filteredUsers.length > 0 ? (
                      filteredUsers.map(user => (
                        <button
                          key={user.id}
                          type="button"
                          onClick={() => {
                            setSelectedUser(user);
                            setUserSearch(user.name);
                            setNewWithdrawal({ ...newWithdrawal, userId: user.id });
                          }}
                          className="w-full px-4 py-3 text-left hover:bg-gray-50 border-b border-gray-100 last:border-0"
                        >
                          <div className="font-semibold text-sm text-gray-900">{user.name}</div>
                          <div className="text-xs text-gray-500">{user.email} • {user.phone}</div>
                        </button>
                      ))
                    ) : (
                      <div className="p-4 text-center text-sm text-gray-500">No users found</div>
                    )}
                  </div>
                )}

                {selectedUser && (
                  <div className="mt-2 p-3 bg-primary-light/30 border border-primary-light rounded-lg flex items-center justify-between">
                    <div>
                      <p className="text-sm font-bold text-gray-900">{selectedUser.name}</p>
                      <p className="text-xs text-gray-600">{selectedUser.email}</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => { setSelectedUser(null); setUserSearch(""); }}
                      className="text-primary hover:text-primary-dark text-xs font-semibold"
                    >
                      Change
                    </button>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">
                    Withdrawal Type
                  </label>
                  <select
                    value={newWithdrawal.type}
                    onChange={(e) => setNewWithdrawal({ ...newWithdrawal, type: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                  >
                    <option value="earnings">Earnings Balance</option>
                    <option value="capital">Capital Balance</option>
                    <option value="networking">Networking Balance</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">
                    Amount (₹)
                  </label>
                  <input
                    type="number"
                    required
                    placeholder="Enter amount"
                    value={newWithdrawal.amount}
                    onChange={(e) => setNewWithdrawal({ ...newWithdrawal, amount: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm font-mono"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Custom Date (Optional)
                </label>
                <input
                  type="datetime-local"
                  value={newWithdrawal.createdAt}
                  onChange={(e) => setNewWithdrawal({ ...newWithdrawal, createdAt: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                />
                <p className="text-[10px] text-gray-500 mt-1">Leave blank for today. Used for record keeping.</p>
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Payment Reference
                </label>
                <input
                  type="text"
                  placeholder="UTR / Transaction ID"
                  value={newWithdrawal.paymentReference}
                  onChange={(e) => setNewWithdrawal({ ...newWithdrawal, paymentReference: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Admin Remark
                </label>
                <textarea
                  placeholder="Internal note about this manual withdrawal..."
                  value={newWithdrawal.remarks}
                  onChange={(e) => setNewWithdrawal({ ...newWithdrawal, remarks: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                  rows="2"
                />
              </div>

              <div className="bg-gray-50 p-3 rounded-lg flex items-center gap-3">
                <input
                  type="checkbox"
                  id="autoApproveWithdraw"
                  checked={newWithdrawal.autoApprove}
                  onChange={(e) => setNewWithdrawal({ ...newWithdrawal, autoApprove: e.target.checked })}
                  className="w-4 h-4 text-primary focus:ring-primary border-gray-300 rounded"
                />
                <label htmlFor="autoApproveWithdraw" className="text-sm text-gray-700 font-medium">
                  Auto-Approve and Deduct Balance immediately
                </label>
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 font-bold py-3 rounded-lg transition-colors border border-gray-200"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={processing === "creating"}
                  className="flex-3 bg-primary hover:bg-primary-dark text-white font-bold py-3 rounded-lg shadow-lg shadow-primary/20 disabled:opacity-50 transition-all flex items-center justify-center gap-2"
                >
                  {processing === "creating" ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Plus className="w-5 h-5" />}
                  Create Manual Withdrawal
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Withdrawals List */}
      <div className="space-y-4">
        {withdrawals.length > 0 ? (
          withdrawals.map((withdrawal) => {
            const beneficiary = withdrawal.beneficiary || {};
            const isPending = withdrawal.status === "pending";
            const refValue = paymentRefs[withdrawal.id] || "";
            const isUPI = beneficiary.type === "UPI";

            return (
              <div
                key={withdrawal.id}
                className="bg-white rounded-lg border border-gray-200 p-6"
              >
                {/* Top row: user and status */}
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="font-semibold text-gray-900 text-lg break-all">
                        {withdrawal.userName}
                      </h3>
                      {withdrawal.isManualWithdrawal && (
                        <span className="px-2 py-0.5 bg-purple-100 text-purple-700 text-[10px] font-bold rounded uppercase tracking-wider border border-purple-200">
                          Manual
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-600 break-all">
                      {withdrawal.userEmail}
                    </p>
                    <p className="text-xs text-gray-500 mt-1 flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {formatIndianDateTime(withdrawal.createdAt)}
                    </p>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <span className={`${renderStatusChip(withdrawal.status)} self-start whitespace-nowrap`}>
                      {withdrawal.status.toUpperCase()}
                    </span>
                    {withdrawal.isManualWithdrawal && (
                      <button
                        onClick={() => handleDeleteManualEntry(withdrawal.id)}
                        disabled={processing === withdrawal.id}
                        className="flex items-center gap-1 text-xs text-error hover:text-error-dark font-medium transition-colors"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                        Delete Entry
                      </button>
                    )}
                  </div>
                </div>

                {/* Amount + type + balances */}
                <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-4">
                  <div className="bg-gray-50 rounded-lg p-3">
                    <p className="text-[10px] sm:text-xs text-gray-600 mb-1">Type</p>
                    <p className="text-sm sm:text-base font-semibold text-gray-900 capitalize">
                      {withdrawal.type}
                    </p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3 border-l-2 border-primary">
                    <p className="text-[10px] sm:text-xs text-gray-600 mb-1 font-medium">Amount</p>
                    <p className="text-base sm:text-lg font-mono font-bold text-primary">
                      {formatIndianCurrency(withdrawal.amount)}
                    </p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3">
                    <p className="text-[10px] sm:text-xs text-gray-600 mb-1">Actual Bal</p>
                    <p className="font-mono text-xs sm:text-sm text-gray-900">
                      {formatIndianCurrency(withdrawal.actualBalance || 0)}
                    </p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-3">
                    <p className="text-[10px] sm:text-xs text-gray-600 mb-1">Withdrawable</p>
                    <p className="font-mono text-xs sm:text-sm text-gray-900">
                      {formatIndianCurrency(withdrawal.withdrawableBalance || 0)}
                    </p>
                  </div>
                </div>

                {/* Beneficiary block */}
                <div className="mb-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-gray-50 rounded-lg p-3">
                    <p className="text-xs text-gray-600 mb-1">Beneficiary</p>
                    {beneficiary.name ? (
                      <>
                        <p className="text-sm font-semibold text-gray-900">
                          {beneficiary.name}
                        </p>
                        <p className="mt-1 inline-flex items-center gap-1 text-[11px]">
                          <span className="px-2 py-0.5 rounded-full bg-gray-200 text-gray-800 font-medium">
                            {beneficiary.type || "UNKNOWN"}
                          </span>
                          <span className="text-gray-500">
                            ID: {withdrawal.beneficiaryId}
                          </span>
                        </p>
                      </>
                    ) : (
                      <>
                        <p className="text-xs text-gray-600 mb-1">
                          Beneficiary ID
                        </p>
                        <p className="font-mono text-xs text-gray-900 truncate">
                          {withdrawal.beneficiaryId}
                        </p>
                      </>
                    )}
                  </div>

                  <div className="bg-gray-50 rounded-lg p-3">
                    {isUPI ? (
                      <>
                        <p className="text-xs text-gray-600 mb-1">UPI ID</p>
                        {beneficiary.upiId ? (
                          <p className="font-mono text-sm text-gray-900">
                            {beneficiary.upiId}
                          </p>
                        ) : (
                          <p className="text-xs text-gray-500">
                            No UPI ID found
                          </p>
                        )}
                        <p className="mt-1 text-[11px] text-gray-600">
                          Payout will be sent to this UPI handle.
                        </p>
                      </>
                    ) : (
                      <>
                        <p className="text-xs text-gray-600 mb-1">Bank</p>
                        {beneficiary.bankName ? (
                          <>
                            <p className="text-sm font-semibold text-gray-900">
                              {beneficiary.bankName}
                            </p>
                            <p className="text-xs text-gray-600">
                              {beneficiary.branchName || ""}
                            </p>
                          </>
                        ) : (
                          <p className="text-xs text-gray-500">
                            Bank details not available
                          </p>
                        )}
                      </>
                    )}
                  </div>

                  <div className="bg-gray-50 rounded-lg p-3">
                    {isUPI ? (
                      <>
                        <p className="text-xs text-gray-600 mb-1">
                          Verification
                        </p>
                        <p className="text-xs text-gray-700">
                          Status:{" "}
                          <span className="font-semibold">
                            {beneficiary.verified
                              ? "Verified"
                              : "Not verified"}
                          </span>
                        </p>
                        <p className="mt-1 text-[11px] text-gray-500">
                          Double-check UPI ID before approving large payouts.
                        </p>
                      </>
                    ) : (
                      <>
                        <p className="text-xs text-gray-600 mb-1">
                          Account / IFSC
                        </p>
                        {beneficiary.accountNumber ? (
                          <>
                            <p className="font-mono text-xs text-gray-900 truncate">
                              {beneficiary.accountNumber}
                            </p>
                            <p className="font-mono text-xs text-gray-700">
                              {beneficiary.ifsc}
                            </p>
                          </>
                        ) : (
                          <p className="text-xs text-gray-500">
                            Account / IFSC not available
                          </p>
                        )}
                      </>
                    )}
                  </div>
                </div>

                {/* Pending actions */}
                {isPending && (
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-semibold text-gray-700 mb-2">
                        Payment Reference (for approval)
                      </label>
                      <input
                        type="text"
                        value={refValue}
                        onChange={(e) =>
                          setPaymentRefs((prev) => ({
                            ...prev,
                            [withdrawal.id]: e.target.value,
                          }))
                        }
                        placeholder="Enter UTR / Transaction ID"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm"
                      />
                    </div>

                    <div className="flex flex-col sm:flex-row gap-3">
                      <button
                        onClick={() =>
                          handleApprove(withdrawal.id, "approved")
                        }
                        disabled={processing === withdrawal.id}
                        className="flex-1 bg-success hover:bg-success-dark text-white font-semibold py-3 rounded-lg flex items-center justify-center gap-2 disabled:opacity-50"
                      >
                        <CheckCircle className="w-5 h-5" />
                        Approve & Pay
                      </button>
                      <button
                        onClick={() =>
                          handleApprove(withdrawal.id, "rejected")
                        }
                        disabled={processing === withdrawal.id}
                        className="flex-1 bg-error hover:bg-error-dark text-white font-semibold py-3 rounded-lg flex items-center justify-center gap-2 disabled:opacity-50"
                      >
                        <XCircle className="w-5 h-5" />
                        Reject
                      </button>
                    </div>
                  </div>
                )}

                {/* Payment reference display */}
                {withdrawal.paymentReference && (
                  <div className="mt-4 bg-success-light rounded-lg p-3">
                    <p className="text-xs text-gray-600 mb-1">
                      Payment Reference
                    </p>
                    <p className="font-mono text-sm font-semibold text-gray-900">
                      {withdrawal.paymentReference}
                    </p>
                  </div>
                )}

                {/* Remarks display */}
                {withdrawal.remarks && (
                  <div className="mt-4 bg-gray-50 rounded-lg p-3">
                    <p className="text-xs text-gray-600 mb-1">Remarks</p>
                    <p className="text-sm text-gray-700">
                      {withdrawal.remarks}
                    </p>
                  </div>
                )}
              </div>
            );
          })
        ) : (
          <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
            <ArrowUpRight className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">
              No withdrawal requests
            </p>
            <p className="text-sm text-gray-500 mt-1">
              {filter === "pending"
                ? "No pending withdrawals to review"
                : `No ${filter} withdrawals`}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

// Component for Lock-in Requests Tab
const LockInRequestsTab = () => {
  const [requests, setRequests] = useState([]);
  const [filter, setFilter] = useState("pending");
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(null);
  const [remarks, setRemarks] = useState({});
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    fetchLockInRequests();
  }, [filter, refreshKey]);

  const fetchLockInRequests = async () => {
    setLoading(true);
    try {
      const res = await api.get("/earnings/admin/lockin-requests", {
        params: filter !== "all" ? { status: filter } : {}
      });
      setRequests(res.data || []);
    } catch (err) {
      console.error("Failed to fetch lock-in requests:", err);
      alert(err?.response?.data?.detail || "Failed to load requests");
    } finally {
      setLoading(false);
    }
  };

  const handleProcessRequest = async (requestId, approved) => {
    if (processing) return;

    const currentRemarks = (remarks[requestId] || "").trim();

    if (!approved && !currentRemarks) {
      alert("Please provide remarks when rejecting a request");
      return;
    }

    const action = approved ? "approve" : "reject";
    const confirmMsg = approved
      ? "Are you sure you want to approve this lock-in period change?"
      : "Are you sure you want to reject this lock-in period change?";

    if (!window.confirm(confirmMsg)) {
      return;
    }

    setProcessing(requestId);

    try {
      await api.post(`/earnings/admin/lockin-requests/${requestId}/process`, {
        approved,
        remarks: currentRemarks || null
      });

      alert(`Request ${action}d successfully!`);

      setRemarks(prev => ({
        ...prev,
        [requestId]: ""
      }));

      setRefreshKey(prev => prev + 1);
    } catch (err) {
      console.error(err);
      alert(err?.response?.data?.detail || `Failed to ${action} request`);
    } finally {
      setProcessing(null);
    }
  };

  const viewRequestDetails = (request) => {
    setSelectedRequest(request);
    setShowDetailsModal(true);
  };

  const getPeriodInfo = (period) => {
    const periodConfig = {
      weekly: {
        display: "Weekly",
        description: "Withdraw earnings every Monday",
        color: "bg-blue-100 text-blue-800"
      },
      monthly: {
        display: "Monthly",
        description: "Withdraw earnings on 1st of every month",
        color: "bg-green-100 text-green-800"
      },
      bimonthly: {
        display: "Bimonthly",
        description: "Withdraw earnings on 1st & 15th of every month",
        color: "bg-teal-100 text-teal-800"
      },
      quarterly: {
        display: "Quarterly",
        description: "Withdraw earnings on 1st of Jan, Apr, Jul, Oct",
        color: "bg-purple-100 text-purple-800"
      },
      halfyearly: {
        display: "Half-Yearly",
        description: "Withdraw earnings on 1st of Jan & Jul",
        color: "bg-orange-100 text-orange-800"
      },
      yearly: {
        display: "Yearly",
        description: "Withdraw earnings on 1st of January every year",
        color: "bg-red-100 text-red-800"
      }
    };

    return periodConfig[period] || { display: period, description: "", color: "bg-gray-100 text-gray-800" };
  };

  const getStatusChip = (status) => {
    const base = "px-3 py-1 rounded-full text-xs font-semibold inline-flex items-center gap-1";
    switch (status) {
      case "approved":
        return `${base} bg-success-light text-success`;
      case "rejected":
        return `${base} bg-error-light text-error`;
      default:
        return `${base} bg-warning-light text-warning`;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header with refresh button */}
      <div className="flex items-center justify-between">
        <div className="flex flex-wrap gap-2">
          {["pending", "approved", "rejected", "all"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${filter === f
                ? "bg-primary text-white"
                : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
            >
              {f.charAt(0).toUpperCase() + f.slice(1)}
              {filter === f && (
                <span className="ml-2 bg-white/20 px-2 py-0.5 rounded-full text-xs">
                  {requests.length}
                </span>
              )}
            </button>
          ))}
        </div>
        <button
          onClick={() => setRefreshKey(prev => prev + 1)}
          className="flex items-center gap-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Requests List */}
      <div className="space-y-4">
        {requests.length > 0 ? (
          requests.map((request) => {
            const currentPeriodInfo = getPeriodInfo(request.currentPeriod);
            const requestedPeriodInfo = getPeriodInfo(request.requestedPeriod);
            const isPending = request.status === "pending";

            return (
              <div
                key={request.id}
                className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-sm transition-shadow"
              >
                {/* Header Row */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="w-10 h-10 bg-primary-light rounded-full flex items-center justify-center">
                        <User className="w-5 h-5 text-primary" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900 text-lg">
                          {request.userName}
                        </h3>
                        <p className="text-sm text-gray-600">
                          {request.userEmail}
                        </p>
                      </div>
                    </div>
                    <p className="text-xs text-gray-500 flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      Requested {formatTimeAgo(request.requestedAt)}
                      {request.processedAt && (
                        <>
                          <span className="mx-1">•</span>
                          Processed {formatTimeAgo(request.processedAt)}
                        </>
                      )}
                    </p>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <span className={getStatusChip(request.status)}>
                      {request.status.toUpperCase()}
                    </span>
                    {request.processedBy && (
                      <p className="text-xs text-gray-500">
                        By: {request.processedByName}
                      </p>
                    )}
                  </div>
                </div>

                {/* Period Change Visualization */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className="text-center flex-1">
                      <span className={`px-3 py-1 rounded-full ${currentPeriodInfo.color}`}>
                        {currentPeriodInfo.display}
                      </span>
                      <p className="text-xs text-gray-600 mt-1">Current</p>
                    </div>
                    <div className="px-4">
                      <ChevronRight className="w-6 h-6 text-gray-400" />
                    </div>
                    <div className="text-center flex-1">
                      <span className={`px-3 py-1 rounded-full ${requestedPeriodInfo.color}`}>
                        {requestedPeriodInfo.display}
                      </span>
                      <p className="text-xs text-gray-600 mt-1">Requested</p>
                    </div>
                  </div>
                  <div className="text-center">
                    <p className="text-sm text-gray-700">
                      {requestedPeriodInfo.description}
                    </p>
                  </div>
                </div>

                {/* Actions for Pending Requests */}
                {isPending && (
                  <div className="space-y-4 pt-4 border-t border-gray-200">
                    <div>
                      <label className="block text-sm font-semibold text-gray-700 mb-2">
                        Remarks (Required for rejection)
                      </label>
                      <textarea
                        value={remarks[request.id] || ""}
                        onChange={(e) =>
                          setRemarks(prev => ({
                            ...prev,
                            [request.id]: e.target.value
                          }))
                        }
                        placeholder="Enter remarks for approval/rejection"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary text-sm min-h-[80px]"
                        rows="3"
                      />
                    </div>

                    <div className="flex flex-col sm:flex-row gap-3">
                      <button
                        onClick={() => handleProcessRequest(request.id, true)}
                        disabled={processing === request.id}
                        className="flex-1 bg-success hover:bg-success-dark text-white font-semibold py-3 rounded-lg flex items-center justify-center gap-2 disabled:opacity-50"
                      >
                        <CheckCircle className="w-5 h-5" />
                        {processing === request.id ? "Processing..." : "Approve"}
                      </button>
                      <button
                        onClick={() => handleProcessRequest(request.id, false)}
                        disabled={processing === request.id || !remarks[request.id]?.trim()}
                        className="flex-1 bg-error hover:bg-error-dark text-white font-semibold py-3 rounded-lg flex items-center justify-center gap-2 disabled:opacity-50"
                      >
                        <XCircle className="w-5 h-5" />
                        {processing === request.id ? "Processing..." : "Reject"}
                      </button>
                      <button
                        onClick={() => viewRequestDetails(request)}
                        className="px-6 bg-gray-100 hover:bg-gray-200 text-gray-700 font-semibold py-3 rounded-lg flex items-center justify-center gap-2"
                      >
                        <AlertCircle className="w-5 h-5" />
                        View Details
                      </button>
                    </div>
                  </div>
                )}

                {/* Processed Request Info */}
                {!isPending && (
                  <div className="space-y-4 pt-4 border-t border-gray-200">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <p className="text-xs text-gray-600 mb-1">Processed By</p>
                        <p className="text-sm font-semibold text-gray-900">
                          {request.processedByName || "System"}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-600 mb-1">Processed At</p>
                        <p className="text-sm text-gray-900">
                          {formatIndianDateTime(request.processedAt)}
                        </p>
                      </div>
                    </div>

                    {request.remarks && (
                      <div>
                        <p className="text-xs text-gray-600 mb-1">Remarks</p>
                        <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded-lg">
                          {request.remarks}
                        </p>
                      </div>
                    )}

                    <div className="flex justify-end">
                      <button
                        onClick={() => viewRequestDetails(request)}
                        className="px-4 py-2 text-primary font-semibold hover:text-primary-dark flex items-center gap-2"
                      >
                        View Details
                        <ChevronRight className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        ) : (
          <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
            <Calendar className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">
              No lock-in period change requests
            </p>
            <p className="text-sm text-gray-500 mt-1">
              {filter === "pending"
                ? "No pending requests to review"
                : `No ${filter} requests`}
            </p>
          </div>
        )}
      </div>

      {/* Details Modal */}
      {showDetailsModal && selectedRequest && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto font-primary shadow-lg ring-1 ring-black ring-opacity-5">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold text-gray-900">
                  Lock-in Period Change Details
                </h2>
                <button
                  onClick={() => setShowDetailsModal(false)}
                  className="text-gray-400 hover:text-gray-600 p-2"
                >
                  <XCircle className="w-6 h-6" />
                </button>
              </div>

              <div className="space-y-6">
                {/* User Info */}
                <div className="bg-gray-50 rounded-lg p-4">
                  <h3 className="font-semibold text-gray-700 mb-3">User Information</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <p className="text-xs text-gray-600 mb-1">Name</p>
                      <p className="text-sm font-semibold">{selectedRequest.userName}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-600 mb-1">Email</p>
                      <p className="text-sm font-semibold">{selectedRequest.userEmail}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-600 mb-1 font-mono">User ID</p>
                      <p className="text-xs text-gray-500 truncate">{selectedRequest.userId}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-600 mb-1 font-mono">Request ID</p>
                      <p className="text-xs text-gray-500 truncate">{selectedRequest.id}</p>
                    </div>
                  </div>
                </div>

                {/* Period Change */}
                <div className="bg-blue-50/50 border border-blue-100 rounded-lg p-4">
                  <h3 className="font-semibold text-gray-700 mb-3">Period Change</h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 relative">
                    <div className="text-center relative z-10">
                      <div className={`px-4 py-2 rounded-lg ${getPeriodInfo(selectedRequest.currentPeriod).color} mb-2 inline-block w-full sm:w-auto`}>
                        <p className="text-lg font-bold">{getPeriodInfo(selectedRequest.currentPeriod).display}</p>
                      </div>
                      <p className="text-sm text-gray-600">Current Period</p>
                    </div>
                    <div className="hidden sm:block absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2">
                      <ChevronRight className="w-6 h-6 text-blue-300" />
                    </div>
                    <div className="text-center relative z-10">
                      <div className={`px-4 py-2 rounded-lg ${getPeriodInfo(selectedRequest.requestedPeriod).color} mb-2 inline-block w-full sm:w-auto`}>
                        <p className="text-lg font-bold">{getPeriodInfo(selectedRequest.requestedPeriod).display}</p>
                      </div>
                      <p className="text-sm text-gray-600">Requested Period</p>
                    </div>
                  </div>
                </div>

                {/* Timeline */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-gray-700">Timeline</h3>
                  <div className="space-y-4">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-primary-light flex items-center justify-center shrink-0">
                        <Clock className="w-4 h-4 text-primary" />
                      </div>
                      <div className="flex-1">
                        <p className="text-sm font-semibold">Request Submitted</p>
                        <p className="text-xs text-gray-500">
                          {formatIndianDateTime(selectedRequest.requestedAt)}
                        </p>
                      </div>
                    </div>

                    {selectedRequest.processedAt && (
                      <div className="flex items-center gap-3">
                        <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${selectedRequest.status === "approved"
                          ? "bg-success-light"
                          : "bg-error-light"
                          }`}>
                          {selectedRequest.status === "approved" ? (
                            <CheckCircle className="w-4 h-4 text-success" />
                          ) : (
                            <XCircle className="w-4 h-4 text-error" />
                          )}
                        </div>
                        <div className="flex-1">
                          <p className="text-sm font-semibold capitalize">
                            {selectedRequest.status}
                          </p>
                          <p className="text-xs text-gray-500">
                            By {selectedRequest.processedByName || "Admin"} at {formatIndianDateTime(selectedRequest.processedAt)}
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Remarks */}
                {selectedRequest.remarks && (
                  <div>
                    <h3 className="font-semibold text-gray-700 mb-2">Remarks</h3>
                    <div className="bg-gray-50 rounded-lg p-4">
                      <p className="text-sm text-gray-700 italic">"{selectedRequest.remarks}"</p>
                    </div>
                  </div>
                )}
              </div>

              <div className="mt-8 pt-6 border-t border-gray-100 flex justify-end">
                <button
                  onClick={() => setShowDetailsModal(false)}
                  className="px-6 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 font-semibold rounded-lg transition-colors border border-gray-200"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};


// Main AdminWithdrawals Component with Tabs
const AdminWithdrawals = () => {
  const [activeTab, setActiveTab] = useState("withdrawals");

  const tabs = [
    {
      id: "withdrawals",
      label: "Withdrawal Requests",
      icon: ArrowUpRight,
      component: WithdrawalsTab
    },
    {
      id: "lockin",
      label: "Lock-in Period Requests",
      icon: Calendar,
      component: LockInRequestsTab
    },
  ];

  const ActiveComponent = tabs.find(tab => tab.id === activeTab)?.component;

  return (
    <Layout>
      <Toaster position="top-right" />
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-heading font-bold text-gray-900">
            Admin Dashboard
          </h1>
          <p className="text-gray-600 mt-1">Manage withdrawal and earnings settings</p>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 -mx-4 px-4 sm:mx-0 sm:px-0">
          <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide -mx-4 px-4 sm:mx-0 sm:px-0 sm:overflow-visible">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-6 py-3 rounded-lg text-sm font-semibold transition-all whitespace-nowrap min-w-fit ${isActive
                    ? "bg-primary text-white shadow-lg shadow-primary/20 scale-105"
                    : "bg-surface text-gray-600 hover:bg-gray-100 border border-gray-100"
                    }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Active Tab Content */}
        <div className="mt-6">
          {ActiveComponent && <ActiveComponent />}
        </div>
      </div>
    </Layout>
  );
};

export default AdminWithdrawals;
