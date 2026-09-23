"""Tests for Shared Safety Engine, Evidence Verification, and Tool Gateway RBAC.

Implements Section 3, 6, 7, and 10 of BUILD FOR BILLIONS.
"""

import pytest
from jeevanos.shared.context_graph import UserContextGraph
from jeevanos.shared.tool_gateway import ToolGateway
from jeevanos.shared.safety import SafetyEngine
from jeevanos.shared.evidence import EvidenceEngine
from jeevanos.shared.schemas import ActionProposal, SourceType


def test_context_graph_rbac():
    graph = UserContextGraph(user_id="u_rbac_1")
    graph.identity = {"name": "Test User"}
    graph.finance = {"monthly_income": 50000, "debt_obligations": 20000}
    graph.healthcare = {"condition": "Hypertension", "treatment_category": "Cardio"}

    # Healthcare agent should NOT access finance section
    health_ctx = graph.get_authorized_context("healthcare")
    assert "healthcare" in health_ctx
    assert "finance" not in health_ctx

    # Finance agent should NOT access healthcare clinical section
    fin_ctx = graph.get_authorized_context("finance")
    assert "finance" in fin_ctx
    assert "healthcare" not in fin_ctx


def test_tool_gateway_rbac_enforcement():
    gateway = ToolGateway()
    gateway.register_tool("dummy_finance_tool", "calculator", lambda: "calc_ok")
    gateway.register_tool("dummy_health_tool", "search", lambda: "search_ok")

    # Finance agent can execute calculator
    res = gateway.execute("finance", "dummy_finance_tool")
    assert res == "calc_ok"

    # Healthcare agent is NOT authorized to execute calculator/financial tools
    with pytest.raises(PermissionError) as exc_info:
        gateway.execute("healthcare", "dummy_finance_tool")
    assert "SECURITY VIOLATION" in str(exc_info.value)


def test_safety_emergency_guardrail():
    safety = SafetyEngine()
    assessment = safety.assess_emergency("Patient has acute severe chest pain and cannot breathe")

    assert assessment is not None
    assert assessment["is_emergency"] is True
    assert assessment["emergency_numbers"]["Ambulance / Medical Emergency"] == "108"
    assert "NOT provide diagnostic advice" in assessment["advisory"]


def test_human_consent_gate():
    safety = SafetyEngine()
    action = ActionProposal(
        action_id="act_submit_001",
        title="Submit Government Scheme Application",
        description="Transmits citizen credentials to government API",
        category="government_submission",
        requires_consent=True,
    )

    # Initial check should indicate consent is required and not yet granted
    check = safety.evaluate_action_safety(action, user_consent_scope=[])
    assert check["requires_consent"] is True
    assert check["can_execute"] is False

    # Grant consent
    safety.grant_consent("act_submit_001")
    check_after = safety.evaluate_action_safety(action, user_consent_scope=[])
    assert check_after["consent_granted"] is True
    assert check_after["can_execute"] is True


def test_evidence_engine_weighting():
    engine = EvidenceEngine()
    ev1 = engine.create_evidence(
        claim="Claim A",
        source="Karnataka Gazette",
        source_type=SourceType.OFFICIAL_GAZETTE,
        confidence=0.9,
    )
    ev2 = engine.create_evidence(
        claim="Claim B",
        source="User statement",
        source_type=SourceType.USER_INPUT,
        confidence=0.9,
    )

    # Official Gazette should receive higher confidence adjustment than unverified user input
    assert ev1.confidence > ev2.confidence
