import React, { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  Home,
  TrendingUp,
  Users,
  Wallet as WalletIcon,
  User,
  LogOut,
  Bell,
  ArrowDownCircle,
  ArrowUpCircle,
  Shield,
  UserCheck,
  DollarSign,
  GitBranch,
  Award,
  Info,
  X,
  Trash2,
  Check,
  CheckCheck,
  ChevronRight,
} from "lucide-react";
import { useNotifications } from "../context/NotificationContext";

// ── Type → icon + color mapping ──────────────────────────────
const NOTIF_STYLE = {
  deposit: { Icon: ArrowDownCircle, color: "#22c55e", bg: "#f0fdf4", border: "#22c55e" },
  deposit_status: { Icon: ArrowDownCircle, color: "#22c55e", bg: "#f0fdf4", border: "#22c55e" },
  withdrawal: { Icon: ArrowUpCircle, color: "#f59e0b", bg: "#fffbeb", border: "#f59e0b" },
  withdrawal_status: { Icon: ArrowUpCircle, color: "#f59e0b", bg: "#fffbeb", border: "#f59e0b" },
  kyc: { Icon: Shield, color: "#3b82f6", bg: "#eff6ff", border: "#3b82f6" },
  kyc_status: { Icon: Shield, color: "#3b82f6", bg: "#eff6ff", border: "#3b82f6" },
  beneficiary: { Icon: UserCheck, color: "#8b5cf6", bg: "#f5f3ff", border: "#8b5cf6" },
  earning: { Icon: DollarSign, color: "#10b981", bg: "#ecfdf5", border: "#10b981" },
  mlm: { Icon: GitBranch, color: "#6366f1", bg: "#eef2ff", border: "#6366f1" },
  commission: { Icon: Award, color: "#ec4899", bg: "#fdf2f8", border: "#ec4899" },
  referral: { Icon: Users, color: "#14b8a6", bg: "#f0fdfa", border: "#14b8a6" },
  system: { Icon: Info, color: "#64748b", bg: "#f8fafc", border: "#64748b" },
};

const getStyle = (type) => NOTIF_STYLE[type] || NOTIF_STYLE.system;

// ── Relative time helper ─────────────────────────────────────
const timeAgo = (dateStr) => {
  if (!dateStr) return "";
  const diff = (Date.now() - new Date(dateStr).getTime()) / 1000;
  if (diff < 60) return "Just now";
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(dateStr).toLocaleDateString("en-IN", { day: "numeric", month: "short" });
};

