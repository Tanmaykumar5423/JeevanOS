"""Shared Event Bus for Reactive Agent Communication.

Implements Section 8 of BUILD FOR BILLIONS:
Asynchronous/synchronous event bus enabling proactive agents and event-driven reactions
(e.g., SCHOLARSHIP_DEADLINE_APPROACHING, DOCUMENT_EXPIRED, APPOINTMENT_CONFIRMED).
"""

from __future__ import annotations

import collections
from datetime import datetime
from typing import Any, Callable, Dict, List


class EventBus:
    """Pub/Sub event bus connecting agents and background watchers."""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = collections.defaultdict(list)
        self._event_history: List[Dict[str, Any]] = []

    def subscribe(self, event_name: str, callback: Callable[[Dict[str, Any]], None]):
        """Subscribes an agent handler to an event topic."""
        self._subscribers[event_name].append(callback)

    def publish(self, event_name: str, payload: Dict[str, Any]) -> int:
        """Publishes an event to all subscribers and records to history. Returns delivery count."""
        event_record = {
            "event_name": event_name,
            "timestamp": datetime.now().isoformat(),
            "payload": payload,
        }
        self._event_history.append(event_record)

        delivered = 0
        handlers = list(self._subscribers.get(event_name, []))
        # Also check wildcard subscriptions
        handlers.extend(self._subscribers.get("*", []))

        for handler in handlers:
            try:
                handler(event_record)
                delivered += 1
            except Exception as e:
                # Capture failure without stopping other subscribers
                print(f"[EventBus] Handler error for '{event_name}': {e}")

        return delivered

    def get_history(self, event_name: str | None = None) -> List[Dict[str, Any]]:
        """Returns event history optionally filtered by name."""
        if event_name:
            return [e for e in self._event_history if e["event_name"] == event_name]
        return list(self._event_history)
