"""LangGraph Multi-Agent Orchestrator for JeevanOS.

Maps the 6 domain agents (Healthcare, Education, Government, Finance,
Accessibility, Life Admin) as LangGraph StateGraph nodes with the same
tier-based DAG execution logic used by the native JeevanOrchestrator.

Supports:
  - Parallel fan-out for Tier 1 agents (healthcare, education, finance)
  - Sequential chaining (Government → Life Admin → Accessibility)
  - Typed state flowing between nodes
  - LLM-enhanced reasoning via OpenRouter when configured
  - Graceful rule-based fallback when no API key is present
"""

from __future__ import annotations

import uuid
import logging
from typing import Any, Dict, List, Optional, TypedDict, Annotated
from operator import add

from langgraph.graph import StateGraph, START, END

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
from jeevanos.shared.tool_gateway import get_shared_tool_gateway
from jeevanos.shared.evidence import EvidenceEngine
from jeevanos.shared.safety import SafetyEngine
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

logger = logging.getLogger("jeevanos.langgraph")


# ---------------------------------------------------------------------------
# Typed State for the LangGraph execution
# ---------------------------------------------------------------------------

def _merge_dicts(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two dicts, b overwrites a."""
    merged = {**a}
    merged.update(b)
    return merged


class JeevanOSState(TypedDict, total=False):
    """Typed state dict flowing through the LangGraph agent graph."""
    # Input fields
    user_message: str
    user_id: str
    session_id: str
    task_id: str
    language: str
    location: str
    accessibility_preferences: Dict[str, Any]
    active_goals: List[str]

    # Routing
    selected_agents: List[str]
    dag_plan: Dict[str, Any]

    # Agent results - using Annotated with merge reducer for parallel updates
    agent_responses: Annotated[Dict[str, Any], _merge_dicts]
    shared_findings: Annotated[Dict[str, Any], _merge_dicts]

    # Orchestration output
    conflicts: List[Dict[str, Any]]
    master_scorecard: Dict[str, Any]
    unified_summary: str
    action_tasks: List[Any]
    accessibility_adaptation: Dict[str, Any]
    why_trace: Annotated[List[str], add]
    visual_trace_mermaid: str


# ---------------------------------------------------------------------------
# LangGraph Orchestrator
# ---------------------------------------------------------------------------

class LangGraphOrchestrator:
    """Orchestrates JeevanOS agents using LangGraph StateGraph.

    This is the LangGraph-native equivalent of JeevanOrchestrator. It
    compiles a StateGraph where each domain agent is a node, connected
    via conditional edges that replicate the existing tier logic.
    """

    def __init__(self):
        self.tool_gateway = get_shared_tool_gateway()
        self.safety_engine = SafetyEngine()
        self.evidence_engine = EvidenceEngine()
        self._user_memories: Dict[str, MemorySystem] = {}

        # Instantiate agents
        self.agents = {
            "healthcare": HealthcareAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "education": EducationAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "government": GovernmentAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "finance": FinancialAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "accessibility": AccessibilityAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
            "life_admin": LifeAdminAgent(tool_gateway=self.tool_gateway, safety_engine=self.safety_engine),
        }

        # Build and compile the graph once
        self._compiled_graph = self._build_graph()

    def get_user_memory(self, user_id: str) -> MemorySystem:
        if user_id not in self._user_memories:
            self._user_memories[user_id] = MemorySystem(user_id=user_id)
        return self._user_memories[user_id]

    # -----------------------------------------------------------------------
    # Node functions  — each wraps a domain agent's process() lifecycle
    # -----------------------------------------------------------------------

    def _make_agent_request(self, state: Dict[str, Any], context_graph: UserContextGraph) -> AgentRequest:
        """Builds an AgentRequest from current graph state."""
        return AgentRequest(
            task_id=state.get("task_id", "task_unknown"),
            user_id=state.get("user_id", "citizen_001"),
            session_id=state.get("session_id", "sess_unknown"),
            user_message=state["user_message"],
            location=state.get("location", "Bengaluru, Karnataka"),
            language=state.get("language", "en"),
            accessibility_preferences=state.get("accessibility_preferences", {}),
            active_goals=state.get("active_goals", []),
            known_context={
                **context_graph.identity,
                **state.get("shared_findings", {}),
            },
            budget=context_graph.finance.get("budget", 0.0),
            urgency=UrgencyLevel.HIGH if "urgent" in state["user_message"].lower() else UrgencyLevel.MEDIUM,
        )

    def _run_agent_node(self, agent_name: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Executes a single agent and returns state updates."""
        agent = self.agents[agent_name]
        context_graph = self._build_default_context_graph(
            state.get("user_id", "citizen_001"),
            state.get("language", "en"),
        )
        request = self._make_agent_request(state, context_graph)

        response = agent.process(request=request, context_graph=context_graph)

        return {
            "agent_responses": {agent_name: response.model_dump()},
            "shared_findings": {
                f"{agent_name}_summary": response.summary,
                f"{agent_name}_findings": response.findings,
            },
            "why_trace": [f"[LangGraph] Node '{agent_name}' completed: {response.summary[:80]}..."],
        }

    # Individual node functions (LangGraph requires callables)
    def _node_healthcare(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("healthcare", state)

    def _node_education(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("education", state)

    def _node_finance(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("finance", state)

    def _node_government(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("government", state)

    def _node_life_admin(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("life_admin", state)

    def _node_accessibility(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_agent_node("accessibility", state)

    def _node_route(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Entry node: runs intent routing and DAG planning."""
        user_message = state["user_message"]

        # Build context graph for routing
        context_graph = self._build_default_context_graph(
            state.get("user_id", "citizen_001"),
            state.get("language", "en"),
        )

        selected_agents = IntentRouter.classify_intents(user_message, context_graph.model_dump())
        router_reasons = IntentRouter.get_routing_rationale(user_message, selected_agents)
        dag_plan = DAGExecutionPlanner.build_execution_dag(selected_agents)

        return {
            "selected_agents": selected_agents,
            "dag_plan": {
                "tiers": dag_plan["tiers"],
                "mermaid": dag_plan["mermaid"],
                "is_parallel": dag_plan["is_parallel"],
                "total_nodes": dag_plan["total_nodes"],
            },
            "visual_trace_mermaid": dag_plan["mermaid"],
            "why_trace": [
                f"[LangGraph] Routed to agents: {selected_agents}",
                *router_reasons,
            ],
        }

    def _node_aggregate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Final aggregation node: conflict resolution, scorecard, summary."""
        agent_responses_raw = state.get("agent_responses", {})

        # Rebuild AgentResponse objects for conflict resolution
        agent_responses = {}
        all_evidence = []
        for name, resp_data in agent_responses_raw.items():
            if isinstance(resp_data, dict):
                try:
                    resp = AgentResponse(**resp_data)
                except Exception:
                    resp = AgentResponse(
                        task_id=resp_data.get("task_id", "unknown"),
                        agent_name=name,
                        summary=resp_data.get("summary", ""),
                    )
            else:
                resp = resp_data
            agent_responses[name] = resp
            all_evidence.extend(resp.evidence)

        # Conflict resolution
        conflicts = ConflictResolver.resolve_conflicts(agent_responses)

        # Master scorecard
        master_scorecard = self._compute_master_scorecard(agent_responses, all_evidence)

        # Extract tasks
        tasks_list = []
        for resp in agent_responses.values():
            if resp.agent_name == "life_admin":
                tasks_list.extend([t.model_dump() for t in resp.tasks])

        # Accessibility adaptation
        acc_resp = agent_responses.get("accessibility")
        acc_view = {
            "language": state.get("language", "en"),
            "translated_content": acc_resp.findings if acc_resp else [],
            "low_bandwidth_payload": acc_resp.summary if acc_resp else "",
        }

        unified_summary = (
            f"[LangGraph] JeevanOS coordinated {len(agent_responses)} agents. "
            f"Generated verified healthcare, education, and financial welfare recommendations "
            f"with structured tasks and human consent gates."
        )

        return {
            "conflicts": conflicts.get("resolutions", []),
            "master_scorecard": master_scorecard.model_dump(),
            "unified_summary": unified_summary,
            "action_tasks": tasks_list,
            "accessibility_adaptation": acc_view,
            "why_trace": [
                f"[LangGraph] Aggregation complete. {len(conflicts.get('resolutions', []))} conflicts resolved.",
            ],
        }

    # -----------------------------------------------------------------------
    # Conditional routing edges
    # -----------------------------------------------------------------------

    def _route_after_routing(self, state: Dict[str, Any]) -> List[str]:
        """After routing node, fan-out to selected tier-1 agents."""
        selected = state.get("selected_agents", [])
        tier_1 = [a for a in selected if a in {"healthcare", "education", "finance"}]

        if tier_1:
            return tier_1
        elif "government" in selected:
            return ["government"]
        elif "life_admin" in selected:
            return ["life_admin"]
        elif "accessibility" in selected:
            return ["accessibility"]
        return ["aggregate"]

    def _route_after_tier1(self, state: Dict[str, Any]) -> str:
        """After tier-1 agents, route to government if selected, else life_admin."""
        selected = state.get("selected_agents", [])
        if "government" in selected:
            return "government"
        elif "life_admin" in selected:
            return "life_admin"
        elif "accessibility" in selected:
            return "accessibility"
        return "aggregate"

    def _route_after_government(self, state: Dict[str, Any]) -> str:
        selected = state.get("selected_agents", [])
        if "life_admin" in selected:
            return "life_admin"
        elif "accessibility" in selected:
            return "accessibility"
        return "aggregate"

    def _route_after_life_admin(self, state: Dict[str, Any]) -> str:
        selected = state.get("selected_agents", [])
        if "accessibility" in selected:
            return "accessibility"
        return "aggregate"

    # -----------------------------------------------------------------------
    # Graph construction
    # -----------------------------------------------------------------------

    def _build_graph(self) -> Any:
        """Constructs and compiles the LangGraph StateGraph."""
        graph = StateGraph(JeevanOSState)

        # Add all nodes
        graph.add_node("route", self._node_route)
        graph.add_node("healthcare", self._node_healthcare)
        graph.add_node("education", self._node_education)
        graph.add_node("finance", self._node_finance)
        graph.add_node("government", self._node_government)
        graph.add_node("life_admin", self._node_life_admin)
        graph.add_node("accessibility", self._node_accessibility)
        graph.add_node("aggregate", self._node_aggregate)

        # Entry edge
        graph.add_edge(START, "route")

        # After routing → fan-out to tier 1 agents
        graph.add_conditional_edges(
            "route",
            self._route_after_routing,
            {
                "healthcare": "healthcare",
                "education": "education",
                "finance": "finance",
                "government": "government",
                "life_admin": "life_admin",
                "accessibility": "accessibility",
                "aggregate": "aggregate",
            }
        )

        # After tier-1 agents → sequential chain
        for agent_name in ["healthcare", "education", "finance"]:
            graph.add_conditional_edges(
                agent_name,
                self._route_after_tier1,
                {
                    "government": "government",
                    "life_admin": "life_admin",
                    "accessibility": "accessibility",
                    "aggregate": "aggregate",
                }
            )

        # Government → Life Admin or Accessibility or Aggregate
        graph.add_conditional_edges(
            "government",
            self._route_after_government,
            {
                "life_admin": "life_admin",
                "accessibility": "accessibility",
                "aggregate": "aggregate",
            }
        )

        # Life Admin → Accessibility or Aggregate
        graph.add_conditional_edges(
            "life_admin",
            self._route_after_life_admin,
            {
                "accessibility": "accessibility",
                "aggregate": "aggregate",
            }
        )

        # Accessibility → Aggregate
        graph.add_edge("accessibility", "aggregate")

        # Aggregate → END
        graph.add_edge("aggregate", END)

        return graph.compile()

    # -----------------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------------

    def execute_request(
        self,
        user_message: str,
        user_id: str = "citizen_001",
        session_id: Optional[str] = None,
        language: str = "en",
        accessibility_preferences: Optional[Dict[str, Any]] = None,
        active_goals: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Execute the full LangGraph agent pipeline.

        Returns a dict matching OrchestratorResult fields.
        """
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        session_id = session_id or f"sess_{uuid.uuid4().hex[:6]}"
        memory = self.get_user_memory(user_id)
        memory.add_turn(sender="user", message=user_message)

        initial_state: Dict[str, Any] = {
            "user_message": user_message,
            "user_id": user_id,
            "session_id": session_id,
            "task_id": task_id,
            "language": language,
            "location": "Bengaluru, Karnataka",
            "accessibility_preferences": accessibility_preferences or {},
            "active_goals": active_goals or [],
            "agent_responses": {},
            "shared_findings": {},
            "why_trace": [f"[LangGraph] Orchestrator received: '{user_message}'"],
        }

        # Execute the compiled graph
        result = self._compiled_graph.invoke(initial_state)

        return {
            "task_id": task_id,
            "user_id": user_id,
            "session_id": session_id,
            "user_message": user_message,
            "selected_agents": result.get("selected_agents", []),
            "dag_plan": result.get("dag_plan", {}),
            "agent_responses": result.get("agent_responses", {}),
            "master_scorecard": result.get("master_scorecard", {}),
            "unified_summary": result.get("unified_summary", ""),
            "action_tasks": result.get("action_tasks", []),
            "accessibility_adaptation": result.get("accessibility_adaptation", {}),
            "conflicts_resolved": result.get("conflicts", []),
            "why_trace": result.get("why_trace", []),
            "visual_trace_mermaid": result.get("visual_trace_mermaid", ""),
            "framework": "langgraph",
        }

    # -----------------------------------------------------------------------
    # Helpers (mirrored from JeevanOrchestrator)
    # -----------------------------------------------------------------------

    def _compute_master_scorecard(
        self,
        agent_responses: Dict[str, AgentResponse],
        all_evidence: List[EvidenceItem],
    ) -> AgentScorecard:
        if not agent_responses:
            return AgentScorecard()

        avg_rel = sum(r.scorecard.relevance for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        avg_conf = sum(r.scorecard.confidence for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        avg_comp = sum(r.scorecard.completeness for r in agent_responses.values() if r.scorecard) / len(agent_responses)
        ev_score = EvidenceEngine.evaluate_evidence_chain(all_evidence)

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
        graph.add_document("Aadhaar", status="AVAILABLE")
        graph.add_document("Student ID", status="AVAILABLE")
        graph.add_document("Ration card", status="AVAILABLE", metadata={"type": "BPL"})
        graph.add_document("Income certificate", status="NOT_AVAILABLE")
        return graph
