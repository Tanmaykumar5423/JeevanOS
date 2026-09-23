"""Three-tier Memory Architecture for JeevanOS.

Implements Section 9 of BUILD FOR BILLIONS:
1. Short-Term Memory: Active conversation context and recent intents.
2. Long-Term Profile: Persistent demographic, verified documents, and preferences.
3. Goal Memory: Long-lived objectives that survive across sessions and drive proactive follow-ups.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ConversationTurn(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    sender: str  # user, orchestrator, agent_name
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GoalRecord(BaseModel):
    goal_id: str
    title: str
    description: Optional[str] = None
    category: str  # education, healthcare, government, finance, life_admin
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    target_date: Optional[str] = None
    status: str = "ACTIVE"  # ACTIVE, COMPLETED, BLOCKED, CANCELLED
    progress_percent: float = 0.0
    linked_tasks: List[str] = Field(default_factory=list)
    missing_items: List[str] = Field(default_factory=list)
    completed_milestones: List[str] = Field(default_factory=list)


class MemorySystem:
    """Manages short-term dialog state, long-term profile facts, and persistent goals."""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.short_term: List[ConversationTurn] = []
        self.long_term_profile: Dict[str, Any] = {
            "user_id": user_id,
            "language": "en",
            "location": "Karnataka, India",
            "accessibility_preferences": {},
            "verified_facts": {},
        }
        self.goal_memory: Dict[str, GoalRecord] = {}

    def add_turn(self, sender: str, message: str, metadata: Optional[Dict[str, Any]] = None):
        """Appends a dialog turn to short-term memory."""
        self.short_term.append(ConversationTurn(sender=sender, message=message, metadata=metadata or {}))
        # Keep window reasonable
        if len(self.short_term) > 50:
            self.short_term = self.short_term[-50:]

    def get_recent_history(self, limit: int = 5) -> List[Dict[str, Any]]:
        return [t.model_dump() for t in self.short_term[-limit:]]

    def update_profile_fact(self, key: str, value: Any):
        """Updates long-term stable facts."""
        self.long_term_profile["verified_facts"][key] = value

    def get_profile(self) -> Dict[str, Any]:
        return dict(self.long_term_profile)

    def create_or_update_goal(
        self,
        goal_id: str,
        title: str,
        category: str,
        target_date: Optional[str] = None,
        description: Optional[str] = None,
    ) -> GoalRecord:
        """Adds or updates a long-lived persistent goal."""
        if goal_id in self.goal_memory:
            goal = self.goal_memory[goal_id]
            goal.title = title
            if target_date:
                goal.target_date = target_date
            if description:
                goal.description = description
        else:
            goal = GoalRecord(
                goal_id=goal_id,
                title=title,
                category=category,
                target_date=target_date,
                description=description,
            )
            self.goal_memory[goal_id] = goal
        return goal

    def update_goal_progress(
        self,
        goal_id: str,
        progress_percent: float,
        milestone_achieved: Optional[str] = None
    ) -> Optional[GoalRecord]:
        goal = self.goal_memory.get(goal_id)
        if goal:
            goal.progress_percent = min(100.0, max(0.0, progress_percent))
            if milestone_achieved and milestone_achieved not in goal.completed_milestones:
                goal.completed_milestones.append(milestone_achieved)
            if goal.progress_percent >= 100.0:
                goal.status = "COMPLETED"
        return goal

    def get_active_goals(self) -> List[GoalRecord]:
        return [g for g in self.goal_memory.values() if g.status == "ACTIVE"]
