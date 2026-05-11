import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import MobileLayout from "../../components/MobileLayout";
import { useNotifications } from "../../context/NotificationContext";
import {
    Bell,
    ArrowDownCircle,
    ArrowUpCircle,
    Shield,
    UserCheck,
    DollarSign,
    GitBranch,
    Award,
    Users,
    Info,
    X,
    Trash2,
    CheckCheck,
    ChevronRight,
    ArrowLeft,
} from "lucide-react";

// ── Type → icon + color mapping ──────────────────────────────
const NOTIF_STYLE = {
    deposit: { Icon: ArrowDownCircle, color: "#22c55e", bg: "#f0fdf4", border: "#22c55e", label: "Deposit" },
    deposit_status: { Icon: ArrowDownCircle, color: "#22c55e", bg: "#f0fdf4", border: "#22c55e", label: "Deposit" },
    withdrawal: { Icon: ArrowUpCircle, color: "#f59e0b", bg: "#fffbeb", border: "#f59e0b", label: "Withdrawal" },
    withdrawal_status: { Icon: ArrowUpCircle, color: "#f59e0b", bg: "#fffbeb", border: "#f59e0b", label: "Withdrawal" },
    kyc: { Icon: Shield, color: "#3b82f6", bg: "#eff6ff", border: "#3b82f6", label: "KYC" },
    kyc_status: { Icon: Shield, color: "#3b82f6", bg: "#eff6ff", border: "#3b82f6", label: "KYC" },
    beneficiary: { Icon: UserCheck, color: "#8b5cf6", bg: "#f5f3ff", border: "#8b5cf6", label: "Beneficiary" },
    earning: { Icon: DollarSign, color: "#10b981", bg: "#ecfdf5", border: "#10b981", label: "Earning" },
    mlm: { Icon: GitBranch, color: "#6366f1", bg: "#eef2ff", border: "#6366f1", label: "MLM" },
    commission: { Icon: Award, color: "#ec4899", bg: "#fdf2f8", border: "#ec4899", label: "Commission" },
    referral: { Icon: Users, color: "#14b8a6", bg: "#f0fdfa", border: "#14b8a6", label: "Referral" },
    system: { Icon: Info, color: "#64748b", bg: "#f8fafc", border: "#64748b", label: "System" },
};

const getStyle = (type) => NOTIF_STYLE[type] || NOTIF_STYLE.system;

const FILTER_TABS = [
    { key: "all", label: "All" },
    { key: "deposit", label: "Deposit" },
    { key: "withdrawal", label: "Withdrawal" },
    { key: "kyc", label: "KYC" },
    { key: "earning", label: "Earning" },
    { key: "system", label: "Other" },
];

