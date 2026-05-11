import firebase_admin
from firebase_admin import messaging, credentials
from typing import Dict, Any, Optional
from fastapi import WebSocket
from config.config import db
from models.notification_models import Notification, DeviceToken
import asyncio
import os
import logging
import requests
from datetime import datetime, timezone

logger = logging.getLogger("notifications")

# ── OneSignal Config ──────────────────────────────────────────────
ONESIGNAL_APP_ID = os.getenv("ONESIGNAL_APP_ID", "")
ONESIGNAL_REST_API_KEY = os.getenv("ONESIGNAL_REST_API_KEY", "")

# Connected WebSockets in memory
connected_users: Dict[str, WebSocket] = {}

# ── Notification type → color + icon mapping for rich push ────────
NOTIFICATION_STYLE: Dict[str, Dict[str, str]] = {
    "deposit":      {"icon": "ic_stat_deposit",      "color": "#22c55e"},
    "withdrawal":   {"icon": "ic_stat_withdrawal",   "color": "#f59e0b"},
    "kyc":          {"icon": "ic_stat_kyc",           "color": "#3b82f6"},
    "beneficiary":  {"icon": "ic_stat_beneficiary",   "color": "#8b5cf6"},
    "earning":      {"icon": "ic_stat_earning",       "color": "#10b981"},
    "mlm":          {"icon": "ic_stat_mlm",           "color": "#6366f1"},
    "commission":   {"icon": "ic_stat_commission",    "color": "#ec4899"},
    "referral":     {"icon": "ic_stat_referral",      "color": "#14b8a6"},
    "admin":        {"icon": "ic_stat_admin",         "color": "#64748b"},
    "system":       {"icon": "ic_stat_onesignal_default", "color": "#f97316"},
}


