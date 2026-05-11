import React, { useState, useEffect, useRef } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import {
  MessageSquare,
  Clock,
  CheckCircle,
  XCircle,
  Send,
  AlertCircle,
  User,
  Headphones,
  Search,
  Filter,
  ChevronDown,
} from 'lucide-react';

// ── Status config ────────────────────────────────────────────
const STATUS_CONFIG = {
  open: { label: 'Open', color: '#3b82f6', bg: '#eff6ff', Icon: AlertCircle },
  pending: { label: 'Pending', color: '#f59e0b', bg: '#fffbeb', Icon: Clock },
  resolved: { label: 'Resolved', color: '#22c55e', bg: '#f0fdf4', Icon: CheckCircle },
  closed: { label: 'Closed', color: '#6b7280', bg: '#f9fafb', Icon: XCircle },
};

const getStatus = (s) => STATUS_CONFIG[s] || STATUS_CONFIG.open;

const timeAgo = (d) => {
  if (!d) return '';
  const diff = (Date.now() - new Date(d).getTime()) / 1000;
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
};

const AdminSupport = () => {
  const [tickets, setTickets] = useState([]);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState(null);
  const [reply, setReply] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => { fetchTickets(); }, [filter]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [selected?.messages]);

  const fetchTickets = async () => {
    try {
      const params = filter !== 'all' ? { status: filter } : {};
      const res = await api.get('/admin/support/tickets', { params });
      setTickets(res.data);
    } catch (err) {
      console.error('Failed to fetch:', err);
    } finally {
      setLoading(false);
    }
  };

  const selectTicket = async (ticket) => {
    try {
      const res = await api.get(`/admin/support/tickets/${ticket.id}`);
      setSelected(res.data);
    } catch {
      setSelected(ticket);
    }
  };

  const sendReply = async () => {
    if (!reply.trim() || !selected) return;
    setSending(true);
    try {
      await api.post(`/admin/support/tickets/${selected.id}/reply`, { message: reply });
      setReply('');
      const res = await api.get(`/admin/support/tickets/${selected.id}`);
      setSelected(res.data);
      fetchTickets();
    } catch (err) {
      alert('Failed to send reply');
    } finally {
      setSending(false);
    }
  };

  const updateStatus = async (ticketId, status) => {
    try {
      await api.post(`/admin/support/tickets/${ticketId}/status`, null, { params: { status } });
      fetchTickets();
      if (selected?.id === ticketId) {
        const res = await api.get(`/admin/support/tickets/${ticketId}`);
        setSelected(res.data);
      }
    } catch (err) {
      alert('Failed to update status');
    }
  };

  const filteredTickets = tickets.filter(t =>
    !search || t.title?.toLowerCase().includes(search.toLowerCase()) ||
    t.userName?.toLowerCase().includes(search.toLowerCase()) ||
    t.userEmail?.toLowerCase().includes(search.toLowerCase())
  );

  const statusCounts = {
    all: tickets.length,
    open: tickets.filter(t => (t.status || 'open') === 'open').length,
    pending: tickets.filter(t => t.status === 'pending').length,
    resolved: tickets.filter(t => t.status === 'resolved').length,
    closed: tickets.filter(t => t.status === 'closed').length,
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Support Tickets</h1>
            <p className="text-sm text-gray-500 mt-1">{tickets.length} total tickets</p>
          </div>
        </div>

        {/* Filter + Search */}
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex gap-2 overflow-x-auto pb-1">
            {['all', 'open', 'pending', 'resolved', 'closed'].map((s) => {
              const cfg = s === 'all' ? { color: '#0A4683', bg: '#eff6ff' } : getStatus(s);
              return (
                <button
                  key={s}
                  onClick={() => setFilter(s)}
                  className={`px-4 py-2 rounded-lg text-xs font-semibold whitespace-nowrap transition-all flex items-center gap-1.5 ${filter === s
                      ? 'text-white shadow-md'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  style={filter === s ? { backgroundColor: cfg.color } : {}}
                >
                  {s.charAt(0).toUpperCase() + s.slice(1)}
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${filter === s ? 'bg-white/20' : 'bg-gray-200'
                    }`}>
                    {statusCounts[s]}
                  </span>
                </button>
              );
            })}
          </div>
          <div className="relative ml-auto">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search tickets..."
              className="pl-9 pr-4 py-2 border border-gray-200 rounded-lg text-sm w-64 focus:ring-2 focus:ring-blue-200 outline-none"
            />
          </div>
        </div>

        {/* Split Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6" style={{ minHeight: '600px' }}>
          {/* Left: Ticket List */}
          <div className="lg:col-span-2 bg-white rounded-xl border border-gray-200 overflow-hidden flex flex-col">
            <div className="max-h-[600px] overflow-y-auto">
              {filteredTickets.length > 0 ? (
                filteredTickets.map((ticket) => {
                  const status = getStatus(ticket.status);
                  const isSelected = selected?.id === ticket.id;
                  return (
                    <div
                      key={ticket.id}
                      onClick={() => selectTicket(ticket)}
                      className={`px-4 py-3.5 border-b border-gray-100 cursor-pointer transition-all ${isSelected ? 'bg-blue-50 border-l-4' : 'hover:bg-gray-50 border-l-4 border-l-transparent'
                        }`}
                      style={isSelected ? { borderLeftColor: status.color } : {}}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1 min-w-0">
                          <h4 className="font-semibold text-sm text-gray-900 truncate">{ticket.title}</h4>
                          <p className="text-xs text-gray-500 mt-0.5">{ticket.userName} &middot; {ticket.userEmail}</p>
                        </div>
                        <span
                          className="text-[10px] font-bold px-2 py-0.5 rounded-full shrink-0"
                          style={{ backgroundColor: status.bg, color: status.color }}
                        >
                          {status.label}
                        </span>
                      </div>
                      <div className="flex items-center gap-2 mt-1.5">
                        <span className="text-[10px] text-gray-400 bg-gray-100 px-2 py-0.5 rounded">{ticket.category}</span>
                        <span className="text-[10px] text-gray-400">{timeAgo(ticket.updatedAt || ticket.createdAt)}</span>
                        {ticket.messageCount > 1 && (
                          <span className="text-[10px] text-gray-400 flex items-center gap-0.5">
                            <MessageSquare className="w-3 h-3" /> {ticket.messageCount}
                          </span>
                        )}
                      </div>
                    </div>
                  );
                })
              ) : (
                <div className="flex flex-col items-center justify-center py-16">
                  <MessageSquare className="w-10 h-10 text-gray-300 mb-3" />
                  <p className="text-gray-400 text-sm">No tickets found</p>
                </div>
              )}
            </div>
          </div>

          {/* Right: Conversation */}
          <div className="lg:col-span-3 bg-white rounded-xl border border-gray-200 overflow-hidden flex flex-col">
            {selected ? (
              <>
                {/* Ticket Header */}
                <div className="px-5 py-4 border-b bg-gradient-to-r from-gray-50 to-white">
                  <div className="flex items-center justify-between">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-bold text-gray-900">{selected.title}</h3>
                      <div className="flex items-center gap-2 mt-1.5">
                        <div className="flex items-center gap-1 text-xs text-gray-500">
                          <User className="w-3 h-3" />
                          {selected.userName} &middot; {selected.userEmail}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {(selected.status === 'open' || selected.status === 'pending') && (
                        <button
                          onClick={() => updateStatus(selected.id, 'resolved')}
                          className="bg-green-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-green-600 transition-colors"
                        >
                          Resolve
                        </button>
                      )}
                      {selected.status === 'resolved' && (
                        <button
                          onClick={() => updateStatus(selected.id, 'closed')}
                          className="bg-gray-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-gray-600 transition-colors"
                        >
                          Close
                        </button>
                      )}
                      {selected.status === 'open' && (
                        <button
                          onClick={() => updateStatus(selected.id, 'pending')}
                          className="bg-amber-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-amber-600 transition-colors"
                        >
                          Pending
                        </button>
                      )}
                    </div>
                  </div>
                </div>

                {/* Messages */}
                <div className="flex-1 overflow-y-auto px-5 py-4 space-y-3 bg-gray-50" style={{ maxHeight: '400px' }}>
                  {(selected.messages || []).map((msg, i) => {
                    const isAdmin = msg.sender === 'admin';
                    return (
                      <div key={msg.id || i} className={`flex ${isAdmin ? 'justify-end' : 'justify-start'}`}>
                        <div
                          className={`max-w-[75%] rounded-2xl px-4 py-3 ${isAdmin
                              ? 'bg-[#0A4683] text-white rounded-br-md'
                              : 'bg-white text-gray-900 border border-gray-200 rounded-bl-md shadow-sm'
                            }`}
                        >
                          <p className={`text-[10px] font-semibold mb-1 flex items-center gap-1 ${isAdmin ? 'text-blue-200' : 'text-gray-500'
                            }`}>
                            {isAdmin ? <Headphones className="w-3 h-3" /> : <User className="w-3 h-3" />}
                            {msg.senderName || (isAdmin ? 'Admin' : 'User')}
                          </p>
                          <p className="text-sm leading-relaxed">{msg.message}</p>
                          <p className={`text-[10px] mt-1.5 text-right ${isAdmin ? 'text-blue-200' : 'text-gray-400'}`}>
                            {timeAgo(msg.createdAt)}
                          </p>
                        </div>
                      </div>
                    );
                  })}
                  <div ref={messagesEndRef} />
                </div>

                {/* Reply */}
                {selected.status !== 'closed' ? (
                  <div className="px-5 py-3 border-t bg-white">
                    <div className="flex items-center gap-2">
                      <input
                        type="text"
                        value={reply}
                        onChange={e => setReply(e.target.value)}
                        onKeyDown={e => e.key === 'Enter' && sendReply()}
                        placeholder="Type your reply..."
                        className="flex-1 bg-gray-100 rounded-full px-4 py-2.5 text-sm border-0 outline-none focus:ring-2 focus:ring-blue-200"
                      />
                      <button
                        onClick={sendReply}
                        disabled={!reply.trim() || sending}
                        className="bg-[#0A4683] text-white p-2.5 rounded-full disabled:opacity-40 hover:bg-[#083a6e] transition-colors"
                      >
                        <Send className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="bg-gray-100 text-center py-3 text-xs text-gray-500 border-t">
                    This ticket is closed
                  </div>
                )}
              </>
            ) : (
              <div className="flex flex-col items-center justify-center flex-1 py-20">
                <div className="w-20 h-20 rounded-full bg-gray-100 flex items-center justify-center mb-4">
                  <MessageSquare className="w-10 h-10 text-gray-300" />
                </div>
                <p className="text-gray-400 font-medium">Select a ticket to view conversation</p>
                <p className="text-gray-300 text-sm mt-1">Choose from the list on the left</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AdminSupport;
