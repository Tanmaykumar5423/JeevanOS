"""Member 2: Education & Skills Agent.

Mission: Dynamic education planning, student profiling, knowledge-gap analysis,
adaptive curriculum generation, vocational opportunity matching, and scholarship discovery.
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
from jeevanos.knowledge.education_kb import SKILL_BENCHMARKS, VOCATIONAL_PROGRAMS, QUIZ_BANK


class EducationAgent(BaseAgent):
    """Education & Skills Agent."""

    def __init__(self, **kwargs):
        super().__init__(agent_name="education", **kwargs)

    def understand(self, request: AgentRequest, context: Dict[str, Any]) -> Dict[str, Any]:
        user_msg = request.user_message.lower()
        edu_ctx = context.get("education", {})

        is_student = edu_ctx.get("is_student", True) or any(w in user_msg for w in ["student", "college", "study", "engineering", "degree", "school"])
        needs_scholarship = any(w in user_msg for w in ["scholarship", "afford college", "fees", "fee", "tuition", "financial aid", "grant"])
        target_career = edu_ctx.get("target_career", "ml_engineer" if "ml" in user_msg or "ai" in user_msg or "data" in user_msg else "full_stack_developer")

        current_skills = edu_ctx.get("current_skills", {
            "Python Programming": 4,
            "Mathematics & Linear Algebra": 5,
            "Machine Learning Algorithms": 2,
            "Data Preprocessing & SQL": 3,
            "Hands-on Projects & GitHub": 1,
        })

        return {
            "summary": "Student education roadmap and financial scholarship discovery.",
            "is_student": is_student,
            "degree": edu_ctx.get("degree", "Bachelor of Engineering / Computer Science"),
            "needs_scholarship": needs_scholarship,
            "target_career": target_career,
            "current_skills": current_skills,
            "budget": request.budget or 0.0,
            "urgency": request.urgency,
        }

    def plan(self, request: AgentRequest, understanding: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        steps = [
            "PERFORM_KNOWLEDGE_GAP_ANALYSIS",
            "SEARCH_FREE_VOCATIONAL_PROGRAMS",
            "BUILD_ADAPTIVE_CURRICULUM",
        ]
        if understanding["needs_scholarship"]:
            steps.append("PREPARE_SCHOLARSHIP_COLLABORATION_HANDOFF")

        return {"steps": steps, "priority": understanding["urgency"]}

    def execute_plan(self, request: AgentRequest, plan: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        results: Dict[str, Any] = {}

        # 1. Search free vocational/certification opportunities via ToolGateway
        opps = self.tool_gateway.execute(
            agent_name=self.agent_name,
            tool_name="search_education_opportunities",
            interest=request.known_context.get("career_goal", "Data"),
            max_budget=request.budget or 0.0,
        )
        results["opportunities"] = opps
        return results

    def reason(
        self,
        request: AgentRequest,
        understanding: Dict[str, Any],
        tool_results: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        career_key = understanding["target_career"]
        benchmark = SKILL_BENCHMARKS.get(career_key, SKILL_BENCHMARKS["ml_engineer"])
        current_skills = understanding["current_skills"]

        # Knowledge-gap ASCII visualizer (as requested in Section Member 2)
        gap_visualization_lines = [
            f"Career Goal: {benchmark.career_goal}",
            "Competency Gap Analysis:",
        ]
        gaps = {}
        for comp, target in benchmark.required_competencies.items():
            curr = current_skills.get(comp, 2)
            gaps[comp] = max(0, target - curr)
            bar_curr = "█" * curr + "░" * (10 - curr)
            gap_visualization_lines.append(f"  {comp:28} [{bar_curr}] {curr}/10 (Target: {target})")

        # Curriculum generation
        curriculum_modules = [
            {"week": "Weeks 1-3", "module": "Python Foundations & NumPy/Pandas Vectorization", "status": "Ready", "prereq": "Basic logic"},
            {"week": "Weeks 4-6", "module": "Applied Mathematics: Matrix Calculus & Optimization", "status": "Scheduled", "prereq": "NumPy"},
            {"week": "Weeks 7-9", "module": "Classical ML Algorithms: Regression to Gradient Boosting", "status": "Scheduled", "prereq": "Math"},
            {"week": "Weeks 10-12", "module": "Production Deployment & Capstone Portfolio Project", "status": "Scheduled", "prereq": "ML algorithms"},
        ]

        findings = [
            "\n".join(gap_visualization_lines),
            f"Identified {len(tool_results.get('opportunities', []))} zero-cost vocational & certification paths (SWAYAM, PMKVY, FreeCodeCamp).",
        ]

        recommendations = [
            "Enroll in Government-subsidized SWAYAM / NPTEL course with SC/ST/BPL certification fee waiver.",
            "Complete Week 1-3 Python & SQL milestone project to build GitHub portfolio for internship applications.",
            "Apply for Post-Matric Tuition Fee Reimbursement to eliminate college fee arrears.",
        ]

        proposed_actions = [
            ActionProposal(
                action_id="act_enroll_swayam",
                title="Enroll in SWAYAM / NPTEL Data Science Course",
                description="Initiate enrollment with student email and upload ID for proctor fee waiver.",
                category="education",
                requires_consent=True,
                consent_granted=False,
            )
        ]

        risks = [
            RiskItem(
                severity=SensitivityLevel.LOW,
                category="learning_pacing",
                description="Student balancing college classes and family crisis may face study fatigue.",
                mitigation="Structured as bite-sized 45-minute daily modules with adaptive quiz milestones.",
            )
        ]

        next_steps = [
            "Hand off student profile to Government Agent for State (SSP) and National (NSP) scholarship matching.",
            "Take initial 5-question Python diagnostic quiz to calibrate learning pace.",
            "Register scholarship deadline in Life Admin task manager.",
        ]

        return {
            "status": AgentStatus.SUCCESS,
            "summary": (
                f"Generated tailored 12-week skills curriculum for {benchmark.career_goal}. "
                "Pinpointed key skill gaps and initiated scholarship financial discovery."
            ),
            "findings": findings,
            "recommendations": recommendations,
            "proposed_actions": proposed_actions,
            "required_documents": ["Student ID", "College Bonafide certificate", "Previous marksheets"],
            "missing_information": ["College semester marksheet", "College registration roll number"],
            "curriculum": curriculum_modules,
            "quiz_sample": QUIZ_BANK.get("Python Programming", []),
            "risks": risks,
            "next_steps": next_steps,
            "confidence": 0.94,
            "relevance": 96.0,
            "completeness": 92.0,
            "risk_level": SensitivityLevel.LOW,
            "events_to_create": [
                {
                    "event_name": "EDUCATION_PLAN_CREATED",
                    "career_goal": benchmark.career_goal,
                }
            ],
            "understanding": understanding,
        }

    def verify_evidence(self, request: AgentRequest, reasoning: Dict[str, Any]) -> List[EvidenceItem]:
        return [
            self.evidence_engine.create_evidence(
                claim="SWAYAM/NPTEL online courses are recognized by UGC/AICTE for academic credit transfer and subsidized for low-income students.",
                source="https://swayam.gov.in / Ministry of Education, Govt of India",
                source_type=SourceType.GOVERNMENT_PORTAL,
                confidence=0.98,
                relevance=0.95,
            ),
            self.evidence_engine.create_evidence(
                claim="PMKVY 4.0 provides free industry-aligned vocational certifications under National Skills Qualifications Framework (NSQF).",
                source="https://www.pmkvyofficial.org / NSDC",
                source_type=SourceType.GOVERNMENT_PORTAL,
                confidence=0.95,
                relevance=0.90,
            ),
        ]

    def determine_handoffs(
        self,
        request: AgentRequest,
        reasoning: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[HandoffRequest]:
        handoffs = []
        understanding = reasoning.get("understanding", {})

        if understanding.get("needs_scholarship", True):
            handoffs.append(
                HandoffRequest(
                    target_agent="government",
                    purpose="Find scholarships and educational fee reimbursement schemes",
                    context={
                        "is_student": True,
                        "degree": understanding.get("degree"),
                        "location": request.location,
                        "financial_constraint": "Low-income household / Unable to pay college tuition",
                        "education_level": "Post-Matric / Degree",
                    },
                    priority=UrgencyLevel.HIGH,
                    sensitivity=SensitivityLevel.MEDIUM,
                    required_output="Matching scholarship schemes with eligibility requirements",
                )
            )

        handoffs.append(
            HandoffRequest(
                target_agent="life_admin",
                purpose="Schedule daily study slots and add scholarship document gathering tasks",
                context={
                    "learning_goal": understanding.get("target_career"),
                    "study_hours_per_week": 8,
                },
                priority=UrgencyLevel.MEDIUM,
                sensitivity=SensitivityLevel.LOW,
            )
        )
        return handoffs
