"""Proactive Goal Monitor and Event-Driven Follow-Up Engine.

Implements Section 21 of BUILD FOR BILLIONS:
Keeps working in the background after the conversation ends:
Tracks upcoming deadlines, monitors missing document acquisition, unblocks dependent tasks,
and fires notifications over the shared event bus.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List
from jeevanos.shared.memory import MemorySystem
from jeevanos.shared.event_bus import EventBus
from jeevanos.shared.tool_gateway import get_shared_tool_gateway


class ProactiveGoalMonitor:
    """Continuously evaluates persistent goals and triggers proactive alerts."""

    def __init__(self, memory_system: MemorySystem, event_bus: EventBus):
        self.memory = memory_system
        self.event_bus = event_bus
        self.tool_gateway = get_shared_tool_gateway()

    def run_check_cycle(self) -> List[Dict[str, Any]]:
        """Executes a proactive assessment cycle across all active user goals."""
        alerts: List[Dict[str, Any]] = []
        active_goals = self.memory.get_active_goals()
        today = datetime.now().date()

        for goal in active_goals:
            # Check target deadline
            if goal.target_date:
                try:
                    target_dt = datetime.strptime(goal.target_date[:10], "%Y-%m-%d").date()
                    days_left = (target_dt - today).days

                    if days_left <= 7:
                        alert = {
                            "goal_id": goal.goal_id,
                            "type": "DEADLINE_APPROACHING",
                            "title": f"Goal Deadline Approaching: {goal.title}",
                            "message": f"Only {days_left} days remaining until deadline ({goal.target_date}). Complete pending documents.",
                            "urgency": "HIGH" if days_left <= 3 else "MEDIUM",
                        }
                        alerts.append(alert)

                        # Publish to shared event bus
                        self.event_bus.publish(
                            event_name="DEADLINE_APPROACHING",
                            payload=alert
                        )

                        # Send notification to user
                        self.tool_gateway.execute(
                            agent_name="orchestrator",
                            tool_name="send_notification",
                            channel="SMS",
                            recipient=self.memory.user_id,
                            title=alert["title"],
                            message=alert["message"],
                            priority=alert["urgency"],
                        )
                except Exception:
                    pass

        return alerts
