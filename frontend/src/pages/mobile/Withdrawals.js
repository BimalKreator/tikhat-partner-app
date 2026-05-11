import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import MobileLayout from "../../components/MobileLayout";
import { useAuth } from "../../context/AuthContext";
import api from "../../utils/api";
import { formatIndianCurrency } from "../../utils/formatters";
import {
  AlertCircle,
  ArrowUpRight,
  ArrowLeft,
  Wallet,
  TrendingUp,
  Users,
  CreditCard,
  CheckCircle,
  Shield,
  Info,
  Loader2,
} from "lucide-react";
import toast, { Toaster } from "react-hot-toast";

const BALANCE_TYPES = [
  { key: "earnings", label: "Earnings", desc: "Revenue from production cycles", Icon: TrendingUp, color: "#22c55e", bg: "#f0fdf4" },
  { key: "capital", label: "Capital", desc: "Your invested production fund", Icon: Wallet, color: "#3b82f6", bg: "#eff6ff" },
  { key: "networking", label: "Network", desc: "Referral & commission rewards", Icon: Users, color: "#f59e0b", bg: "#fffbeb" },
];

const Withdrawals = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [wallet, setWallet] = useState(null);
  const [beneficiaries, setBeneficiaries] = useState([]);
  const [withdrawalType, setWithdrawalType] = useState("earnings");
  const [amount, setAmount] = useState("");
  const [selectedBeneficiary, setSelectedBeneficiary] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [serverBalanceInfo, setServerBalanceInfo] = useState(null);
  const [checkingCanWithdraw, setCheckingCanWithdraw] = useState(false);

  useEffect(() => { fetchData(); }, []);

  const fetchData = async () => {
    try {
      const [walletRes, beneficiariesRes] = await Promise.all([
        api.get("/wallets/me"),
        api.get("/bank-details"),
      ]);
      setWallet(walletRes.data);
      const bens = beneficiariesRes.data || [];
      setBeneficiaries(bens);
      if (bens.length > 0) setSelectedBeneficiary(bens[0].bankdetailId);
      setLoading(false);
    } catch (err) {
      console.error("Failed to fetch data:", err);
      toast.error("Failed to load wallet / beneficiaries");
      setLoading(false);
    }
  };

  const parseAmt = (v) => { const n = parseFloat(v); return Number.isFinite(n) ? n : NaN; };

  const maxAmount = (() => {
    if (!wallet) return 0;
    if (withdrawalType === "capital") return wallet?.capitalBalance ?? 0;
    if (withdrawalType === "networking") return wallet?.networkBalance ?? 0;
    return wallet?.earningsBalance ?? 0;
  })();

  const withdrawableForType = (() => {
    if (serverBalanceInfo && serverBalanceInfo.type === withdrawalType && typeof serverBalanceInfo.withdrawableBalance === "number") {
      return Math.max(0, serverBalanceInfo.withdrawableBalance || 0);
    }
    return Math.max(0, maxAmount || 0);
  })();

  useEffect(() => {
    let cancelled = false;
    const runCheck = async () => {
      try {
        setCheckingCanWithdraw(true);
        const res = await api.get("/withdrawals/can-withdraw", { params: { type: withdrawalType, amount: 0 } });
        if (cancelled) return;
        const data = res?.data || {};
        setServerBalanceInfo({
          type: withdrawalType,
          withdrawableBalance: data.withdrawableBalance ?? 0,
          pendingAmount: data.pendingAmount ?? 0,
          actualBalance: data.actualBalance ?? 0,
        });
      } catch (err) {
        if (!cancelled) setServerBalanceInfo(null);
      } finally {
        if (!cancelled) setCheckingCanWithdraw(false);
      }
    };
    runCheck();
    return () => { cancelled = true; };
  }, [withdrawalType]);

  const validateBeforeSubmit = (amt) => {
    if (!user) { toast.error("Session expired. Please login again."); navigate("/login"); return false; }
    if (!selectedBeneficiary) { toast.error("Please add a beneficiary first"); navigate("/profile"); return false; }
    if (!Number.isFinite(amt) || amt <= 0) { toast.error("Enter a valid amount"); return false; }
    if (amt < 100) { toast.error("Minimum withdrawal: ₹100"); return false; }
    if (amt > withdrawableForType) { toast.error("Amount exceeds withdrawable balance"); return false; }
    return true;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const amt = parseAmt(amount);
    if (!validateBeforeSubmit(amt)) return;
    setSubmitting(true);
    try {
      const res = await api.post("/withdrawals", { type: withdrawalType, amount: amt, beneficiaryId: selectedBeneficiary });
      const data = res?.data || {};
      setServerBalanceInfo({ type: data.type || withdrawalType, withdrawableBalance: data.withdrawableBalance ?? withdrawableForType });
      toast.success(`Withdrawal of ${formatIndianCurrency(amt)} submitted successfully!`);
      await fetchData();
      setAmount("");
    } catch (err) {
      toast.error(err?.response?.data?.detail || "Failed to submit withdrawal request");
    } finally {
      setSubmitting(false);
    }
  };

  const activeType = BALANCE_TYPES.find((t) => t.key === withdrawalType) || BALANCE_TYPES[0];

  if (loading) {
    return (
      <MobileLayout showBottomNav={false}>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-500 border-t-transparent" />
        </div>
      </MobileLayout>
    );
  }

  return (
    <MobileLayout showBottomNav={false}>
      <Toaster position="top-right" />
      <div className="p-4 space-y-4 pb-8">
        {/* Header */}
        <div className="flex items-center gap-3">
          <button onClick={() => navigate(-1)} className="p-2 hover:bg-gray-100 rounded-full">
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-gray-900">Withdraw Funds</h1>
            <p className="text-xs text-gray-500">Transfer to your linked bank / UPI</p>
          </div>
        </div>

        {/* KYC Warning */}
        {user?.kycStatus !== "Approved" && (
          <div className="flex items-start gap-2 bg-red-50 border border-red-200 rounded-xl p-3">
            <AlertCircle className="w-4 h-4 text-red-500 mt-0.5 shrink-0" />
            <div>
              <p className="text-xs font-semibold text-red-700">KYC Required</p>
              <p className="text-[10px] text-red-600 mt-0.5">Complete KYC verification before requesting withdrawals.</p>
            </div>
          </div>
        )}

        {/* Balance Overview */}
        <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-gray-900">Available Balance</h3>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-gray-100 text-gray-500">Live snapshot</span>
          </div>
          <div className="grid grid-cols-3 gap-2">
            {BALANCE_TYPES.map((bt) => {
              const bal = bt.key === "capital" ? wallet?.capitalBalance : bt.key === "networking" ? wallet?.networkBalance : wallet?.earningsBalance;
              return (
                <div key={bt.key} className="rounded-xl p-2.5" style={{ backgroundColor: bt.bg }}>
                  <div className="flex items-center gap-1 mb-1">
                    <bt.Icon className="w-3 h-3" style={{ color: bt.color }} />
                    <span className="text-[10px] text-gray-600">{bt.label}</span>
                  </div>
                  <p className="text-sm font-mono font-bold" style={{ color: bt.color }}>
                    {formatIndianCurrency(bal ?? 0)}
                  </p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Withdrawal Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm space-y-4">
            <h3 className="text-sm font-semibold text-gray-900">Withdrawal Details</h3>

            {/* Type Selector */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-2">Withdrawal Type</label>
              <div className="grid grid-cols-3 gap-2">
                {BALANCE_TYPES.map((bt) => {
                  const isActive = withdrawalType === bt.key;
                  return (
                    <button
                      key={bt.key}
                      type="button"
                      onClick={() => setWithdrawalType(bt.key)}
                      className={`rounded-xl p-3 text-center transition-all border-2 ${isActive ? "shadow-md" : "border-gray-200 bg-gray-50 hover:border-gray-300"
                        }`}
                      style={isActive ? { borderColor: bt.color, backgroundColor: bt.bg } : {}}
                    >
                      <bt.Icon className="w-4 h-4 mx-auto mb-1" style={{ color: isActive ? bt.color : "#9ca3af" }} />
                      <p className={`text-[10px] font-bold ${isActive ? "" : "text-gray-500"}`} style={isActive ? { color: bt.color } : {}}>
                        {bt.label}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Amount */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1.5">Amount (₹)</label>
              <div className="relative">
                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 font-semibold text-sm">₹</span>
                <input
                  type="number"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  placeholder="Enter amount (min ₹100)"
                  max={withdrawableForType || 0}
                  min="100"
                  step="0.01"
                  required
                  className="w-full pl-8 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white transition-colors"
                />
              </div>

              {/* Balance breakdown */}
              <div className="mt-2 space-y-1 bg-gray-50 rounded-lg p-2.5">
                <div className="flex justify-between text-[11px]">
                  <span className="text-gray-500">Wallet Balance:</span>
                  <span className="font-semibold text-gray-700">{formatIndianCurrency(serverBalanceInfo?.actualBalance || maxAmount || 0)}</span>
                </div>
                {serverBalanceInfo?.pendingAmount > 0 && (
                  <div className="flex justify-between text-[11px]">
                    <span className="text-amber-600 font-medium">Pending Requests:</span>
                    <span className="font-semibold text-amber-600">-{formatIndianCurrency(serverBalanceInfo.pendingAmount)}</span>
                  </div>
                )}
                {withdrawalType === "capital" && serverBalanceInfo?.actualBalance > (serverBalanceInfo?.withdrawableBalance + (serverBalanceInfo?.pendingAmount || 0)) && (
                  <div className="flex justify-between text-[11px]">
                    <span className="text-gray-500">Locked (Unmatured):</span>
                    <span className="font-semibold text-gray-500">-{formatIndianCurrency(serverBalanceInfo.actualBalance - serverBalanceInfo.withdrawableBalance - (serverBalanceInfo.pendingAmount || 0))}</span>
                  </div>
                )}
                <div className="flex justify-between text-xs pt-1 border-t border-gray-200">
                  <span className="font-bold text-gray-800">Withdrawable:</span>
                  {checkingCanWithdraw ? (
                    <span className="text-blue-500 animate-pulse text-[10px]">Calculating...</span>
                  ) : (
                    <span className="font-bold text-green-600">{formatIndianCurrency(withdrawableForType)}</span>
                  )}
                </div>
              </div>
            </div>

            {/* Beneficiary */}
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1.5">Beneficiary</label>
              {beneficiaries.length > 0 ? (
                <div className="relative">
                  <CreditCard className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <select
                    value={selectedBeneficiary}
                    onChange={(e) => setSelectedBeneficiary(e.target.value)}
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none appearance-none"
                  >
                    {beneficiaries.map((ben, index) => (
                      <option key={ben.bankdetailId || `${ben.name}-${index}`} value={ben.bankdetailId}>
                        {ben.name} – {ben.type === "UPI" ? ben.upiId : `A/C ****${String(ben.accountNumber || "").slice(-4)}`}
                      </option>
                    ))}
                  </select>
                </div>
              ) : (
                <div className="text-center py-4 bg-gray-50 rounded-xl border-2 border-dashed border-gray-200">
                  <CreditCard className="w-6 h-6 text-gray-300 mx-auto mb-2" />
                  <p className="text-xs text-gray-500 mb-2">No beneficiaries added</p>
                  <button
                    type="button"
                    onClick={() => navigate("/profile")}
                    className="text-xs text-[#0A4683] font-bold hover:underline"
                  >
                    Add Beneficiary →
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={submitting || user?.kycStatus !== "Approved" || !selectedBeneficiary || !amount || parseAmt(amount) < 100 || parseAmt(amount) > withdrawableForType}
            className="w-full bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white font-semibold py-3.5 rounded-xl shadow-lg disabled:opacity-40 disabled:shadow-none flex items-center justify-center gap-2 transition-all hover:shadow-xl"
          >
            {submitting ? (
              <><Loader2 className="w-4 h-4 animate-spin" /> Processing...</>
            ) : (
              <><ArrowUpRight className="w-5 h-5" /> Request Withdrawal</>
            )}
          </button>
        </form>

        {/* Info */}
        <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
          <div className="flex items-center gap-2 mb-2">
            <Info className="w-4 h-4 text-gray-500" />
            <h4 className="text-xs font-semibold text-gray-700">Important</h4>
          </div>
          <ul className="text-[11px] text-gray-500 space-y-1.5">
            <li className="flex items-start gap-1.5"><span className="text-gray-400 mt-0.5">•</span>Minimum withdrawal: ₹100</li>
            <li className="flex items-start gap-1.5"><span className="text-gray-400 mt-0.5">•</span>Subject to admin approval (1-3 business days)</li>
            <li className="flex items-start gap-1.5"><span className="text-gray-400 mt-0.5">•</span>Balance is validated server-side before processing</li>
            <li className="flex items-start gap-1.5"><span className="text-gray-400 mt-0.5">•</span>Plan lock-in periods apply for capital withdrawals</li>
          </ul>
        </div>
      </div>
    </MobileLayout>
  );
};

export default Withdrawals;
