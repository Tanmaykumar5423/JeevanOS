"""Calendar and Deadline Manager Tool.

Coordinates appointments, scholarship application deadlines, and reminder alerts.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


class CalendarManager:
    """In-memory event and appointment coordinator."""

    def __init__(self):
        self._events: List[Dict[str, Any]] = []

    def schedule_event(
        self,
        title: str,
        event_type: str,  # APPOINTMENT, DEADLINE, REMINDER
        date_str: str,
        location: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Schedules a calendar entry and prepares reminder intervals."""
        event_id = f"evt_{len(self._events) + 1}_{datetime.now().strftime('%M%S')}"
        event = {
            "event_id": event_id,
            "title": title,
            "event_type": event_type,
            "date": date_str,
            "location": location or "Online / At Office",
            "notes": notes,
            "status": "CONFIRMED",
            "reminders": ["1_DAY_BEFORE", "2_HOURS_BEFORE"],
        }
        self._events.append(event)
        return event

    def get_upcoming_deadlines(self, days_ahead: int = 30) -> List[Dict[str, Any]]:
        """Returns pending deadlines within the specified window."""
        today = datetime.now().date()
        upcoming = []
        for ev in self._events:
            try:
                ev_date = datetime.strptime(ev["date"][:10], "%Y-%m-%d").date()
                days_diff = (ev_date - today).days
                if 0 <= days_diff <= days_ahead:
                    enriched = dict(ev)
                    enriched["days_remaining"] = days_diff
                    enriched["urgency"] = "CRITICAL" if days_diff <= 3 else ("HIGH" if days_diff <= 7 else "MEDIUM")
                    upcoming.append(enriched)
            except Exception:
                upcoming.append(ev)
        return upcoming


_calendar_instance = CalendarManager()


def schedule_event(title: str, event_type: str, date_str: str, location: Optional[str] = None, notes: Optional[str] = None) -> Dict[str, Any]:
    return _calendar_instance.schedule_event(title, event_type, date_str, location, notes)


def get_upcoming_deadlines(days_ahead: int = 30) -> List[Dict[str, Any]]:
    return _calendar_instance.get_upcoming_deadlines(days_ahead)
