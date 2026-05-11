import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { useAuth } from './AuthContext';
import api from '../utils/api';
import toast from 'react-hot-toast';
import { useNavigate } from 'react-router-dom';

// Only load messaging if config exists
import { messaging, getToken, onMessage } from '../firebase';

const NotificationContext = createContext(null);

export const useNotifications = () => {
    const context = useContext(NotificationContext);
    if (!context) {
        throw new Error('useNotifications must be used within NotificationProvider');
    }
    return context;
};

export const NotificationProvider = ({ children }) => {
    const { user, isAuthenticated } = useAuth();

    const [notifications, setNotifications] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const [wsConnection, setWsConnection] = useState(null);

    // 1. Fetch notifications API on app open or auth state change
    const fetchNotifications = useCallback(async () => {
        if (!isAuthenticated) return;
        try {
            const [notifRes, countRes] = await Promise.all([
                api.get('/notifications/'),
                api.get('/notifications/unread-count')
            ]);
            setNotifications(Array.isArray(notifRes.data) ? notifRes.data : []);
            setUnreadCount(countRes.data?.unread_count || 0);
        } catch (error) {
            console.error("Failed to fetch notifications:", error);
        }
    }, [isAuthenticated]);

    useEffect(() => {
        fetchNotifications();
    }, [fetchNotifications]);

    // 2. Connect WebSocket
    const wsRef = React.useRef(null);
    useEffect(() => {
        if (!isAuthenticated) {
            if (wsRef.current) {
                wsRef.current.close();
                wsRef.current = null;
                setWsConnection(null);
            }
            return;
        }

        const token = localStorage.getItem('access_token');
        if (!token || wsRef.current) return;

        let WEBSOCKET_URL = process.env.REACT_APP_WEBSOCKET_URL || '';
        if (!WEBSOCKET_URL) {
            const backendUrl = process.env.REACT_APP_BACKEND_URL || window.location.origin;
            WEBSOCKET_URL = backendUrl.replace(/^http/, 'ws') + '/ws';
        }

        const connectWs = () => {
            const ws = new WebSocket(`${WEBSOCKET_URL}?token=${token}`);
            wsRef.current = ws;

            ws.onopen = () => {
                console.log("WebSocket connected for notifications");
                window.pingInterval = setInterval(() => {
                    if (ws.readyState === WebSocket.OPEN) {
                        ws.send("ping");
                    }
                }, 30000);
            };

            ws.onmessage = (event) => {
                if (event.data === "pong") return;
                try {
                    console.log("🔥 LIVE WEBSOCKET MESSAGE RECEIVED:", event.data);
                    const notif = JSON.parse(event.data);
                    toast(
                        (t) => (
                            <div
                                onClick={() => {
                                    toast.dismiss(t.id);
                                    if (notif.link) window.location.href = notif.link;
                                }}
                                style={{ cursor: notif.link ? 'pointer' : 'default' }}
                            >
                                <strong>🔔 {notif.title}</strong>
                                <div style={{ fontSize: '13px', color: '#555', marginTop: 2 }}>{notif.body}</div>
                                {notif.link && <div style={{ fontSize: '11px', color: '#2563eb', marginTop: 4 }}>Tap to view →</div>}
                            </div>
                        ),
                        { duration: 6000 }
                    );
                    setNotifications((prev) => [notif, ...(Array.isArray(prev) ? prev : [])]);
                    setUnreadCount((prev) => (typeof prev === 'number' ? prev : 0) + 1);
                } catch (err) {
                    console.error("Error parsing WS message:", err);
                }
            };

            ws.onclose = () => {
                console.log("WebSocket disconnected");
                if (window.pingInterval) clearInterval(window.pingInterval);
                wsRef.current = null;
                setWsConnection(null);

                // Auto-reconnect after 3 seconds if still authenticated
                setTimeout(() => {
                    if (localStorage.getItem('access_token') && !wsRef.current) {
                        console.log("Attempting WebSocket Reconnect...");
                        connectWs();
                    }
                }, 3000);
            };

            setWsConnection(ws);
        };

        connectWs();

        return () => {
            if (wsRef.current) {
                wsRef.current.close();
                wsRef.current = null;
            }
            if (window.pingInterval) clearInterval(window.pingInterval);
        };
    }, [isAuthenticated]);

    // 3. Get FCM Token & register to backend
    useEffect(() => {
        if (!isAuthenticated || !messaging) return;

        const registerToken = async () => {
            try {
                const permission = await Notification.requestPermission();
                if (permission === 'granted') {
                    // Fetch token
                    const vapidKey = process.env.REACT_APP_FIREBASE_VAPID_KEY;
                    if (!vapidKey) {
                        console.warn("⚠️ REACT_APP_FIREBASE_VAPID_KEY is missing in .env! Push Notifications will not work!");
                        return; // Halt token fetch to prevent errors
                    }

                    const token = await getToken(messaging, { vapidKey });

                    if (token) {
                        console.log("Got FCM token:", token);
                        await api.post('/notifications/register-token', {
                            fcm_token: token,
                            device_id: navigator.userAgent // Simple device identifier
                        });
                    }
                }
            } catch (error) {
                console.error('FCM Token get/register failed', error);
            }
        };

        registerToken();

        // Listen to foreground FCM messages
        const unsubscribe = onMessage(messaging, (payload) => {
            console.log("Foreground message:", payload);
            if (payload.notification) {
                toast.success(`${payload.notification.title}: ${payload.notification.body}`, {
                    icon: '🔔',
                });
                fetchNotifications();
            }
        });

        return () => unsubscribe && unsubscribe();
    }, [isAuthenticated]);

    // 4. Mark notification as read
    const markAsRead = async (id) => {
        try {
            await api.post(`/notifications/${id}/read`);
            setNotifications(prev =>
                prev.map(n => n.id === id ? { ...n, is_read: true } : n)
            );
            setUnreadCount(prev => Math.max(0, prev - 1));
        } catch (error) {
            console.error("Error marking read:", error);
        }
    };

    const markAllAsRead = async () => {
        try {
            await api.post(`/notifications/read-all`);
            setNotifications(prev => prev.map(n => ({ ...n, is_read: true })));
            setUnreadCount(0);
        } catch (error) {
            console.error("Error marking all read:", error);
        }
    };

    const deleteNotification = async (id) => {
        try {
            await api.delete(`/notifications/${id}`);
            setNotifications(prev => prev.filter(n => n.id !== id));
            setUnreadCount(prev => {
                const notif = notifications.find(n => n.id === id);
                return notif && !notif.is_read ? Math.max(0, prev - 1) : prev;
            });
        } catch (error) {
            console.error("Error deleting notification:", error);
        }
    };

    const clearAll = async () => {
        try {
            await api.delete('/notifications/');
            setNotifications([]);
            setUnreadCount(0);
        } catch (error) {
            console.error("Error clearing notifications:", error);
        }
    };

    const value = {
        notifications,
        unreadCount,
        markAsRead,
        markAllAsRead,
        deleteNotification,
        clearAll,
        fetchNotifications
    };

    return (
        <NotificationContext.Provider value={value}>
            {children}
        </NotificationContext.Provider>
    );
};