// ── Relative time helper ─────────────────────────────────────
const timeAgo = (dateStr) => {
    if (!dateStr) return "";
    const diff = (Date.now() - new Date(dateStr).getTime()) / 1000;
    if (diff < 60) return "Just now";
    if (diff < 3600) return `${Math.floor(diff / 60)} min ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
    if (diff < 604800) return `${Math.floor(diff / 86400)} days ago`;
    return new Date(dateStr).toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric",
    });
};

const Notifications = () => {
    const navigate = useNavigate();
    const {
        notifications,
        unreadCount,
        markAsRead,
        markAllAsRead,
        deleteNotification,
        clearAll,
    } = useNotifications();
    const [activeFilter, setActiveFilter] = useState("all");

    const filtered =
        activeFilter === "all"
            ? notifications
            : notifications.filter((n) => {
                if (activeFilter === "system") {
                    // "Other" tab catches everything not in the main types
                    return !["deposit", "deposit_status", "withdrawal", "withdrawal_status", "kyc", "kyc_status", "earning"].includes(n.type);
                }
                return n.type?.startsWith(activeFilter);
            });

    const handleClick = (notif) => {
        if (!notif.is_read) markAsRead(notif.id);
        if (notif.link) navigate(notif.link);
    };

    return (
        <MobileLayout showBottomNav={true}>
            <div className="px-4 pt-4 pb-6">
                {/* Header */}
                <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-3">
                        <button
                            onClick={() => navigate(-1)}
                            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                        >
                            <ArrowLeft className="w-5 h-5 text-gray-600" />
                        </button>
                        <div>
                            <h1 className="text-xl font-bold text-gray-900">Notifications</h1>
                            <p className="text-xs text-gray-500">
                                {unreadCount > 0 ? `${unreadCount} unread` : "All caught up"}
                            </p>
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        {unreadCount > 0 && (
                            <button
                                onClick={markAllAsRead}
                                className="text-xs text-blue-600 hover:text-blue-800 flex items-center gap-1 px-3 py-1.5 rounded-full bg-blue-50 hover:bg-blue-100 transition-colors"
                            >
                                <CheckCheck className="w-3.5 h-3.5" />
                                Read all
                            </button>
                        )}
                        {notifications?.length > 0 && (
                            <button
                                onClick={clearAll}
                                className="text-xs text-red-500 hover:text-red-700 flex items-center gap-1 px-3 py-1.5 rounded-full bg-red-50 hover:bg-red-100 transition-colors"
                            >
                                <Trash2 className="w-3.5 h-3.5" />
                                Clear
                            </button>
                        )}
                    </div>
                </div>

                {/* Filter Tabs */}
                <div className="flex gap-2 overflow-x-auto pb-3 mb-2 scrollbar-hide">
                    {FILTER_TABS.map((tab) => (
                        <button
                            key={tab.key}
                            onClick={() => setActiveFilter(tab.key)}
                            className={`px-4 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-all ${activeFilter === tab.key
                                    ? "bg-[#0A4683] text-white shadow-md"
                                    : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                                }`}
                        >
                            {tab.label}
                        </button>
                    ))}
                </div>

                {/* Notification List */}
                <div className="space-y-2">
                    {filtered?.length > 0 ? (
                        filtered.map((n) => {
                            const style = getStyle(n.type);
                            const TypeIcon = style.Icon;
                            return (
                                <div
                                    key={n.id}
                                    onClick={() => handleClick(n)}
                                    className="flex items-start gap-3 p-4 bg-white rounded-xl cursor-pointer hover:shadow-md transition-all"
                                    style={{
                                        borderLeft: `4px solid ${n.is_read ? "#e5e7eb" : style.border}`,
                                        opacity: n.is_read ? 0.75 : 1,
                                    }}
                                >
                                    <div
                                        className="mt-0.5 rounded-full p-2 shrink-0"
                                        style={{ backgroundColor: `${style.color}15` }}
                                    >
                                        <TypeIcon className="w-5 h-5" style={{ color: style.color }} />
                                    </div>
                                    <div className="flex-1 min-w-0">
                                        <div className="flex items-center justify-between gap-2">
                                            <span className="font-semibold text-gray-900 text-sm truncate">
                                                {n.title}
                                            </span>
                                            <button
                                                onClick={(e) => {
                                                    e.stopPropagation();
                                                    deleteNotification(n.id);
                                                }}
                                                className="text-gray-300 hover:text-red-400 transition-colors shrink-0 p-1"
                                            >
                                                <X className="w-4 h-4" />
                                            </button>
                                        </div>
                                        <p className="text-gray-500 text-xs mt-1">{n.body}</p>
                                        <div className="flex items-center justify-between mt-2">
                                            <div className="flex items-center gap-2">
                                                <span
                                                    className="text-[10px] font-semibold px-2 py-0.5 rounded-full"
                                                    style={{
                                                        backgroundColor: `${style.color}15`,
                                                        color: style.color,
                                                    }}
                                                >
                                                    {style.label}
                                                </span>
                                                <span className="text-[11px] text-gray-400">
                                                    {timeAgo(n.created_at)}
                                                </span>
                                            </div>
                                            {n.link && (
                                                <span className="text-[11px] text-blue-500 font-medium flex items-center gap-0.5">
                                                    View <ChevronRight className="w-3 h-3" />
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            );
                        })
                    ) : (
                        <div className="flex flex-col items-center justify-center py-16">
                            <div className="w-20 h-20 rounded-full bg-gray-100 flex items-center justify-center mb-4">
                                <Bell className="w-10 h-10 text-gray-300" />
                            </div>
                            <p className="text-base text-gray-400 font-medium">
                                {activeFilter === "all" ? "No notifications yet" : `No ${activeFilter} notifications`}
                            </p>
                            <p className="text-sm text-gray-300 mt-1">
                                We'll notify you when something arrives
                            </p>
                        </div>
                    )}
                </div>
            </div>

            <style>{`
        .scrollbar-hide::-webkit-scrollbar { display: none; }
        .scrollbar-hide { -ms-overflow-style: none; scrollbar-width: none; }
      `}</style>
        </MobileLayout>
    );
};

export default Notifications;
