"""Member 1: Healthcare Navigation Agent.

Mission: Help users navigate healthcare, discover public facilities, prepare for
appointments, and connect with public health subsidies without autonomous medical diagnosis.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from jeevanos.agents.base import BaseAgent
from jeevanos.shared.schemas import (
    ActionProposal,
    AgentRequest,
    AgentStatus,
    EvidenceItem,
    HandoffRequest,
    RiskItem,
    SensitivityLevel,
    SourceType,
    UrgencyLevel,
)
from jeevanos.knowledge.healthcare_kb import (
    APPOINTMENT_CHECKLIST_TEMPLATE,
    EMERGENCY_SERVICES,
    QUESTIONS_FOR_DOCTOR_TEMPLATE,
)


class HealthcareAgent(BaseAgent):
    """Healthcare Navigation & Triage Agent."""

    def __init__(self, **kwargs):
        super().__init__(agent_name="healthcare", **kwargs)

    def understand(self, request: AgentRequest, context: Dict[str, Any]) -> Dict[str, Any]:
        user_msg = request.user_message.lower()

        # Check for acute emergency first via SafetyEngine
        emergency_assessment = self.safety_engine.assess_emergency(user_msg)
        is_emergency = emergency_assessment is not None

        # Detect condition symptoms or specialized needs
        specialty = "General Medicine"
        if any(w in user_msg for w in ["cancer", "oncology", "chemo", "tumor"]):
            specialty = "Oncology"
        elif any(w in user_msg for w in ["neuro", "brain", "mental", "depression", "headache"]):
            specialty = "Neurology"
        elif any(w in user_msg for w in ["child", "baby", "pediatric"]):
            specialty = "Pediatrics"
        elif any(w in user_msg for w in ["maternity", "pregnant", "delivery"]):
            specialty = "Maternity"

        needs_financial_aid = any(w in user_msg for w in ["afford", "cost", "poor", "low income", "money", "free", "cheap", "financial"])
        patient_relation = "Mother" if "mother" in user_msg else ("Father" if "father" in user_msg else "Self/Family member")

        urgency = UrgencyLevel.EMERGENCY if is_emergency else (
            UrgencyLevel.HIGH if "urgent" in user_msg or "severe" in user_msg else UrgencyLevel.MEDIUM
        )

        return {
            "summary": f"Healthcare navigation for {patient_relation} seeking {specialty} support.",
            "is_emergency": is_emergency,
            "emergency_details": emergency_assessment,
            "specialty": specialty,
            "needs_financial_aid": needs_financial_aid,
            "patient_relation": patient_relation,
            "city": request.location.split(",")[0].strip(),
            "urgency": urgency,
        }

    def plan(self, request: AgentRequest, understanding: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        steps = []
        if understanding["is_emergency"]:
            steps.append("TRIGGER_EMERGENCY_ADVISORY")
            return {"steps": steps, "priority": "EMERGENCY"}

        steps.append("SEARCH_GOVERNMENT_FACILITIES")
        steps.append("GET_TRANSIT_DIRECTIONS")
        steps.append("BUILD_APPOINTMENT_CHECKLIST")
        if understanding["needs_financial_aid"]:
            steps.append("PREPARE_GOVERNMENT_HEALTHCARE_HANDOFF")

        return {"steps": steps, "priority": understanding["urgency"]}

    def execute_plan(self, request: AgentRequest, plan: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        results: Dict[str, Any] = {}

        # 1. Search healthcare facilities via ToolGateway
        facilities = self.tool_gateway.execute(
            agent_name=self.agent_name,
            tool_name="search_healthcare_facilities",
            specialty=request.known_context.get("specialty", "General Medicine"),
            city="Bengaluru",
        )
        results["facilities"] = facilities

        # 2. Get nearby navigation
        nearby = self.tool_gateway.execute(
            agent_name=self.agent_name,
            tool_name="find_nearby_facilities",
            user_location=request.location,
            facility_type="HOSPITAL",
        )
        results["nearby"] = nearby

        return results

    def reason(
        self,
        request: AgentRequest,
        understanding: Dict[str, Any],
        tool_results: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        if understanding["is_emergency"]:
            em = understanding["emergency_details"]
            return {
                "status": AgentStatus.NEEDS_HUMAN,
                "summary": em["advisory"],
                "findings": [
                    f"Acute trigger: '{em['keyword_matched']}'. Immediate human medical intervention required.",
                    f"National Ambulance: {em['emergency_numbers']['Ambulance / Medical Emergency']}",
                    f"National Emergency: {em['emergency_numbers']['India National Emergency']}",
                ],
                "recommendations": [
                    "Call 108 or 112 immediately.",
                    "Do not delay seeking physical emergency hospital care.",
                ],
                "proposed_actions": [],
                "confidence": 0.99,
                "risk_level": SensitivityLevel.HIGH,
                "risks": [
                    RiskItem(
                        severity=SensitivityLevel.HIGH,
                        category="medical_emergency",
                        description="Potential life-threatening acute medical episode requiring physical ER.",
                        mitigation="Dispatched emergency numbers and restricted autonomous diagnosis.",
                    )
                ],
            }

        facilities = tool_results.get("facilities", [])
        top_facility = facilities[0] if facilities else None

        findings = []
        if top_facility:
            findings.append(
                f"Identified public tertiary hospital: {top_facility['name']} ({top_facility['location']}). "
                f"Empaneled under Ayushman Bharat / Arogya Karnataka."
            )
            findings.append(
                f"Specialties available: {', '.join(top_facility['specialties'][:3])}. Contact: {top_facility['contact_phone']}."
            )

        recommendations = [
            f"Visit the public tertiary care center ({top_facility['name'] if top_facility else 'District Hospital'}) rather than expensive private clinics.",
            "Carry BPL Ration Card and Aadhaar card directly to the Ayushman Helpdesk at the hospital entrance for cashless zero-cost registration.",
            "Prepare the pre-visit document packet to avoid registration delays.",
        ]

        proposed_actions = [
            ActionProposal(
                action_id="act_schedule_hospital_visit",
                title=f"Schedule appointment visit at {top_facility['name'] if top_facility else 'Civil Hospital'}",
                description="Coordinate clinic transit and prepare appointment checklist.",
                category="healthcare",
                requires_consent=True,
                consent_granted=False,
            )
        ]

        risks = [
            RiskItem(
                severity=SensitivityLevel.MEDIUM,
                category="safety_boundary",
                description="AI system strictly does not prescribe medications or make definitive diagnostic conclusions.",
                mitigation="All guidance is restricted to navigation, documentation, and public facility access.",
            )
        ]

        next_steps = [
            "Gather existing medical records, previous prescriptions, and lab tests.",
            "Hand off case details to Government Agent to verify eligibility for Ayushman Bharat (PM-JAY) and Arogya Karnataka.",
            "Add consultation preparation checklist to Life Admin tasks.",
        ]

        return {
            "status": AgentStatus.SUCCESS,
            "summary": (
                f"Navigated {understanding['patient_relation']} to {top_facility['name'] if top_facility else 'Government Tertiary Hospital'}. "
                "Cashless treatment options and pre-appointment checklist prepared."
            ),
            "findings": findings,
            "recommendations": recommendations,
            "proposed_actions": proposed_actions,
            "required_documents": ["Aadhaar", "Ration card", "Previous prescriptions / reports"],
            "missing_information": ["Specific diagnostic reports", "Whether patient has active ABHA health card ID"],
            "risks": risks,
            "next_steps": next_steps,
            "confidence": 0.92,
            "relevance": 95.0,
            "completeness": 90.0,
            "risk_level": SensitivityLevel.LOW,
            "events_to_create": [
                {
                    "event_name": "HEALTHCARE_FACILITY_LOCATED",
                    "facility_name": top_facility["name"] if top_facility else "Civil Hospital",
                    "urgency": understanding["urgency"].value,
                }
            ],
            "understanding": understanding,
        }

    def verify_evidence(self, request: AgentRequest, reasoning: Dict[str, Any]) -> List[EvidenceItem]:
        items = [
            self.evidence_engine.create_evidence(
                claim="Arogya Karnataka provides cashless secondary & tertiary hospital care up to ₹5 Lakhs for BPL families in government & empaneled hospitals.",
                source="https://arogya.karnataka.gov.in / Dept of Health Karnataka",
                source_type=SourceType.GOVERNMENT_PORTAL,
                confidence=0.96,
                relevance=0.95,
            ),
            self.evidence_engine.create_evidence(
                claim="Government tertiary hospitals (BMCRI / Victoria / Bowring) offer subsidized outpatient and inpatient care under National Health Mission guidelines.",
                source="National Health Authority (NHA) Hospital Registry",
                source_type=SourceType.VERIFIED_DIRECTORY,
                confidence=0.92,
                relevance=0.90,
            ),
        ]
        return items

    def determine_handoffs(
        self,
        request: AgentRequest,
        reasoning: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[HandoffRequest]:
        handoffs = []
        understanding = reasoning.get("understanding", {})
        if understanding.get("needs_financial_aid", True):
            handoffs.append(
                HandoffRequest(
                    target_agent="government",
                    purpose="Find healthcare assistance programs (Ayushman Bharat, Arogya Karnataka)",
                    context={
                        "patient_relation": understanding.get("patient_relation", "Family member"),
                        "treatment_need": understanding.get("specialty", "General Medicine"),
                        "location": request.location,
                        "financial_constraint": "Low-income / Cannot afford private hospital",
                        "priority": "HIGH",
                    },
                    priority=UrgencyLevel.HIGH,
                    sensitivity=SensitivityLevel.HIGH,
                    required_output="Applicable healthcare subsidy schemes and eligibility audit",
                )
            )

        handoffs.append(
            HandoffRequest(
                target_agent="life_admin",
                purpose="Schedule hospital visit and manage appointment preparation checklist",
                context={
                    "appointment_checklist": APPOINTMENT_CHECKLIST_TEMPLATE,
                    "questions_for_doctor": QUESTIONS_FOR_DOCTOR_TEMPLATE,
                    "urgency": understanding.get("urgency", UrgencyLevel.MEDIUM).value,
                },
                priority=UrgencyLevel.MEDIUM,
                sensitivity=SensitivityLevel.LOW,
            )
        )
        return handoffs
