import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  TrendingUp,
  Wallet as WalletIcon,
  Users,
  Award,
  BarChart3,
  HeadphonesIcon,
  Settings,
  LogOut,
  Menu,
  X,
  Shield,
  CreditCard,
  DollarSign,
  Bell,
  ArrowDownCircle,
  ArrowUpCircle,
  UserCheck,
  GitBranch,
  Info,
  Trash2,
  CheckCheck,
  ChevronRight,
} from 'lucide-react';
import { useNotifications } from '../context/NotificationContext';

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

const Layout = ({ children }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const {
    unreadCount,
    markAllAsRead,
    markAsRead,
    deleteNotification,
    clearAll,
    notifications,
  } = useNotifications();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);
  const [showNotifs, setShowNotifs] = React.useState(false);

  const handleNotificationClick = (notif) => {
    if (!notif.is_read) markAsRead(notif.id);
    setShowNotifs(false);
    if (notif.link) navigate(notif.link);
  };

  const navigation =
    user?.role === 'admin'
      ? [
        { name: 'Dashboard', href: '/admin', icon: LayoutDashboard },
        { name: 'Partners', href: '/admin/users', icon: Users },
        { name: 'Production Funds', href: '/admin/deposits', icon: TrendingUp },
        { name: 'Earnings Report', href: '/admin/earnings', icon: DollarSign },
        { name: 'KYC Review', href: '/admin/kyc', icon: Shield },
        { name: 'Production Performance', href: '/admin/performance', icon: BarChart3 },
        { name: 'Bank Accounts', href: '/admin/bank-details', icon: CreditCard },
        { name: 'Profit Settlements', href: '/admin/withdrawals', icon: WalletIcon },
        { name: 'Support', href: '/admin/support', icon: HeadphonesIcon },
        { name: 'Partner Network Settings', href: '/admin/mlm-settings', icon: Users },
        { name: 'System Settings', href: '/admin/settings', icon: Settings },
        { name: 'Audit Logs', href: '/admin/audit-logs', icon: Settings },
      ]
      : [
        { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
        { name: 'Production Plans', href: '/plans', icon: TrendingUp },
        { name: 'Earnings', href: '/wallet', icon: WalletIcon },
        { name: 'Production Performance', href: '/arbitrage', icon: BarChart3 },
        { name: 'KYC Verification', href: '/kyc', icon: Shield },
        { name: 'Start Production Cycle', href: '/deposits', icon: TrendingUp },
      ];

  const isActive = (path) => location.pathname === path;

  const handleLogout = () => {
    if (window.confirm('Are you sure you want to logout?')) {
      logout();
    }
  };

  return (
    <div className="min-h-screen bg-surface">
      {/* Top Bar */}
      <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex justify-between h-16 items-center">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="lg:hidden p-2 rounded-md text-gray-600 hover:bg-gray-100"
              >
                {mobileMenuOpen ? <X /> : <Menu />}
              </button>

              <img
                src="/logo.png"
                alt="Tikhat Partner"
                className="h-10 object-contain"
              />
              <span className="font-semibold text-[#0A4683] hidden sm:block">
                Tikhat Partner
              </span>
            </div>

            <div className="flex items-center gap-4">
              {user?.kycStatus !== 'Approved' && (
                <div className="hidden md:flex items-center gap-2 bg-warning-light border border-warning px-3 py-1 rounded-md">
                  <Shield className="w-4 h-4 text-warning" />
                  <span className="text-sm font-medium text-warning-dark">
                    KYC {user?.kycStatus}
                  </span>
                </div>
              )}

              <div className="text-right hidden sm:block">
                <p className="text-sm font-semibold">{user?.name}</p>
                <p className="text-xs text-gray-500">{user?.email}</p>
              </div>

              {/* ── Notification Bell ── */}
              <div className="relative">
                <button
                  onClick={() => setShowNotifs(!showNotifs)}
                  className="p-2 hover:bg-gray-100 rounded-full relative transition-colors"
                  title="Notifications"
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
                    <div
                      className="fixed inset-0 z-40"
                      onClick={() => setShowNotifs(false)}
                    />
                    <div
                      className="absolute right-0 mt-2 w-96 bg-white rounded-xl shadow-2xl border border-gray-100 z-50 overflow-hidden"
                      style={{ animation: "slideDown 0.2s ease-out" }}
                    >
                      {/* Header */}
                      <div className="flex justify-between items-center px-4 py-3 bg-gradient-to-r from-[#0A4683] to-[#1a6bc4]">
                        <h3 className="font-semibold text-white text-sm">Notifications</h3>
                        <div className="flex items-center gap-3">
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
                      <div className="max-h-[400px] overflow-y-auto">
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
                onClick={handleLogout}
                className="p-2 rounded-md text-gray-600 hover:text-error hover:bg-error-light"
                title="Logout"
              >
                <LogOut />
              </button>
            </div>
          </div>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="lg:hidden border-t bg-white">
            <div className="px-2 py-3 space-y-1">
              {navigation.map((item) => {
                const Icon = item.icon;
                return (
                  <Link
                    key={item.name}
                    to={item.href}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium ${isActive(item.href)
                      ? 'bg-primary-light text-primary'
                      : 'text-gray-600 hover:bg-gray-100'
                      }`}
                  >
                    <Icon className="w-5 h-5" />
                    {item.name}
                  </Link>
                );
              })}
            </div>
          </div>
        )}
      </nav>

      <div className="flex">
        {/* Sidebar */}
        <aside className="hidden lg:flex lg:flex-col lg:w-64 lg:fixed lg:pt-16 bg-white border-r">
          <nav className="flex-1 px-4 py-6 space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium ${isActive(item.href)
                    ? 'bg-primary-light text-primary'
                    : 'text-gray-600 hover:bg-gray-100'
                    }`}
                >
                  <Icon className="w-5 h-5" />
                  {item.name}
                </Link>
              );
            })}
          </nav>
        </aside>

        {/* Content */}
        <main className="flex-1 lg:ml-64">
          <div className="max-w-7xl mx-auto px-4 py-8">
            {children}
          </div>
        </main>
      </div>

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

export default Layout;
