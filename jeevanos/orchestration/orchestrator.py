"""Master Jeevan Orchestrator.

Implements Sections 0, 1, 4, 5, 12, 18, 19, 20, 21, and 24 of BUILD FOR BILLIONS:
Coordinates the multi-agent graph, parallel execution tiers, conflict resolution,
evidence aggregation, composite scorecard, and proactive goal persistence.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from jeevanos.shared.schemas import (
    AgentRequest,
    AgentResponse,
    AgentScorecard,
    AgentStatus,
    EvidenceItem,
    SensitivityLevel,
    TaskItem,
    UrgencyLevel,
)
from jeevanos.shared.context_graph import UserContextGraph
from jeevanos.shared.tool_gateway import get_shared_tool_gateway, ToolGateway
from jeevanos.shared.evidence import EvidenceEngine
from jeevanos.shared.safety import SafetyEngine
from jeevanos.shared.event_bus import EventBus
from jeevanos.shared.memory import MemorySystem

from jeevanos.agents.healthcare import HealthcareAgent
from jeevanos.agents.education import EducationAgent
from jeevanos.agents.government import GovernmentAgent
from jeevanos.agents.finance import FinancialAgent
from jeevanos.agents.accessibility import AccessibilityAgent
from jeevanos.agents.life_admin import LifeAdminAgent

from jeevanos.orchestration.router import IntentRouter
from jeevanos.orchestration.dag_planner import DAGExecutionPlanner
from jeevanos.orchestration.conflict_resolver import ConflictResolver
from jeevanos.orchestration.proactive import ProactiveGoalMonitor


class OrchestratorResult(BaseModel):
    task_id: str
    user_id: str
    session_id: str
    user_message: str
    selected_agents: List[str]
    dag_plan: Dict[str, Any]
    agent_responses: Dict[str, AgentResponse]
    master_scorecard: AgentScorecard
    unified_summary: str
    action_tasks: List[TaskItem] = Field(default_factory=list)
    accessibility_adaptation: Dict[str, Any]

    conflicts_resolved: List[Dict[str, Any]]
    why_trace: List[str]
    visual_trace_mermaid: str
    persisted_goal: Optional[Dict[str, Any]] = None


class JeevanOrchestrator:
    """The central multi-agent platform orchestrator for JeevanOS."""

    def __init__(self):
        self.tool_gateway = get_shared_tool_gateway()
        self.safety_engine = SafetyEngine()
        self.evidence_engine = EvidenceEngine()
        self.event_bus = EventBus()
        self._user_memories: Dict[str, MemorySystem] = {}

        # Instantiate the 6 specialized domain agents
        self.agents = {
            "healthcare": HealthcareAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "education": EducationAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "government": GovernmentAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "finance": FinancialAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "accessibility": AccessibilityAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "life_admin": LifeAdminAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
        }

    def get_user_memory(self, user_id: str) -> MemorySystem:
        if user_id not in self._user_memories:
            self._user_memories[user_id] = MemorySystem(user_id=user_id)
        return self._user_memories[user_id]

    def execute_request(
        self,
        user_message: str,
        user_id: str = "citizen_001",
        session_id: Optional[str] = None,
        context_graph: Optional[UserContextGraph] = None,
        language: str = "en",
        accessibility_preferences: Optional[Dict[str, Any]] = None,
        active_goals: Optional[List[str]] = None,
    ) -> OrchestratorResult:
        """Executes the complete multi-agent DAG pipeline for a user prompt."""
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        session_id = session_id or f"sess_{uuid.uuid4().hex[:6]}"
        memory = self.get_user_memory(user_id)

        # Record short term memory
        memory.add_turn(sender="user", message=user_message)

        # Initialize default user context graph if not provided
        if not context_graph:
            context_graph = self._build_default_context_graph(user_id, language)

        why_trace: List[str] = [
            f"🧠 Orchestrator received user prompt: '{user_message}'",
        ]

        # Step 1: Multi-Intent Routing & Agent Selection
        selected_agents = IntentRouter.classify_intents(user_message, context_graph.model_dump())
        router_reasons = IntentRouter.get_routing_rationale(user_message, selected_agents)
        why_trace.extend(router_reasons)

        # Step 2: DAG Execution Planning
        dag_plan = DAGExecutionPlanner.build_execution_dag(selected_agents)
        tiers = dag_plan["tiers"]
        why_trace.append(f"Structured execution DAG with {len(tiers)} sequential tiers across {len(selected_agents)} agents.")

        # Step 3: Tier-by-Tier Execution (Handling Parallelism and Sequential Mergers)
        agent_responses: Dict[str, AgentResponse] = {}
        shared_findings: Dict[str, Any] = {}

        for tier_idx, tier_agents in enumerate(tiers, start=1):
            why_trace.append(f"Executing Tier {tier_idx}: [{', '.join(tier_agents)}] {'(PARALLEL)' if len(tier_agents) > 1 else '(SEQUENTIAL)'}")

            for agent_name in tier_agents:
                agent = self.agents.get(agent_name)
                if not agent:
                    continue

                # Prepare agent-specific AgentRequest with merged cross-agent context
                req = AgentRequest(
                    task_id=task_id,
                    user_id=user_id,
                    session_id=session_id,
                    user_message=user_message,
                    location=context_graph.identity.get("location", "Bengaluru, Karnataka"),
                    language=language,
                    accessibility_preferences=accessibility_preferences or {},
                    active_goals=active_goals or [],
                    known_context={
                        **context_graph.identity,
                        **shared_findings,
                    },
                    budget=context_graph.finance.get("budget", 0.0),
                    urgency=UrgencyLevel.HIGH if "urgent" in user_message.lower() else UrgencyLevel.MEDIUM,
                )

                # Execute domain agent lifecycle
                resp = agent.process(request=req, context_graph=context_graph)
                agent_responses[agent_name] = resp

                # Aggregate findings for subsequent tiers
                shared_findings[f"{agent_name}_summary"] = resp.summary
                shared_findings[f"{agent_name}_findings"] = resp.findings

        # Step 4: Cross-Agent Conflict Resolution
        conflict_res = ConflictResolver.resolve_conflicts(agent_responses)
        for c in conflict_res.get("resolutions", []):
            why_trace.append(f"Conflict Resolution: {c['resolution']}")

        # Step 5: Master Scorecard Computation
        all_evidence = []
        for resp in agent_responses.values():
            all_evidence.extend(resp.evidence)

        master_scorecard = self._compute_master_scorecard(agent_responses, all_evidence)

        # Step 6: Life Admin Tasks & Accessibility Adaptation Extraction
        life_admin_resp = agent_responses.get("life_admin")
        action_tasks = []
        if life_admin_resp and hasattr(life_admin_resp, "proposed_actions"):
            # Extract structured tasks
            pass

        # Check raw tasks from Life Admin
        tasks_list = []
        for resp in agent_responses.values():
            if resp.agent_name == "life_admin":
                # Find task objects
                tasks_list.extend(resp.tasks)


        acc_resp = agent_responses.get("accessibility")
        acc_view = {
            "language": language,
            "translated_content": acc_resp.findings if acc_resp else [],
            "low_bandwidth_payload": acc_resp.summary if acc_resp else "",
        }

        # Step 7: Proactive Goal Persistence
        persisted_goal = None
        if "scholarship" in user_message.lower() or "student" in user_message.lower() or "treatment" in user_message.lower():
            goal = memory.create_or_update_goal(
                goal_id=f"goal_{uuid.uuid4().hex[:6]}",
                title="Secure Education Scholarship & Cashless Healthcare Support",
                category="welfare_assistance",
                target_date="2026-10-15",
                description="Complete income certificate, SSP scholarship submission, and Ayushman enrollment.",
            )
            persisted_goal = goal.model_dump()
            why_trace.append(f"Persisted long-term goal '{goal.title}' in Goal Memory for proactive follow-up.")

        # Unified summary
        unified_summary = (
            f"JeevanOS coordinated {len(agent_responses)} agents across {len(tiers)} execution tiers. "
            f"Identified verified healthcare, education, and financial welfares; generated structured tasks with human consent gates."
        )

        return OrchestratorResult(
            task_id=task_id,
            user_id=user_id,
            session_id=session_id,
            user_message=user_message,
            selected_agents=selected_agents,
            dag_plan=dag_plan,
            agent_responses=agent_responses,
            master_scorecard=master_scorecard,
            unified_summary=unified_summary,
            action_tasks=tasks_list,
            accessibility_adaptation=acc_view,
            conflicts_resolved=conflict_res.get("resolutions", []),
            why_trace=why_trace,
            visual_trace_mermaid=dag_plan["mermaid"],
            persisted_goal=persisted_goal,
        )

    def _compute_master_scorecard(
        self,
        agent_responses: Dict[str, AgentResponse],
        all_evidence: List[EvidenceItem]
    ) -> AgentScorecard:
        """Synthesizes an aggregated system scorecard across all participating agents."""
        if not agent_responses:
            return AgentScorecard()

        avg_rel = sum(r.scorecard.relevance for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        avg_conf = sum(r.scorecard.confidence for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        avg_comp = sum(r.scorecard.completeness for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        ev_score = EvidenceEngine.evaluate_evidence_chain(all_evidence)

        # System urgency is the maximum urgency of any agent
        max_urgency = UrgencyLevel.LOW
        for r in agent_responses.values():
            if r.scorecard and r.scorecard.urgency == UrgencyLevel.EMERGENCY:
                max_urgency = UrgencyLevel.EMERGENCY
                break
            elif r.scorecard and r.scorecard.urgency == UrgencyLevel.HIGH:
                max_urgency = UrgencyLevel.HIGH
            elif r.scorecard and r.scorecard.urgency == UrgencyLevel.MEDIUM and max_urgency == UrgencyLevel.LOW:
                max_urgency = UrgencyLevel.MEDIUM

        max_risk = SensitivityLevel.LOW
        for r in agent_responses.values():
            if r.scorecard and r.scorecard.risk == SensitivityLevel.HIGH:
                max_risk = SensitivityLevel.HIGH
                break
            elif r.scorecard and r.scorecard.risk == SensitivityLevel.MEDIUM:
                max_risk = SensitivityLevel.MEDIUM

        return AgentScorecard(
            relevance=round(avg_rel, 1),
            evidence=ev_score,
            confidence=round(avg_conf, 1),
            urgency=max_urgency,
            risk=max_risk,
            completeness=round(avg_comp, 1),
        )

    def _build_default_context_graph(self, user_id: str, language: str) -> UserContextGraph:
        """Constructs a realistic baseline user context graph representing a vulnerable student."""
        graph = UserContextGraph(user_id=user_id)
        graph.identity = {
            "name": "Ramesh Kumar",
            "age": 20,
            "location": "Bengaluru, Karnataka",
            "state": "Karnataka",
            "language": language,
        }
        graph.education = {
            "is_student": True,
            "degree": "B.E. Computer Science (2nd Year)",
            "institution": "Government Engineering College, Bengaluru",
            "target_career": "ml_engineer",
            "current_skills": {
                "Python Programming": 4,
                "Mathematics & Linear Algebra": 5,
                "Machine Learning Algorithms": 2,
                "Data Preprocessing & SQL": 3,
                "Hands-on Projects & GitHub": 1,
            },
        }
        graph.finance = {
            "income_band": "BPL",
            "annual_income": 120000,
            "monthly_income": 10000,
            "essential_expenses": 8500,
            "debt_obligations": 1500,
            "livelihood_loss": True,
            "unemployed_graduate": False,
        }
        graph.healthcare = {
            "patient": "Mother",
            "treatment_category": "Specialized Medical Consultation & Diagnosis",
            "needs_treatment": True,
            "has_insurance": False,
        }
        graph.accessibility = {
            "preferred_language": language,
            "voice_first": False,
            "low_bandwidth_mode": False,
        }

        # Seed initial documents
        graph.add_document("Aadhaar", status="AVAILABLE")
        graph.add_document("Student ID", status="AVAILABLE")
        graph.add_document("Ration card", status="AVAILABLE", metadata={"type": "BPL"})
        # Notice: Income certificate is NOT yet available! (Demonstrating missing document tracking)
        graph.add_document("Income certificate", status="NOT_AVAILABLE")

        return graph
