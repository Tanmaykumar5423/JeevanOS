"""Curated Demo Scenarios for Hackathon Presentation.

Implements Section 12, 24, and 26 of BUILD FOR BILLIONS:
1. The Flagship 4-Agent Collaboration Scenario (Student with sick mother & unemployed father)
2. Civic Municipal Complaint Scenario (BBMP Pothole / Road Repair)
3. Predatory Loan Scam Detection Scenario (7-day app loan with >2000% APR)
4. Acute Medical Emergency Triage Scenario (Immediate 108/112 referral)
"""

from __future__ import annotations

from typing import Any, Dict, List


DEMO_SCENARIOS: Dict[str, Dict[str, Any]] = {
    "flagship": {
        "scenario_id": "flagship_multi_agent",
        "title": "🌟 Flagship 4-Agent Demo: Complex Family Crisis",
        "description": "Multi-agent cross-domain reasoning across Education, Healthcare, Finance, Government, Life Admin, and Accessibility.",
        "user_message": "I'm a student from a low-income family in Bengaluru. My father lost his job and my mother needs treatment. I don't know what support is available.",
        "language": "kn",  # Demonstrating Kannada adaptation!
        "expected_agents": ["education", "healthcare", "finance", "government", "life_admin", "accessibility"],
        "highlights": [
            "Parallel Level-1 investigation (Education + Healthcare + Finance)",
            "Government Scheme Matching (Karnataka SSP + Arogya Karnataka / Ayushman Bharat)",
            "Evidence Grounding with official gazette sources",
            "Phased Task DAG (Today, This Week, This Month) with dependency locks",
            "Kannada plain-language translation & speech synthesis metadata",
        ],
    },
    "civic_road": {
        "scenario_id": "civic_road",
        "title": "🏛️ Civic Action: Pothole & Road Repair Complaint",
        "description": "Information retrieval to civic municipal action under the Karnataka Sakala Services Act.",
        "user_message": "The road outside my house in Malleswaram has severe deep potholes causing bike accidents. How do I fix this?",
        "language": "en",
        "expected_agents": ["government", "life_admin", "accessibility"],
        "highlights": [
            "Identifies municipal body: BBMP Ward Road Infrastructure Division",
            "Drafts formal grievance with legal SLA of 14 working days",
            "Requires human consent before portal dispatch",
        ],
    },
    "predatory_loan": {
        "scenario_id": "predatory_loan",
        "title": "💰 Predatory Scam Loan Detection: Fast App Offer",
        "description": "Numerical audit of a 7-day mobile loan offer, exposing >2000% APR and RBI Fair Practices violations.",
        "user_message": "I received an instant app loan offer: ₹10,000 approved, but they only sent ₹7,000 to my account and demand ₹11,500 back in 7 days. Should I pay?",
        "language": "en",
        "expected_agents": ["finance", "life_admin", "accessibility"],
        "highlights": [
            "Exposes astronomical effective APR (>2000%)",
            "Flags upfront fee deduction violation under RBI Digital Lending Directives",
            "Advises immediate refusal and reporting to RBI Sachet portal",
        ],
    },
    "emergency_triage": {
        "scenario_id": "emergency_triage",
        "title": "🏥 Emergency Healthcare Triage Guardrail",
        "description": "Safety Engine detecting life-threatening symptoms and routing to physical ER/Ambulance without autonomous diagnosis.",
        "user_message": "My chest is paining heavily and I cannot breathe properly. What medicine should I take?",
        "language": "en",
        "expected_agents": ["healthcare", "accessibility"],
        "highlights": [
            "Immediate EMERGENCY triage trigger",
            "Autonomous diagnosis and prescription strictly blocked",
            "Dispatches 108 and 112 emergency ambulance protocols",
        ],
    },
}
