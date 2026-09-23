"""Notification Dispatcher Tool.

Supports multi-channel alerts (SMS, WhatsApp, In-App Push) for low-bandwidth and offline users.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

_SENT_NOTIFICATIONS: List[Dict[str, Any]] = []


def send_notification(
    channel: str,  # SMS, WHATSAPP, PUSH, EMAIL
    recipient: str,
    title: str,
    message: str,
    priority: str = "NORMAL",  # NORMAL, HIGH, URGENT
    action_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Dispatches simulated and logged alert across selected channel."""
    notif_id = f"notif_{len(_SENT_NOTIFICATIONS) + 1}"
    record = {
        "notification_id": notif_id,
        "timestamp": datetime.now().isoformat(),
        "channel": channel.upper(),
        "recipient": recipient,
        "title": title,
        "message": message,
        "priority": priority,
        "action_url": action_url,
        "delivery_status": "DELIVERED",
    }
    _SENT_NOTIFICATIONS.append(record)
    return record


def get_notification_history(limit: int = 10) -> List[Dict[str, Any]]:
    return list(_SENT_NOTIFICATIONS[-limit:])
