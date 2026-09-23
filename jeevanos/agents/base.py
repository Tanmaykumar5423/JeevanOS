"""Abstract Base Agent implementing the Standard Agent Lifecycle State Machine.

Follows Section 1, 13, and 23 of BUILD FOR BILLIONS:
INPUT -> UNDERSTAND -> PLAN -> RETRIEVE / USE TOOLS -> REASON -> VERIFY -> PRODUCE RESULT -> HAND OFF.
"""

from __future__ import annotations

import abc
import logging
from typing import Any, Dict, List, Optional
from jeevanos.shared.schemas import (
    AgentRequest,
    AgentResponse,
    AgentScorecard,
    AgentStatus,
    EvidenceItem,
    HandoffRequest,
    RiskItem,
    SensitivityLevel,
    UrgencyLevel,
)
from jeevanos.shared.context_graph import UserContextGraph
from jeevanos.shared.tool_gateway import ToolGateway, get_shared_tool_gateway
from jeevanos.shared.evidence import EvidenceEngine
from jeevanos.shared.safety import SafetyEngine

logger = logging.getLogger("jeevanos.agent")


class BaseAgent(abc.ABC):
    """Base class for all domain agents enforcing contracts, lifecycle, and safety."""

    def __init__(
        self,
        agent_name: str,
        tool_gateway: Optional[ToolGateway] = None,
        safety_engine: Optional[SafetyEngine] = None,
    ):
        self.agent_name = agent_name
        self.state = "IDLE"
        self.tool_gateway = tool_gateway or get_shared_tool_gateway()
        self.safety_engine = safety_engine or SafetyEngine()
        self.evidence_engine = EvidenceEngine()

    def process(
        self,
        request: AgentRequest,
        context_graph: UserContextGraph
    ) -> AgentResponse:
        """Executes the full agent lifecycle state machine."""
        self.state = "RECEIVE"
        why_trace: List[str] = [f"Agent '{self.agent_name}' received task {request.task_id}"]

        try:
            # Step 1: Read authorized context only
            authorized_context = context_graph.get_authorized_context(self.agent_name)
            why_trace.append(f"Accessed authorized context keys: {list(authorized_context.keys())}")

            # Step 2: Understand
            self.state = "UNDERSTAND"
            understanding = self.understand(request, authorized_context)
            why_trace.append(f"Understanding: {understanding.get('summary', 'Analyzed intent')}")

            # Step 3: Plan
            self.state = "PLAN"
            plan = self.plan(request, understanding, authorized_context)
            why_trace.append(f"Plan formulated with {len(plan.get('steps', []))} steps")

            # Step 4: Act (Execute tools via gateway)
            self.state = "ACT"
            tool_results = self.execute_plan(request, plan, authorized_context)
            why_trace.append(f"Executed {len(tool_results)} tool actions via ToolGateway")

            # Step 5: Observe & Reason
            self.state = "OBSERVE"
            reasoning_result = self.reason(request, understanding, tool_results, authorized_context)

            # Step 6: Verify (Evidence grounding)
            self.state = "VERIFY"
            evidence_items = self.verify_evidence(request, reasoning_result)
            scorecard = self.compute_scorecard(request, reasoning_result, evidence_items)

            # Step 7: Produce Result
            self.state = "PRODUCE_RESULT"
            handoffs = self.determine_handoffs(request, reasoning_result, authorized_context)

            response = self.build_response(
                request=request,
                reasoning=reasoning_result,
                evidence=evidence_items,
                scorecard=scorecard,
                handoffs=handoffs,
                why_trace=why_trace,
            )

            self.state = "IDLE"
            return response

        except Exception as e:
            logger.exception(f"Error in agent '{self.agent_name}': {e}")
            self.state = "FAILURE"
            why_trace.append(f"Encountered error: {str(e)}")
            return AgentResponse(
                task_id=request.task_id,
                agent_name=self.agent_name,
                status=AgentStatus.FAILED,
                summary=f"Agent '{self.agent_name}' encountered an execution error: {str(e)}",
                findings=[f"Failed at state: {self.state}"],
                confidence=0.0,
                why_trace=why_trace,
            )

    @abc.abstractmethod
    def understand(self, request: AgentRequest, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extracts domain requirements, intent, and constraints."""
        pass

    @abc.abstractmethod
    def plan(self, request: AgentRequest, understanding: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Formulates domain-specific actions and tool inquiries."""
        pass

    @abc.abstractmethod
    def execute_plan(self, request: AgentRequest, plan: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Invokes tools via ToolGateway and aggregates observations."""
        pass

    @abc.abstractmethod
    def reason(
        self,
        request: AgentRequest,
        understanding: Dict[str, Any],
        tool_results: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Synthesizes observations into domain findings, recommendations, and actions."""
        pass

    @abc.abstractmethod
    def verify_evidence(self, request: AgentRequest, reasoning: Dict[str, Any]) -> List[EvidenceItem]:
        """Grounds claims in authoritative sources."""
        pass

    @abc.abstractmethod
    def determine_handoffs(
        self,
        request: AgentRequest,
        reasoning: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[HandoffRequest]:
        """Identifies collaborative handoffs to other specialized agents."""
        pass

    def compute_scorecard(
        self,
        request: AgentRequest,
        reasoning: Dict[str, Any],
        evidence: List[EvidenceItem]
    ) -> AgentScorecard:
        """Calculates Agent Scorecard based on Section 18."""
        ev_score = EvidenceEngine.evaluate_evidence_chain(evidence)
        confidence = reasoning.get("confidence", 0.85) * 100.0
        relevance = reasoning.get("relevance", 90.0)
        completeness = reasoning.get("completeness", 85.0)

        urgency = request.urgency
        risk = reasoning.get("risk_level", SensitivityLevel.LOW)

        return AgentScorecard(
            relevance=min(100.0, max(0.0, relevance)),
            evidence=ev_score,
            confidence=min(100.0, max(0.0, confidence)),
            urgency=urgency,
            risk=risk,
            completeness=min(100.0, max(0.0, completeness)),
        )

    def build_response(
        self,
        request: AgentRequest,
        reasoning: Dict[str, Any],
        evidence: List[EvidenceItem],
        scorecard: AgentScorecard,
        handoffs: List[HandoffRequest],
        why_trace: List[str],
    ) -> AgentResponse:
        """Packages results into standard AgentResponse contract."""
        return AgentResponse(
            task_id=request.task_id,
            agent_name=self.agent_name,
            status=reasoning.get("status", AgentStatus.SUCCESS),
            summary=reasoning.get("summary", ""),
            findings=reasoning.get("findings", []),
            recommendations=reasoning.get("recommendations", []),
            proposed_actions=reasoning.get("proposed_actions", []),
            required_documents=reasoning.get("required_documents", []),
            missing_information=reasoning.get("missing_information", []),
            evidence=evidence,
            confidence=round(scorecard.confidence / 100.0, 2),
            scorecard=scorecard,
            risks=reasoning.get("risks", []),
            tasks=reasoning.get("tasks", []),
            next_steps=reasoning.get("next_steps", []),

            handoff_to=handoffs,
            events_to_create=reasoning.get("events_to_create", []),
            why_trace=why_trace,
        )
