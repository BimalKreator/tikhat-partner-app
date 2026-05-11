import React, { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import MobileLayout from "../../components/MobileLayout";
import { useAuth } from "../../context/AuthContext";
import api from "../../utils/api";
import {
  Upload,
  CheckCircle,
  XCircle,
  Clock,
  Camera,
  ArrowLeft,
  ArrowRight,
  Shield,
  CreditCard,
  User,
  FileText,
  Image,
  X,
  AlertCircle,
  Loader2,
} from "lucide-react";

const requiredDocKeys = ["aadhaar_front", "aadhaar_back", "pan_card", "selfie"];

const DOC_CONFIG = {
  aadhaar_front: {
    label: "Aadhaar Front",
    desc: "Clear photo of Aadhaar card front side",
    Icon: CreditCard,
    color: "#3b82f6",
  },
  aadhaar_back: {
    label: "Aadhaar Back",
    desc: "Clear photo of Aadhaar card back side",
    Icon: CreditCard,
    color: "#3b82f6",
  },
  pan_card: {
    label: "PAN Card",
    desc: "Clear photo of your PAN card",
    Icon: FileText,
    color: "#8b5cf6",
  },
  selfie: {
    label: "Live Selfie",
    desc: "Take a selfie holding your Aadhaar card",
    Icon: Camera,
    color: "#f59e0b",
  },
};

const STATUS_UI = {
  Approved: {
    color: "#22c55e",
    bg: "#f0fdf4",
    border: "#bbf7d0",
    Icon: CheckCircle,
    label: "KYC Approved",
    desc: "Your identity has been verified. You have full access to all features.",
  },
  Pending: {
    color: "#f59e0b",
    bg: "#fffbeb",
    border: "#fde68a",
    Icon: Clock,
    label: "Verification Pending",
    desc: "Our team is reviewing your documents. This usually takes 24-48 hours.",
  },
  Rejected: {
    color: "#ef4444",
    bg: "#fef2f2",
    border: "#fecaca",
    Icon: XCircle,
    label: "KYC Rejected",
    desc: "Your submission was not accepted. Please review the remarks and resubmit.",
  },
};

const MAX_BYTES = 10 * 1024 * 1024;

const KYC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [kycStatus, setKycStatus] = useState(null);
  const [step, setStep] = useState(1); // 1: ID details, 2: Documents, 3: Review
  const [formData, setFormData] = useState({ aadhaarNumber: "", panNumber: "" });
  const [files, setFiles] = useState({ aadhaar_front: null, aadhaar_back: null, pan_card: null, selfie: null });
  const [previews, setPreviews] = useState({});
  const [progress, setProgress] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const objectUrlsRef = useRef(new Set());

  useEffect(() => {
    fetchKYCStatus();
    return () => {
      objectUrlsRef.current.forEach((url) => URL.revokeObjectURL(url));
      objectUrlsRef.current.clear();
    };
  }, []);

  const fetchKYCStatus = async () => {
    try {
      const res = await api.get("/kyc/status");
      setKycStatus(res.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleFilePicked = (key, file) => {
    setError(null);
    if (!file) return;
    if (file.size > MAX_BYTES) {
      setError("File too large (max 10MB)");
      return;
    }
    setFiles((p) => ({ ...p, [key]: file }));
    if (previews[key]) {
      URL.revokeObjectURL(previews[key]);
      objectUrlsRef.current.delete(previews[key]);
    }
    const url = URL.createObjectURL(file);
    objectUrlsRef.current.add(url);
    setPreviews((p) => ({ ...p, [key]: url }));
  };

  const removeFile = (key) => {
    if (previews[key]) {
      URL.revokeObjectURL(previews[key]);
      objectUrlsRef.current.delete(previews[key]);
    }
    setFiles((p) => ({ ...p, [key]: null }));
    setPreviews((p) => { const c = { ...p }; delete c[key]; return c; });
  };

  const requestPresign = async () => {
    const payload = {
      files: requiredDocKeys.map((key) => ({ name: key, filename: files[key].name })),
    };
    const res = await api.post("/kyc/presign", payload);
    return res.data.uploads;
  };

  const uploadFileToPresignedUrl = (putUrl, file, key, contentType) => {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("PUT", putUrl, true);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
          setProgress((p) => ({ ...p, [key]: Math.round((e.loaded / e.total) * 100) }));
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          setProgress((p) => ({ ...p, [key]: 100 }));
          resolve();
        } else {
          reject(new Error(`Upload failed ${xhr.status}`));
        }
      };
      xhr.onerror = () => reject(new Error("Network error"));
      xhr.setRequestHeader("Content-Type", contentType || file.type || "image/jpeg");
      xhr.send(file);
    });
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setError(null);
    try {
      const aadhaarRE = /^\d{12}$/;
      const panRE = /^[A-Z]{5}[0-9]{4}[A-Z]$/;
      if (!aadhaarRE.test(formData.aadhaarNumber)) throw new Error("Invalid Aadhaar number (12 digits required)");
      if (!panRE.test(formData.panNumber.toUpperCase())) throw new Error("Invalid PAN number");

      const presigned = await requestPresign();
      await Promise.all(
        presigned.map((info, idx) =>
          uploadFileToPresignedUrl(info.put_url, files[requiredDocKeys[idx]], requiredDocKeys[idx], info.content_type)
        )
      );

      const urls = {};
      presigned.forEach((u, i) => { urls[requiredDocKeys[i]] = u.public_url; });

      await api.post("/kyc/submit", {
        aadhaarNumber: formData.aadhaarNumber,
        panNumber: formData.panNumber.toUpperCase(),
        documents: urls,
      });

      fetchKYCStatus();
      setStep(1);
    } catch (err) {
      console.error(err);
      setError(err?.response?.data?.detail || err.message || "KYC submission failed");
    } finally {
      setSubmitting(false);
    }
  };

  // Validation
  const step1Valid = formData.aadhaarNumber.length === 12 && formData.panNumber.length === 10;
  const step2Valid = requiredDocKeys.every((k) => files[k] !== null);
  const allDocsUploaded = requiredDocKeys.filter((k) => files[k]).length;

  // ── Loading ────────────────────────────────────────────────
  if (loading) {
    return (
      <MobileLayout showBottomNav={false}>
        <div className="flex justify-center items-center h-full">
          <div className="animate-spin h-10 w-10 border-4 border-blue-500 border-t-transparent rounded-full" />
        </div>
      </MobileLayout>
    );
  }

  // ── Already Submitted (status view) ────────────────────────
  if (kycStatus?.status && kycStatus.status !== "Not Submitted") {
    const ui = STATUS_UI[kycStatus.status] || STATUS_UI.Pending;
    const StatusIcon = ui.Icon;

    return (
      <MobileLayout showBottomNav={false}>
        <div className="p-4 space-y-4">
          <div className="flex items-center gap-3">
            <button onClick={() => navigate(-1)} className="p-2 hover:bg-gray-100 rounded-full">
              <ArrowLeft className="w-5 h-5 text-gray-600" />
            </button>
            <h1 className="text-xl font-bold text-gray-900">KYC Verification</h1>
          </div>

          <div
            className="rounded-2xl p-6 text-center"
            style={{ backgroundColor: ui.bg, border: `1px solid ${ui.border}` }}
          >
            <div
              className="w-20 h-20 rounded-full mx-auto mb-4 flex items-center justify-center"
              style={{ backgroundColor: `${ui.color}15` }}
            >
              <StatusIcon className="w-10 h-10" style={{ color: ui.color }} />
            </div>
            <h2 className="text-lg font-bold" style={{ color: ui.color }}>{ui.label}</h2>
            <p className="text-sm text-gray-600 mt-2">{ui.desc}</p>
            {kycStatus.remarks && (
              <div className="mt-4 bg-white rounded-lg p-3 text-left">
                <p className="text-xs font-semibold text-gray-500 mb-1">Admin Remarks</p>
                <p className="text-sm text-gray-700">{kycStatus.remarks}</p>
              </div>
            )}
          </div>

          {kycStatus.status === "Rejected" && (
            <button
              onClick={() => { setKycStatus({ status: "Not Submitted" }); setStep(1); }}
              className="w-full bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white font-semibold py-3.5 rounded-xl shadow-lg"
            >
              Resubmit KYC
            </button>
          )}

          {/* Info cards */}
          <div className="space-y-3">
            <div className="bg-white rounded-xl p-4 border border-gray-200">
              <div className="flex items-center gap-2 mb-2">
                <Shield className="w-4 h-4 text-blue-500" />
                <span className="text-sm font-semibold text-gray-900">Why KYC?</span>
              </div>
              <p className="text-xs text-gray-500 leading-relaxed">
                KYC verification ensures the security of your account and compliance with financial regulations.
                It enables deposits, withdrawals, and commission payouts.
              </p>
            </div>
          </div>
        </div>
      </MobileLayout>
    );
  }

  // ── Stepper + Form ─────────────────────────────────────────
  const steps = [
    { num: 1, label: "Identity" },
    { num: 2, label: "Documents" },
    { num: 3, label: "Review" },
  ];

  return (
    <MobileLayout showBottomNav={false}>
      <div className="p-4 space-y-5">
        {/* Header */}
        <div className="flex items-center gap-3">
          <button onClick={() => navigate(-1)} className="p-2 hover:bg-gray-100 rounded-full">
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-gray-900">KYC Verification</h1>
            <p className="text-xs text-gray-500">Complete verification to unlock all features</p>
          </div>
        </div>

        {/* Step Progress */}
        <div className="flex items-center justify-between px-2">
          {steps.map((s, i) => (
            <React.Fragment key={s.num}>
              <div className="flex flex-col items-center">
                <div
                  className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold transition-all ${step > s.num
                      ? "bg-green-500 text-white"
                      : step === s.num
                        ? "bg-[#0A4683] text-white shadow-lg"
                        : "bg-gray-200 text-gray-500"
                    }`}
                >
                  {step > s.num ? <CheckCircle className="w-5 h-5" /> : s.num}
                </div>
                <span className={`text-[10px] mt-1.5 font-medium ${step >= s.num ? "text-gray-900" : "text-gray-400"
                  }`}>{s.label}</span>
              </div>
              {i < steps.length - 1 && (
                <div className={`flex-1 h-0.5 mx-2 mt-[-12px] rounded-full ${step > s.num ? "bg-green-500" : "bg-gray-200"
                  }`} />
              )}
            </React.Fragment>
          ))}
        </div>

        {/* Error */}
        {error && (
          <div className="flex items-start gap-2 bg-red-50 border border-red-200 rounded-xl p-3">
            <AlertCircle className="w-4 h-4 text-red-500 mt-0.5 shrink-0" />
            <p className="text-sm text-red-700">{error}</p>
            <button onClick={() => setError(null)} className="ml-auto shrink-0">
              <X className="w-4 h-4 text-red-400" />
            </button>
          </div>
        )}

        {/* ── Step 1: Identity ─────────────────────────────── */}
        {step === 1 && (
          <div className="space-y-4">
            <div className="bg-white rounded-xl p-5 border border-gray-200 shadow-sm">
              <h3 className="font-semibold text-gray-900 mb-1">Identity Details</h3>
              <p className="text-xs text-gray-500 mb-5">Enter your government-issued ID numbers</p>

              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">
                    Aadhaar Number
                  </label>
                  <div className="relative">
                    <CreditCard className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                      type="text"
                      value={formData.aadhaarNumber}
                      onChange={(e) => {
                        const v = e.target.value.replace(/\D/g, "").slice(0, 12);
                        setFormData({ ...formData, aadhaarNumber: v });
                      }}
                      placeholder="XXXX XXXX XXXX"
                      maxLength={12}
                      className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white transition-colors"
                    />
                    {formData.aadhaarNumber.length === 12 && (
                      <CheckCircle className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-green-500" />
                    )}
                  </div>
                  <p className="text-[10px] text-gray-400 mt-1">12-digit Aadhaar number</p>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">
                    PAN Number
                  </label>
                  <div className="relative">
                    <FileText className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                      type="text"
                      value={formData.panNumber}
                      onChange={(e) => {
                        const v = e.target.value.toUpperCase().slice(0, 10);
                        setFormData({ ...formData, panNumber: v });
                      }}
                      placeholder="ABCDE1234F"
                      maxLength={10}
                      className="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none focus:bg-white transition-colors"
                    />
                    {/^[A-Z]{5}[0-9]{4}[A-Z]$/.test(formData.panNumber) && (
                      <CheckCircle className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-green-500" />
                    )}
                  </div>
                  <p className="text-[10px] text-gray-400 mt-1">Format: ABCDE1234F</p>
                </div>
              </div>
            </div>

            <button
              onClick={() => { setError(null); setStep(2); }}
              disabled={!step1Valid}
              className="w-full bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white font-semibold py-3.5 rounded-xl shadow-lg disabled:opacity-40 disabled:shadow-none flex items-center justify-center gap-2 transition-all"
            >
              Continue to Documents
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* ── Step 2: Documents ────────────────────────────── */}
        {step === 2 && (
          <div className="space-y-4">
            <div className="bg-white rounded-xl p-4 border border-gray-200 shadow-sm">
              <h3 className="font-semibold text-gray-900 mb-1">Upload Documents</h3>
              <p className="text-xs text-gray-500 mb-4">
                {allDocsUploaded}/{requiredDocKeys.length} documents attached
              </p>

              <div className="space-y-3">
                {requiredDocKeys.map((key) => {
                  const cfg = DOC_CONFIG[key];
                  const DocIcon = cfg.Icon;
                  const hasFile = !!files[key];
                  const uploadPct = progress[key] || 0;

                  return (
                    <div
                      key={key}
                      className={`rounded-xl border-2 border-dashed p-4 transition-all ${hasFile ? "border-green-300 bg-green-50/50" : "border-gray-200 bg-gray-50"
                        }`}
                    >
                      <div className="flex items-center gap-3">
                        <div
                          className="w-10 h-10 rounded-full flex items-center justify-center shrink-0"
                          style={{ backgroundColor: `${cfg.color}15` }}
                        >
                          {hasFile ? (
                            <CheckCircle className="w-5 h-5 text-green-500" />
                          ) : (
                            <DocIcon className="w-5 h-5" style={{ color: cfg.color }} />
                          )}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-semibold text-gray-900">{cfg.label}</p>
                          <p className="text-[10px] text-gray-500">
                            {hasFile ? files[key].name : cfg.desc}
                          </p>
                        </div>
                        {hasFile ? (
                          <button
                            onClick={() => removeFile(key)}
                            className="p-1.5 hover:bg-red-100 rounded-full"
                          >
                            <X className="w-4 h-4 text-red-400" />
                          </button>
                        ) : (
                          <label className="cursor-pointer">
                            <input
                              type="file"
                              accept="image/*"
                              className="hidden"
                              onChange={(e) => handleFilePicked(key, e.target.files?.[0])}
                            />
                            <div className="bg-[#0A4683] text-white text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-[#083a6e] transition-colors flex items-center gap-1">
                              <Upload className="w-3 h-3" />
                              Upload
                            </div>
                          </label>
                        )}
                      </div>

                      {/* Preview */}
                      {previews[key] && (
                        <div className="mt-3 rounded-lg overflow-hidden border border-gray-200">
                          <img src={previews[key]} alt={cfg.label} className="w-full max-h-40 object-cover" />
                        </div>
                      )}

                      {/* Upload progress */}
                      {submitting && uploadPct > 0 && uploadPct < 100 && (
                        <div className="mt-2 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-blue-500 rounded-full transition-all"
                            style={{ width: `${uploadPct}%` }}
                          />
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setStep(1)}
                className="flex-1 bg-gray-100 text-gray-700 font-semibold py-3 rounded-xl hover:bg-gray-200 transition-colors flex items-center justify-center gap-1"
              >
                <ArrowLeft className="w-4 h-4" /> Back
              </button>
              <button
                onClick={() => { setError(null); setStep(3); }}
                disabled={!step2Valid}
                className="flex-1 bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white font-semibold py-3 rounded-xl shadow-lg disabled:opacity-40 disabled:shadow-none flex items-center justify-center gap-1 transition-all"
              >
                Review <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* ── Step 3: Review & Submit ─────────────────────── */}
        {step === 3 && (
          <div className="space-y-4">
            <div className="bg-white rounded-xl p-5 border border-gray-200 shadow-sm">
              <h3 className="font-semibold text-gray-900 mb-4">Review Your Submission</h3>

              {/* ID Details */}
              <div className="space-y-3 mb-5">
                <div className="flex items-center justify-between py-2 border-b border-gray-100">
                  <span className="text-xs text-gray-500">Aadhaar Number</span>
                  <span className="text-sm font-mono font-semibold text-gray-900">
                    {formData.aadhaarNumber.replace(/(\d{4})/g, "$1 ").trim()}
                  </span>
                </div>
                <div className="flex items-center justify-between py-2 border-b border-gray-100">
                  <span className="text-xs text-gray-500">PAN Number</span>
                  <span className="text-sm font-mono font-semibold text-gray-900">{formData.panNumber}</span>
                </div>
              </div>

              {/* Document thumbnails */}
              <p className="text-xs font-semibold text-gray-700 mb-3">Documents ({requiredDocKeys.length})</p>
              <div className="grid grid-cols-2 gap-3">
                {requiredDocKeys.map((key) => {
                  const cfg = DOC_CONFIG[key];
                  return (
                    <div key={key} className="rounded-lg border border-gray-200 overflow-hidden">
                      {previews[key] ? (
                        <img src={previews[key]} alt={cfg.label} className="w-full h-24 object-cover" />
                      ) : (
                        <div className="w-full h-24 bg-gray-100 flex items-center justify-center">
                          <Image className="w-6 h-6 text-gray-300" />
                        </div>
                      )}
                      <div className="px-2 py-1.5 bg-white">
                        <p className="text-[10px] font-semibold text-gray-700 truncate">{cfg.label}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Consent */}
            <div className="bg-blue-50 rounded-xl p-4 border border-blue-200">
              <div className="flex items-start gap-2">
                <Shield className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
                <p className="text-xs text-blue-700 leading-relaxed">
                  By submitting, I confirm that all information provided is accurate and I authorize
                  Tikhat Foods to verify my identity using these documents.
                </p>
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setStep(2)}
                className="flex-1 bg-gray-100 text-gray-700 font-semibold py-3 rounded-xl hover:bg-gray-200 transition-colors flex items-center justify-center gap-1"
              >
                <ArrowLeft className="w-4 h-4" /> Back
              </button>
              <button
                onClick={handleSubmit}
                disabled={submitting}
                className="flex-1 bg-gradient-to-r from-green-500 to-emerald-600 text-white font-semibold py-3 rounded-xl shadow-lg disabled:opacity-60 flex items-center justify-center gap-2 transition-all"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> Submitting...
                  </>
                ) : (
                  <>
                    <CheckCircle className="w-4 h-4" /> Submit KYC
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </div>
    </MobileLayout>
  );
};

export default KYC;
