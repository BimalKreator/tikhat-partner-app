import React, { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import MobileLayout from "../../components/MobileLayout";
import { useAuth } from "../../context/AuthContext";
import api from "../../utils/api";
import { formatIndianCurrency } from "../../utils/formatters";
import {
  Building,
  Copy,
  Check,
  AlertCircle,
  ArrowLeft,
  IndianRupee,
  ArrowRight,
  Sparkles,
  Shield,
  Clock,
  CheckCircle,
  FileText,
  CreditCard,
} from "lucide-react";

const Deposits = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [searchParams] = useSearchParams();

  const [plans, setPlans] = useState([]);
  const [bankDetails, setBankDetails] = useState(null);
  const [selectedPlan, setSelectedPlan] = useState(searchParams.get("planId") || "");
  const [amount, setAmount] = useState("");
  const [transactionId, setTransactionId] = useState("");
  const [copied, setCopied] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [depositSuccess, setDepositSuccess] = useState(false);

  useEffect(() => { fetchData(); }, []);

  const fetchData = async () => {
    try {
      const [plansRes, configRes] = await Promise.all([
        api.get("/plans"),
        api.get("/config/bank-details"),
      ]);
      setPlans(plansRes.data);
      setBankDetails(configRes.data);
    } catch (err) {
      console.error("Failed to fetch deposit data:", err);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text, field) => {
    navigator.clipboard.writeText(text);
    setCopied(field);
    setTimeout(() => setCopied(""), 2000);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.post("/deposits", {
        planId: selectedPlan || null,
        amount: parseFloat(amount),
        transactionId,
      });
      setDepositSuccess(true);
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to submit deposit");
    } finally {
      setSubmitting(false);
    }
  };

  const selectedPlanData = plans.find((p) => p.id === selectedPlan);

  if (loading) {
    return (
      <MobileLayout showBottomNav={false}>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-500 border-t-transparent" />
        </div>
      </MobileLayout>
    );
  }

  // ── Success State ──────────────────────────────────────────
  if (depositSuccess) {
    return (
      <MobileLayout showBottomNav={false}>
        <div className="flex flex-col items-center justify-center min-h-[70vh] px-6 text-center">
          <div className="w-24 h-24 rounded-full bg-green-100 flex items-center justify-center mb-6 animate-bounce">
            <CheckCircle className="w-12 h-12 text-green-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Deposit Submitted!</h2>
          <p className="text-sm text-gray-500 mb-2 max-w-xs">
            Your deposit of <span className="font-bold text-gray-900">{formatIndianCurrency(parseFloat(amount))}</span> is under verification.
          </p>
          <p className="text-xs text-gray-400 mb-8">
            UTR: <span className="font-mono font-semibold">{transactionId}</span>
          </p>

          <div className="bg-blue-50 rounded-xl p-4 mb-6 w-full max-w-xs border border-blue-200">
            <div className="flex items-start gap-2">
              <Clock className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
              <p className="text-xs text-blue-700 leading-relaxed">
                Verification typically takes 15-30 minutes during business hours. You'll receive a notification once approved.
              </p>
            </div>
          </div>

          <div className="flex gap-3 w-full max-w-xs">
            <button
              onClick={() => navigate("/home")}
              className="flex-1 bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white py-3 rounded-xl font-semibold shadow-lg"
            >
              Go Home
            </button>
            <button
              onClick={() => { setDepositSuccess(false); setAmount(""); setTransactionId(""); }}
              className="flex-1 bg-gray-100 text-gray-700 py-3 rounded-xl font-semibold hover:bg-gray-200"
            >
              New Deposit
            </button>
          </div>
        </div>
      </MobileLayout>
    );
  }

  // ── Main Form ──────────────────────────────────────────────
  return (
    <MobileLayout showBottomNav={false}>
      <div className="p-4 space-y-4 pb-8">
        {/* Header */}
        <div className="flex items-center gap-3">
          <button onClick={() => navigate(-1)} className="p-2 hover:bg-gray-100 rounded-full">
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-gray-900">Start Production Cycle</h1>
            <p className="text-xs text-gray-500">Manual bank transfer deposit</p>
          </div>
        </div>

        {/* KYC Info */}
        {user?.kycStatus !== "Approved" && (
          <div className="flex items-start gap-2 bg-amber-50 border border-amber-200 rounded-xl p-3">
            <AlertCircle className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" />
            <p className="text-xs text-amber-700">
              KYC is optional. Completing KYC unlocks higher limits and faster approvals.
            </p>
          </div>
        )}

        {/* Plan Selector */}
        {plans.length > 0 && (
          <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <Sparkles className="w-4 h-4 text-purple-500" />
              <h3 className="font-semibold text-sm text-gray-900">Select Plan</h3>
            </div>
            <div className="grid grid-cols-2 gap-2">
              {plans.map((plan) => {
                const isSelected = selectedPlan === plan.id;
                return (
                  <button
                    key={plan.id}
                    onClick={() => setSelectedPlan(plan.id)}
                    className={`rounded-xl p-3 text-left transition-all border-2 ${isSelected
                        ? "border-[#0A4683] bg-blue-50 shadow-md"
                        : "border-gray-200 bg-gray-50 hover:border-gray-300"
                      }`}
                  >
                    <p className={`text-xs font-bold ${isSelected ? "text-[#0A4683]" : "text-gray-700"}`}>
                      {plan.name}
                    </p>
                    {plan.minAmount && (
                      <p className="text-[10px] text-gray-500 mt-1">
                        Min: {formatIndianCurrency(plan.minAmount)}
                      </p>
                    )}
                    {plan.returnPercentage && (
                      <p className={`text-[10px] mt-0.5 font-semibold ${isSelected ? "text-green-600" : "text-gray-500"}`}>
                        {plan.returnPercentage}% returns
                      </p>
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Bank Details Card */}
        <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Building className="w-4 h-4 text-[#0A4683]" />
            <h3 className="font-semibold text-sm text-gray-900">Transfer To</h3>
          </div>

          <div className="space-y-2">
            {[
              { label: "Account Name", value: bankDetails?.bank_account_name, key: "name", Icon: CreditCard },
              { label: "Account Number", value: bankDetails?.bank_account_number, key: "account", Icon: FileText },
              { label: "IFSC Code", value: bankDetails?.bank_ifsc, key: "ifsc", Icon: Shield },
              { label: "UPI ID", value: bankDetails?.upi_id, key: "upi", Icon: IndianRupee },
            ].map(({ label, value, key, Icon }) => (
              <div key={key} className="bg-gray-50 rounded-lg px-3 py-2.5 flex items-center justify-between">
                <div className="flex items-center gap-2.5 flex-1 min-w-0">
                  <Icon className="w-4 h-4 text-gray-400 shrink-0" />
                  <div className="min-w-0">
                    <p className="text-[10px] text-gray-500">{label}</p>
                    <p className="text-sm font-mono font-semibold text-gray-900 truncate">{value || "—"}</p>
                  </div>
                </div>
                {value && (
                  <button
                    onClick={() => copyToClipboard(value, key)}
                    className="p-1.5 hover:bg-gray-200 rounded-full transition-colors shrink-0 ml-2"
                  >
                    {copied === key ? (
                      <Check className="w-4 h-4 text-green-600" />
                    ) : (
                      <Copy className="w-4 h-4 text-gray-400" />
                    )}
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Deposit Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm">
            <h3 className="font-semibold text-sm text-gray-900 mb-4">Deposit Details</h3>

            <div className="space-y-4">
              {/* Amount */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1.5">Amount (₹)</label>
                <div className="relative">
                  <IndianRupee className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="number"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    placeholder="Enter deposit amount"
                    required
                    min="1"
                    className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white transition-colors"
                  />
                </div>
                {selectedPlanData?.minAmount && parseFloat(amount) > 0 && parseFloat(amount) < selectedPlanData.minAmount && (
                  <p className="text-[10px] text-red-500 mt-1">
                    Minimum for {selectedPlanData.name}: {formatIndianCurrency(selectedPlanData.minAmount)}
                  </p>
                )}
              </div>

              {/* Transaction ID */}
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1.5">Transaction ID / UTR</label>
                <div className="relative">
                  <FileText className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="text"
                    value={transactionId}
                    onChange={(e) => setTransactionId(e.target.value)}
                    placeholder="Enter UTR number from your bank"
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white transition-colors"
                  />
                </div>
                <p className="text-[10px] text-gray-400 mt-1">Found in your bank app's transaction details</p>
              </div>
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting || !amount || !transactionId}
            className="w-full bg-gradient-to-r from-green-500 to-emerald-600 text-white font-semibold py-3.5 rounded-xl shadow-lg disabled:opacity-40 disabled:shadow-none flex items-center justify-center gap-2 transition-all hover:shadow-xl"
          >
            {submitting ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent" />
                Submitting...
              </>
            ) : (
              <>
                Submit Deposit
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        {/* Info */}
        <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
          <div className="flex items-center gap-2 mb-2">
            <Shield className="w-4 h-4 text-gray-500" />
            <h4 className="text-xs font-semibold text-gray-700">Important</h4>
          </div>
          <ul className="text-[11px] text-gray-500 space-y-1.5">
            <li className="flex items-start gap-1.5">
              <span className="text-gray-400 mt-1">•</span>
              Transfer funds to the bank details shown above
            </li>
            <li className="flex items-start gap-1.5">
              <span className="text-gray-400 mt-1">•</span>
              Enter the exact UTR/Transaction ID from your bank
            </li>
            <li className="flex items-start gap-1.5">
              <span className="text-gray-400 mt-1">•</span>
              Verification takes 15-30 minutes during business hours
            </li>
            <li className="flex items-start gap-1.5">
              <span className="text-gray-400 mt-1">•</span>
              You'll be notified once your deposit is verified
            </li>
          </ul>
        </div>
      </div>
    </MobileLayout>
  );
};

export default Deposits;