class NotificationManager:
    """Manages WebSocket, FCM & OneSignal push notifications"""

    def connect_websocket(self, user_id: str, websocket: WebSocket):
        connected_users[user_id] = websocket
        print(f"[WebSocket] User {user_id} connected")

    def disconnect_websocket(self, user_id: str):
        if user_id in connected_users:
            del connected_users[user_id]
            print(f"[WebSocket] User {user_id} disconnected")

    async def save_notification(self, user_id: str, title: str, body: str, type: str, link: str = None):
        """Phase 1: Save to DB as source of truth"""
        notification = Notification(
            user_id=user_id,
            title=title,
            body=body,
            type=type,
            link=link,
            is_read=False
        )
        await db.notifications.insert_one(notification.model_dump())
        return notification

    async def send_websocket(self, user_id: str, notification: Notification):
        """Phase 2: Send via WebSocket if online"""
        if user_id in connected_users:
            try:
                websocket = connected_users[user_id]
                await websocket.send_json({
                    "id": notification.id,
                    "title": notification.title,
                    "body": notification.body,
                    "type": notification.type,
                    "link": notification.link,
                    "is_read": notification.is_read,
                    "created_at": notification.created_at.isoformat()
                })
                print(f"[WebSocket] Notification sent to user {user_id}")
            except Exception as e:
                print(f"[WebSocket] Error sending to user {user_id}: {str(e)}")
                self.disconnect_websocket(user_id)

    async def send_fcm(self, user_id: str, title: str, body: str, data: Optional[Dict[str, str]] = None):
        """Phase 3: Send via FCM Push Notification"""
        if not firebase_admin._apps:
            print("[FCM] Firebase Admin is not initialized!")
            return False

        tokens_cursor = db.device_tokens.find({"user_id": user_id})
        tokens = await tokens_cursor.to_list(10)

        if not tokens:
            print(f"[FCM] No tokens found for user {user_id}")
            return False

        fcm_tokens = [t["fcm_token"] for t in tokens]

        message = messaging.MulticastMessage(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data=data or {},
            tokens=fcm_tokens,
        )

        try:
            response = messaging.send_multicast(message)
            print(f"[FCM] {response.success_count} messages sent successfully out of {len(fcm_tokens)}")

            if response.failure_count > 0:
                for i, res in enumerate(response.responses):
                    if not res.success:
                        print(f"[FCM] Failed to send to token {fcm_tokens[i]}, error: {res.exception}")
                        if res.exception and res.exception.code in [
                            'messaging/invalid-registration-token',
                            'messaging/registration-token-not-registered'
                        ]:
                            await db.device_tokens.delete_one({"fcm_token": fcm_tokens[i]})
            return True
        except Exception as e:
            print(f"[FCM Error]: {str(e)}")
            return False

    # ── OneSignal Push  ──────────────────────────────────────────────

    async def send_onesignal(
        self,
        title: str,
        body: str,
        notification_type: str = "system",
        data: Optional[Dict[str, str]] = None,
        link: Optional[str] = None,
    ) -> bool:
        """
        Phase 4: Send push via OneSignal to ALL subscribed users.
        Uses 'Subscribed Users' segment — reaches every device with the app.
        """
        if not ONESIGNAL_APP_ID or not ONESIGNAL_REST_API_KEY:
            print("[OneSignal] Missing APP_ID or REST_API_KEY — skipping push")
            return False

        style = NOTIFICATION_STYLE.get(notification_type, NOTIFICATION_STYLE["system"])

        payload: Dict[str, Any] = {
            "app_id": ONESIGNAL_APP_ID,
            "target_channel": "push",
            "included_segments": ["Subscribed Users"],
            "headings": {"en": title},
            "contents": {"en": body},
            "data": {
                "type": notification_type,
                "link": link or "",
                **(data or {}),
            },
            # Android styling
            "android_accent_color": style["color"].replace("#", "FF"),
            "small_icon": style["icon"],
            "android_channel_id": None,  # uses default channel
            # Priority
            "priority": 10,
            "ttl": 86400,  # 24 hours
        }

        # Remove None values
        payload = {k: v for k, v in payload.items() if v is not None}

        headers = {
            "Authorization": f"Key {ONESIGNAL_REST_API_KEY}",
            "Content-Type": "application/json",
        }

        try:
            loop = asyncio.get_event_loop()
            resp = await loop.run_in_executor(
                None,
                lambda: requests.post(
                    "https://api.onesignal.com/notifications",
                    json=payload,
                    headers=headers,
                    timeout=20,
                ),
            )
            result = resp.json()

            if resp.status_code in (200, 201):
                recipients = result.get("recipients", 0)
                print(f"[OneSignal] ✅ Push sent  |  type={notification_type}  |  recipients={recipients}")
                return True
            else:
                print(f"[OneSignal] ❌ Error {resp.status_code}: {result}")
                return False
        except Exception as e:
            print(f"[OneSignal] ❌ Exception: {str(e)}")
            return False

    async def send_onesignal_to_user(
        self,
        user_id: str,
        title: str,
        body: str,
        notification_type: str = "system",
        data: Optional[Dict[str, str]] = None,
        link: Optional[str] = None,
    ) -> bool:
        """
        Send OneSignal push to a SPECIFIC user via external_id (user_id).
        Requires Median OneSignal plugin to set external_user_id on the device.
        Falls back to 'Subscribed Users' segment if external_id targeting fails.
        """
        if not ONESIGNAL_APP_ID or not ONESIGNAL_REST_API_KEY:
            print("[OneSignal] Missing APP_ID or REST_API_KEY — skipping push")
            return False

        style = NOTIFICATION_STYLE.get(notification_type, NOTIFICATION_STYLE["system"])

        payload: Dict[str, Any] = {
            "app_id": ONESIGNAL_APP_ID,
            "target_channel": "push",
            "include_aliases": {"external_id": [user_id]},
            "headings": {"en": title},
            "contents": {"en": body},
            "data": {
                "type": notification_type,
                "link": link or "",
                **(data or {}),
            },
            "android_accent_color": style["color"].replace("#", "FF"),
            "small_icon": style["icon"],
            "priority": 10,
            "ttl": 86400,
        }

        headers = {
            "Authorization": f"Key {ONESIGNAL_REST_API_KEY}",
            "Content-Type": "application/json",
        }

        try:
            loop = asyncio.get_event_loop()
            resp = await loop.run_in_executor(
                None,
                lambda: requests.post(
                    "https://api.onesignal.com/notifications",
                    json=payload,
                    headers=headers,
                    timeout=20,
                ),
            )
            result = resp.json()

            if resp.status_code in (200, 201):
                recipients = result.get("recipients", 0)
                print(f"[OneSignal] ✅ User push sent to {user_id}  |  type={notification_type}  |  recipients={recipients}")
                return True
            else:
                print(f"[OneSignal] ⚠️ User push failed ({resp.status_code}), falling back to broadcast")
                # Fallback: send to all subscribers
                return await self.send_onesignal(title, body, notification_type, data, link)
        except Exception as e:
            print(f"[OneSignal] ❌ Exception: {str(e)}")
            return False

    # ── Master Notification Method ───────────────────────────────────

    async def notify_user(
        self,
        user_id: str,
        title: str,
        body: str,
        type: str,
        data: Optional[Dict[str, str]] = None,
        link: str = None,
    ):
        """
        Golden Rule — Unified Notification Service Layer

        Delivery chain (fire-and-forget, each channel isolated):
          1. Save to MongoDB (source of truth)
          2. WebSocket (real-time if user is online)
          3. FCM Push (Firebase Cloud Messaging)
          4. OneSignal Push (mobile app via Median)
        """
        # 1. Save to DB (critical — always runs)
        notification = await self.save_notification(user_id, title, body, type, link)

        # 2. WebSocket if online (non-blocking)
        try:
            await self.send_websocket(user_id, notification)
        except Exception as e:
            logger.warning(f"[WebSocket] Failed for user {user_id}: {e}")

        # 3. FCM Push Delivery (non-blocking)
        try:
            await self.send_fcm(user_id, title, body, data)
        except Exception as e:
            logger.warning(f"[FCM] Failed for user {user_id}: {e}")

        # 4. OneSignal Push Delivery (non-blocking)
        try:
            await self.send_onesignal_to_user(user_id, title, body, type, data, link)
        except Exception as e:
            logger.warning(f"[OneSignal] Failed for user {user_id}: {e}")

        return notification

    # ── Broadcast to ALL users (admin announcements etc.) ────────────

    async def notify_all(
        self,
        title: str,
        body: str,
        type: str = "system",
        data: Optional[Dict[str, str]] = None,
        link: str = None,
    ):
        """
        📢 Broadcast notification to ALL subscribed devices via OneSignal.
        Does NOT save to individual user DBs — use for announcements only.
        """
        return await self.send_onesignal(title, body, type, data, link)


notification_manager = NotificationManager()