const MobileLayout = ({ children, showBottomNav = true }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const {
    unreadCount,
    markAllAsRead,
    markAsRead,
    deleteNotification,
    clearAll,
    notifications,
  } = useNotifications();
  const [showNotifs, setShowNotifs] = useState(false);

  const bottomNavItems = [
    { path: "/home", icon: Home, label: "Home" },
    { path: "/trading", icon: TrendingUp, label: "Sales" },
    { path: "/network", icon: Users, label: "Network" },
    { path: "/funds", icon: WalletIcon, label: "Fund" },
    { path: "/profile", icon: User, label: "Profile" },
  ];

  const isActive = (path) => location.pathname === path;

  const handleNotificationClick = (notif) => {
    if (!notif.is_read) markAsRead(notif.id);
    setShowNotifs(false);
    if (notif.link) navigate(notif.link);
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Top Header */}
      <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between sticky top-0 z-50">
        <div className="flex items-center gap-2">
          <img
            src="/logo.png"
            alt="Tikhat Partner"
            className="h-12 object-contain"
          />
          <span className="text-lg font-semibold text-[#0A4683]">
            Tikhat Partner
          </span>
        </div>

        <div className="flex items-center gap-4">
          <div className="relative">
            <button
              onClick={() => setShowNotifs(!showNotifs)}
              className="p-2 hover:bg-gray-100 rounded-full relative transition-colors"
            >
              <Bell className="w-6 h-6 text-gray-700" />
              {unreadCount > 0 && (
                <span className="absolute top-0.5 right-0.5 bg-red-500 text-white text-[10px] min-w-[18px] h-[18px] flex items-center justify-center rounded-full font-bold px-1 animate-pulse">
                  {unreadCount > 99 ? "99+" : unreadCount}
                </span>
              )}
            </button>

            {/* ── Notification Dropdown ── */}
            {showNotifs && (
              <>
                {/* Backdrop */}
                <div
                  className="fixed inset-0 z-40"
                  onClick={() => setShowNotifs(false)}
                />
                <div
                  className="absolute right-0 mt-2 w-80 bg-white rounded-xl shadow-2xl border border-gray-100 z-50 overflow-hidden"
                  style={{ animation: "slideDown 0.2s ease-out" }}
                >
                  {/* Header */}
                  <div className="flex justify-between items-center px-4 py-3 bg-gradient-to-r from-[#0A4683] to-[#1a6bc4]">
                    <h3 className="font-semibold text-white text-sm">Notifications</h3>
                    <div className="flex items-center gap-2">
                      {unreadCount > 0 && (
                        <button
                          onClick={markAllAsRead}
                          className="text-[11px] text-blue-200 hover:text-white transition-colors flex items-center gap-1"
                          title="Mark all read"
                        >
                          <CheckCheck className="w-3.5 h-3.5" />
                          Read all
                        </button>
                      )}
                      {notifications?.length > 0 && (
                        <button
                          onClick={clearAll}
                          className="text-[11px] text-blue-200 hover:text-white transition-colors flex items-center gap-1"
                          title="Clear all"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                          Clear
                        </button>
                      )}
                    </div>
                  </div>

                  {/* List */}
                  <div className="max-h-[360px] overflow-y-auto">
                    {notifications?.length > 0 ? (
                      notifications.slice(0, 20).map((n) => {
                        const style = getStyle(n.type);
                        const TypeIcon = style.Icon;
                        return (
                          <div
                            key={n.id}
                            onClick={() => handleNotificationClick(n)}
                            className="flex items-start gap-3 px-4 py-3 border-b border-gray-50 cursor-pointer hover:bg-gray-50 transition-all"
                            style={{
                              borderLeft: `3px solid ${n.is_read ? "transparent" : style.border}`,
                              backgroundColor: n.is_read ? "transparent" : style.bg,
                            }}
                          >
                            <div
                              className="mt-0.5 rounded-full p-1.5 shrink-0"
                              style={{ backgroundColor: `${style.color}15` }}
                            >
                              <TypeIcon className="w-4 h-4" style={{ color: style.color }} />
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between gap-2">
                                <span className="font-semibold text-gray-900 text-[13px] truncate">
                                  {n.title}
                                </span>
                                <button
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    deleteNotification(n.id);
                                  }}
                                  className="text-gray-300 hover:text-red-400 transition-colors shrink-0"
                                >
                                  <X className="w-3.5 h-3.5" />
                                </button>
                              </div>
                              <p className="text-gray-500 text-xs mt-0.5 line-clamp-2">{n.body}</p>
                              <div className="flex items-center justify-between mt-1.5">
                                <span className="text-[10px] text-gray-400">
                                  {timeAgo(n.created_at)}
                                </span>
                                {n.link && (
                                  <span className="text-[10px] text-blue-500 font-medium flex items-center gap-0.5">
                                    View <ChevronRight className="w-3 h-3" />
                                  </span>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })
                    ) : (
                      <div className="flex flex-col items-center justify-center py-10 px-4">
                        <div className="w-14 h-14 rounded-full bg-gray-100 flex items-center justify-center mb-3">
                          <Bell className="w-7 h-7 text-gray-300" />
                        </div>
                        <p className="text-sm text-gray-400 font-medium">No notifications yet</p>
                        <p className="text-xs text-gray-300 mt-1">We'll notify you when something arrives</p>
                      </div>
                    )}
                  </div>

                  {/* Footer */}
                  {notifications?.length > 0 && (
                    <div
                      onClick={() => {
                        setShowNotifs(false);
                        navigate("/notifications");
                      }}
                      className="text-center py-2.5 text-xs font-semibold text-[#0A4683] hover:bg-blue-50 cursor-pointer border-t transition-colors"
                    >
                      See All Notifications
                    </div>
                  )}
                </div>
              </>
            )}
          </div>
          <button
            onClick={() => {
              if (window.confirm("Logout?")) {
                localStorage.clear();
                window.location.href = "/login";
              }
            }}
            className="p-2 hover:bg-gray-100 rounded-full"
          >
            <LogOut className="w-6 h-6 text-gray-700" />
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto pb-20">
        {children}
      </main>

      {/* Bottom Navigation */}
      {showBottomNav && (
        <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-2 py-2 z-50">
          <div className="flex justify-around items-center max-w-screen-sm mx-auto">
            {bottomNavItems.map((item) => {
              const Icon = item.icon;
              const active = isActive(item.path);

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex flex-col items-center gap-1 px-4 py-2 rounded-lg transition-colors ${active
                    ? "text-primary bg-primary-light"
                    : "text-gray-600 hover:text-gray-900"
                    }`}
                >
                  <Icon className="w-6 h-6" />
                  <span className="text-xs font-medium">
                    {item.label}
                  </span>
                </Link>
              );
            })}
          </div>
        </nav>
      )}

      <style>{`
        @keyframes slideDown {
          from { opacity: 0; transform: translateY(-8px); }
          to   { opacity: 1; transform: translateY(0); }
        }
        .line-clamp-2 {
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }
      `}</style>
    </div>
  );
};

export default MobileLayout;
