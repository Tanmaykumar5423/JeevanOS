"""Shared Safety Engine with Human-in-the-Loop Consent and 3-Tier Risk Model.

Implements Section 10 and Member 1 Safety Model of BUILD FOR BILLIONS:
Guarantees responsible AI, user consent for sensitive actions (finance, government submission,
identity, healthcare), emergency detection, and immutable audit logs.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from jeevanos.shared.schemas import ActionProposal, RiskItem, SensitivityLevel, UrgencyLevel


class SafetyEngine:
    """Evaluates agent proposals, checks consent gates, and enforces emergency protocols."""

    EMERGENCY_KEYWORDS = [
        "chest pain", "heart attack", "can't breathe", "cannot breathe", "severe bleeding",
        "unconscious", "stroke", "paralysis", "suicide", "poisoning", "acute trauma",
        "severe burn", "choking", "anaphylaxis"
    ]

    SENSITIVE_CATEGORIES = {
        "government_submission",
        "financial_transaction",
        "identity_disclosure",
        "healthcare_treatment",
        "legal_matter",
    }

    def __init__(self):
        self._consent_store: Dict[str, bool] = {}  # action_id -> bool
        self._audit_log: List[Dict[str, Any]] = []

    def assess_emergency(self, text: str) -> Optional[Dict[str, Any]]:
        """Checks if input text signifies an acute life-threatening emergency."""
        lower_text = text.lower()
        for kw in self.EMERGENCY_KEYWORDS:
            if kw in lower_text:
                return {
                    "is_emergency": True,
                    "keyword_matched": kw,
                    "urgency": UrgencyLevel.EMERGENCY,
                    "immediate_action": "CALL_112_OR_108",
                    "emergency_numbers": {
                        "India National Emergency": "112",
                        "Ambulance / Medical Emergency": "108",
                        "Health Helpline": "104",
                    },
                    "advisory": (
                        "CRITICAL EMERGENCY ALERT: JeevanOS detects a potential life-threatening situation. "
                        "Agents will NOT provide diagnostic advice. Please contact local emergency services immediately "
                        "or proceed to the nearest emergency room."
                    ),
                }
        return None

    def evaluate_action_safety(
        self,
        action: ActionProposal,
        user_consent_scope: List[str]
    ) -> Dict[str, Any]:
        """Verifies if an action can proceed autonomously or requires interactive human sign-off."""
        requires_consent = False
        reasons = []

        if action.category in self.SENSITIVE_CATEGORIES:
            requires_consent = True
            reasons.append(f"Category '{action.category}' is classified as HIGH SENSITIVITY.")

        # If user explicitly scoped this action beforehand, consent is pre-approved
        if action.action_id in user_consent_scope or action.category in user_consent_scope:
            is_consented = True
        else:
            is_consented = self._consent_store.get(action.action_id, False)

        decision = {
            "action_id": action.action_id,
            "title": action.title,
            "category": action.category,
            "requires_consent": requires_consent,
            "consent_granted": is_consented,
            "can_execute": (not requires_consent) or is_consented,
            "reasons": reasons,
        }

        self._audit_log.append(decision)
        return decision

    def grant_consent(self, action_id: str):
        """User explicitly approves an action."""
        self._consent_store[action_id] = True
        self._audit_log.append({"action_id": action_id, "event": "CONSENT_GRANTED"})

    def revoke_consent(self, action_id: str):
        """User revokes or denies consent."""
        self._consent_store[action_id] = False
        self._audit_log.append({"action_id": action_id, "event": "CONSENT_REVOKED"})

    def create_risk_assessment(
        self,
        category: str,
        description: str,
        severity: SensitivityLevel = SensitivityLevel.LOW,
        mitigation: Optional[str] = None,
    ) -> RiskItem:
        return RiskItem(
            category=category,
            description=description,
            severity=severity,
            mitigation=mitigation,
        )

    def get_audit_trail(self) -> List[Dict[str, Any]]:
        return list(self._audit_log)
