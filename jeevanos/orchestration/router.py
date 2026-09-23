"""Multi-Intent Router and Agent Selector.

Implements Section 4 & 12 of BUILD FOR BILLIONS:
Analyzes user inputs across voice/text, detects intersecting domains, and selects
the participating specialized agents for DAG execution.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Set


class IntentRouter:
    """Classifies user queries into single or multi-domain agent trajectories."""

    KEYWORDS = {
        "healthcare": [
            "health", "hospital", "doctor", "treatment", "sick", "ill", "mother", "father",
            "medicine", "surgery", "clinic", "pain", "medical", "disease", "patient", "arogya",
            "ayushman", "cancer", "neuro", "fever", "emergency"
        ],
        "education": [
            "student", "college", "school", "degree", "study", "learning", "course",
            "curriculum", "skill", "fees", "tuition", "scholarship", "ml", "internship",
            "ssp", "nsp", "marksheet", "python", "career"
        ],
        "government": [
            "scheme", "government", "sarkar", "yojana", "eligible", "apply", "certificate",
            "ration", "bpl", "aadhaar", "nadakacheri", "portal", "subsid", "aid", "grievance",
            "pothole", "road", "complaint", "bbmp", "ward"
        ],
        "finance": [
            "money", "income", "job", "lost job", "unemployed", "livelihood", "budget",
            "loan", "debt", "interest", "apr", "afford", "poverty", "savings", "bank",
            "emi", "cost", "financial"
        ],
        "civic": [
            "road", "pothole", "garbage", "waste", "drainage", "street light", "water supply"
        ],
    }

    @classmethod
    def classify_intents(cls, message: str, known_context: Dict[str, Any] | None = None) -> List[str]:
        """Identifies which domain agents should be engaged."""
        text = message.lower()
        matched_agents: Set[str] = set()

        for agent, kws in cls.KEYWORDS.items():
            if any(re.search(r"\b" + re.escape(kw) + r"\b", text) for kw in kws):
                if agent == "civic":
                    matched_agents.add("government")
                else:
                    matched_agents.add(agent)

        # Context overrides or extensions
        if known_context:
            if known_context.get("is_student"):
                matched_agents.add("education")
            if known_context.get("needs_treatment"):
                matched_agents.add("healthcare")
            if known_context.get("livelihood_loss") or known_context.get("low_income"):
                matched_agents.add("finance")

        # Flagship scenario multi-domain fallback
        if not matched_agents:
            matched_agents = {"government", "finance"}

        # If any primary life assistance agent is engaged, government is needed for schemes/civic
        if any(a in matched_agents for a in ["healthcare", "education", "finance"]):
            matched_agents.add("government")

        # Life Admin is always the execution coordinator for real-world tasks
        matched_agents.add("life_admin")

        # Accessibility is the universal adapter for all interactions
        matched_agents.add("accessibility")

        return list(matched_agents)

    @classmethod
    def get_routing_rationale(cls, message: str, selected_agents: List[str]) -> List[str]:
        """Provides 'Why did you do this?' trace for agent selection."""
        text = message.lower()
        rationale = []

        if "healthcare" in selected_agents:
            rationale.append("Selected Healthcare Agent: Identified health concern or medical treatment inquiry.")
        if "education" in selected_agents:
            rationale.append("Selected Education Agent: Identified student context, learning goal, or college fees.")
        if "finance" in selected_agents:
            rationale.append("Selected Financial Agent: Identified livelihood hardship, budget deficit, or loan query.")
        if "government" in selected_agents:
            rationale.append("Selected Government Agent: Cross-referencing public assistance schemes and civic services.")
        if "life_admin" in selected_agents:
            rationale.append("Selected Life Admin Agent: Converting findings into an actionable phased Task DAG.")
        if "accessibility" in selected_agents:
            rationale.append("Selected Accessibility Agent: Translating into user's language with plain-speech & audio adapter.")

        return rationale
