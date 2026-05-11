import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import MobileLayout from '../../components/MobileLayout';
import { useAuth } from '../../context/AuthContext';
import api from '../../utils/api';
import {
  Plus,
  MessageSquare,
  Clock,
  CheckCircle,
  XCircle,
  ArrowLeft,
  Send,
  ChevronRight,
  AlertCircle,
  HelpCircle,
  Shield,
  ArrowDownCircle,
  ArrowUpCircle,
  Award,
  MoreHorizontal,
  User,
  Headphones,
} from 'lucide-react';

// ── Status config ────────────────────────────────────────────
const STATUS_CONFIG = {
  open: { label: 'Open', color: '#3b82f6', bg: '#eff6ff', Icon: AlertCircle },
  pending: { label: 'Pending', color: '#f59e0b', bg: '#fffbeb', Icon: Clock },
  resolved: { label: 'Resolved', color: '#22c55e', bg: '#f0fdf4', Icon: CheckCircle },
  closed: { label: 'Closed', color: '#6b7280', bg: '#f9fafb', Icon: XCircle },
};

const CATEGORY_ICONS = {
  KYC: Shield,
  Deposits: ArrowDownCircle,
  Withdrawals: ArrowUpCircle,
  Commissions: Award,
  Rewards: Award,
  Other: HelpCircle,
};

const getStatus = (s) => STATUS_CONFIG[s] || STATUS_CONFIG.open;
const getCategoryIcon = (c) => CATEGORY_ICONS[c] || HelpCircle;

const timeAgo = (d) => {
  if (!d) return '';
  const diff = (Date.now() - new Date(d).getTime()) / 1000;
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
};

const asString = (value, fallback = '') => {
  if (typeof value === 'string') return value;
  if (value === null || value === undefined) return fallback;
  return String(value);
};

const normalizeMessage = (msg = {}) => ({
  ...msg,
  id: msg.id || `${msg.createdAt || msg.created_at || 'msg'}-${msg.sender || 'unknown'}`,
  sender: asString(msg.sender, 'user').toLowerCase(),
  senderName: asString(msg.senderName, 'Support'),
  message: asString(msg.message, ''),
  createdAt: msg.createdAt || msg.created_at || null,
});

const normalizeTicket = (ticket = {}) => {
  const status = asString(ticket.status, 'open').toLowerCase() || 'open';
  const category = asString(ticket.category, 'Other') || 'Other';

  return {
    ...ticket,
    id: ticket.id || ticket._id || null,
    status,
    category,
    title: asString(ticket.title, 'Untitled Ticket'),
    message: asString(ticket.message, ''),
    createdAt: ticket.createdAt || ticket.created_at || null,
    updatedAt: ticket.updatedAt || ticket.updated_at || ticket.createdAt || ticket.created_at || null,
    messages: Array.isArray(ticket.messages) ? ticket.messages.filter(Boolean).map(normalizeMessage) : [],
  };
};

const Support = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [tickets, setTickets] = useState([]);
  const [showCreate, setShowCreate] = useState(false);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [newTicket, setNewTicket] = useState({ category: 'Other', title: '', message: '' });
  const [replyMsg, setReplyMsg] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);

  useEffect(() => { fetchTickets(); }, []);

  const fetchTickets = async () => {
    try {
      const res = await api.get('/support/tickets');
      const data = Array.isArray(res.data)
        ? res.data.filter(Boolean).map(normalizeTicket).filter(t => t.id)
        : [];
      setTickets(data);
    } catch (err) {
      console.error('Failed to fetch tickets:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!newTicket.title || !newTicket.message) return;
    setSending(true);
    try {
      await api.post('/support/tickets', newTicket);
      setShowCreate(false);
      setNewTicket({ category: 'Other', title: '', message: '' });
      fetchTickets();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to create ticket');
    } finally {
      setSending(false);
    }
  };

  const openTicket = async (ticket) => {
    try {
      const res = await api.get(`/support/tickets/${ticket.id}`);
      setSelectedTicket(normalizeTicket(res.data));
    } catch {
      setSelectedTicket(normalizeTicket(ticket));
    }
  };

  const sendReply = async () => {
    if (!replyMsg.trim() || !selectedTicket) return;
    setSending(true);
    try {
      await api.post(`/support/tickets/${selectedTicket.id}/messages`, { message: replyMsg });
      setReplyMsg('');
      // Refresh ticket
      const res = await api.get(`/support/tickets/${selectedTicket.id}`);
      setSelectedTicket(normalizeTicket(res.data));
      fetchTickets();
    } catch (err) {
      alert('Failed to send message');
    } finally {
      setSending(false);
    }
  };

  // ── Conversation View ──────────────────────────────────────
  if (selectedTicket) {
    const ticket = normalizeTicket(selectedTicket);
    const status = getStatus(ticket.status);
    const StatusIcon = status.Icon;
    const messages = ticket.messages || [];

    return (
      <MobileLayout showBottomNav={false}>
        <div className="flex flex-col h-[calc(100vh-64px)]">
          {/* Header */}
          <div className="bg-white border-b px-4 py-3 flex items-center gap-3">
            <button onClick={() => { setSelectedTicket(null); }} className="p-1.5 hover:bg-gray-100 rounded-full">
              <ArrowLeft className="w-5 h-5 text-gray-600" />
            </button>
            <div className="flex-1 min-w-0">
              <h3 className="font-semibold text-sm text-gray-900 truncate">{ticket.title}</h3>
              <div className="flex items-center gap-2 mt-0.5">
                <span
                  className="text-[10px] font-bold px-2 py-0.5 rounded-full"
                  style={{ backgroundColor: status.bg, color: status.color }}
                >
                  {status.label}
                </span>
                <span className="text-[10px] text-gray-400">{ticket.category}</span>
              </div>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto px-4 py-4 space-y-3 bg-gray-50">
            {messages.map((msg, i) => {
              const safeMsg = normalizeMessage(msg);
              const isUser = safeMsg.sender === 'user';
              return (
                <div key={safeMsg.id || i} className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-2.5 ${isUser
                      ? 'bg-[#0A4683] text-white rounded-br-md'
                      : 'bg-white text-gray-900 border border-gray-200 rounded-bl-md'
                      }`}
                  >
                    {!isUser && (
                      <p className="text-[10px] font-semibold text-blue-600 mb-1 flex items-center gap-1">
                        <Headphones className="w-3 h-3" />
                        {safeMsg.senderName}
                      </p>
                    )}
                    <p className="text-sm leading-relaxed">{safeMsg.message}</p>
                    <p className={`text-[10px] mt-1 ${isUser ? 'text-blue-200' : 'text-gray-400'} text-right`}>
                      {timeAgo(safeMsg.createdAt)}
                    </p>
                  </div>
                </div>
              );
            })}
            {messages.length === 0 && (
              <div className="text-center py-8 text-gray-400 text-sm">No messages yet</div>
            )}
          </div>

          {/* Reply Input */}
          {ticket.status !== 'closed' && (
            <div className="bg-white border-t px-4 py-3">
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  value={replyMsg}
                  onChange={e => setReplyMsg(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && sendReply()}
                  placeholder="Type a message..."
                  className="flex-1 bg-gray-100 rounded-full px-4 py-2.5 text-sm border-0 outline-none focus:ring-2 focus:ring-blue-200"
                />
                <button
                  onClick={sendReply}
                  disabled={!replyMsg.trim() || sending}
                  className="bg-[#0A4683] text-white p-2.5 rounded-full disabled:opacity-40 hover:bg-[#083a6e] transition-colors"
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
          {ticket.status === 'closed' && (
            <div className="bg-gray-100 text-center py-3 text-xs text-gray-500 border-t">
              This ticket is closed
            </div>
          )}
        </div>
      </MobileLayout>
    );
  }

  // ── Ticket List View ───────────────────────────────────────
  return (
    <MobileLayout showBottomNav={false}>
      <div className="p-4 space-y-4">
        {/* Header */}
        <div className="flex items-center gap-3">
          <button onClick={() => navigate(-1)} className="p-2 hover:bg-gray-100 rounded-full">
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-gray-900">Support</h1>
            <p className="text-xs text-gray-500">{tickets.length} tickets</p>
          </div>
        </div>

        {/* Create Button */}
        <button
          onClick={() => setShowCreate(!showCreate)}
          className="w-full bg-gradient-to-r from-[#0A4683] to-[#1a6bc4] text-white font-semibold py-3.5 rounded-xl flex items-center justify-center gap-2 shadow-lg hover:shadow-xl transition-all"
        >
          <Plus className="w-5 h-5" />
          {showCreate ? 'Cancel' : 'Create New Ticket'}
        </button>

        {/* Create Form */}
        {showCreate && (
          <form onSubmit={handleCreate} className="bg-white rounded-xl p-5 border border-gray-200 space-y-4 shadow-sm">
            <h3 className="font-semibold text-gray-900">New Ticket</h3>
            <select
              value={newTicket.category}
              onChange={e => setNewTicket({ ...newTicket, category: e.target.value })}
              className="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none"
            >
              {['KYC', 'Deposits', 'Withdrawals', 'Commissions', 'Rewards', 'Other'].map(c => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <input
              type="text"
              placeholder="Subject"
              value={newTicket.title}
              onChange={e => setNewTicket({ ...newTicket, title: e.target.value })}
              required
              className="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none"
            />
            <textarea
              placeholder="Describe your issue..."
              value={newTicket.message}
              onChange={e => setNewTicket({ ...newTicket, message: e.target.value })}
              required rows="4"
              className="w-full px-4 py-2.5 border border-gray-200 rounded-lg text-sm bg-gray-50 focus:ring-2 focus:ring-blue-200 outline-none resize-none"
            />
            <button
              type="submit"
              disabled={sending}
              className="w-full bg-[#0A4683] text-white font-semibold py-3 rounded-lg disabled:opacity-50 hover:bg-[#083a6e] transition-colors"
            >
              {sending ? 'Submitting...' : 'Submit Ticket'}
            </button>
          </form>
        )}

        {/* Tickets */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-3 border-blue-500 border-t-transparent"></div>
          </div>
        ) : tickets.length > 0 ? (
          <div className="space-y-3">
            {tickets.map(ticket => {
              const status = getStatus(ticket.status);
              const StatusIcon = status.Icon;
              const CatIcon = getCategoryIcon(ticket.category);
              return (
                <div
                  key={ticket.id}
                  onClick={() => openTicket(ticket)}
                  className="bg-white rounded-xl p-4 border border-gray-200 cursor-pointer hover:shadow-md transition-all active:scale-[0.99]"
                  style={{ borderLeft: `4px solid ${status.color}` }}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-start gap-3 flex-1 min-w-0">
                      <div className="mt-0.5 p-2 rounded-full shrink-0" style={{ backgroundColor: `${status.color}15` }}>
                        <CatIcon className="w-4 h-4" style={{ color: status.color }} />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h4 className="font-semibold text-sm text-gray-900 truncate">{ticket.title}</h4>
                        <p className="text-xs text-gray-500 mt-0.5 line-clamp-1">{ticket.message}</p>
                        <div className="flex items-center gap-2 mt-2">
                          <span
                            className="text-[10px] font-bold px-2 py-0.5 rounded-full"
                            style={{ backgroundColor: status.bg, color: status.color }}
                          >
                            {status.label}
                          </span>
                          <span className="text-[10px] text-gray-400">{ticket.category}</span>
                          <span className="text-[10px] text-gray-400">{timeAgo(ticket.updatedAt || ticket.createdAt)}</span>
                        </div>
                      </div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-gray-300 mt-1 shrink-0" />
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="text-center py-16 bg-white rounded-xl">
            <div className="w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center mx-auto mb-4">
              <MessageSquare className="w-8 h-8 text-gray-300" />
            </div>
            <p className="text-gray-500 font-medium">No support tickets yet</p>
            <p className="text-gray-400 text-sm mt-1">Create one to get help</p>
          </div>
        )}
      </div>

      <style>{`
        .line-clamp-1 {
          display: -webkit-box;
          -webkit-line-clamp: 1;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }
      `}</style>
    </MobileLayout>
  );
};

export default Support;
