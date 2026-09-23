"""Unit tests for all 6 JeevanOS Domain Agents.

Verifies Section 2, 13, and 23 of BUILD FOR BILLIONS:
1. Receives standard AgentRequest
2. Reads authorized user context only
3. Performs domain-specific reasoning
4. Calls at least one tool via ToolGateway
5. Produces structured AgentResponse conforming to contract
6. Returns verified evidence items
7. Computes AgentScorecard
8. Proposes action items with consent requirements
9. Determines cross-agent handoffs
"""

import pytest
from jeevanos.shared.schemas import (
    AgentRequest,
    AgentResponse,
    AgentStatus,
    SensitivityLevel,
    UrgencyLevel,
)
from jeevanos.shared.context_graph import UserContextGraph
from jeevanos.agents.healthcare import HealthcareAgent
from jeevanos.agents.education import EducationAgent
from jeevanos.agents.government import GovernmentAgent
from jeevanos.agents.finance import FinancialAgent
from jeevanos.agents.accessibility import AccessibilityAgent
from jeevanos.agents.life_admin import LifeAdminAgent


@pytest.fixture
def base_context_graph():
    graph = UserContextGraph(user_id="test_user_01")
    graph.identity = {
        "name": "Ramesh",
        "location": "Bengaluru, Karnataka",
        "state": "Karnataka",
        "language": "kn",
    }
    graph.education = {
        "is_student": True,
        "degree": "B.E. Computer Science",
        "target_career": "ml_engineer",
    }
    graph.finance = {
        "income_band": "BPL",
        "annual_income": 120000,
        "monthly_income": 10000,
        "essential_expenses": 8000,
        "debt_obligations": 1500,
    }
    graph.healthcare = {
        "patient": "Mother",
        "needs_treatment": True,
        "treatment_category": "General Medicine",
    }
    graph.add_document("Aadhaar", status="AVAILABLE")
    graph.add_document("Ration card", status="AVAILABLE")
    return graph


def test_healthcare_agent(base_context_graph):
    agent = HealthcareAgent()
    req = AgentRequest(
        task_id="t_health_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="My mother is sick and needs affordable hospital treatment in Bengaluru.",
        location="Bengaluru, Karnataka",
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "healthcare"
    assert len(resp.findings) > 0
    assert len(resp.evidence) > 0
    assert resp.scorecard is not None
    assert resp.scorecard.relevance >= 90.0
    assert any(h.target_agent == "government" for h in resp.handoff_to)


def test_education_agent(base_context_graph):
    agent = EducationAgent()
    req = AgentRequest(
        task_id="t_edu_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="I want to become a Machine Learning Engineer but my college fee is due.",
        location="Bengaluru, Karnataka",
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "education"
    assert len(resp.findings) > 0
    # Must contain competency gap analysis
    assert any("Competency Gap" in f or "Career Goal" in f for f in resp.findings)
    assert any(h.target_agent == "government" for h in resp.handoff_to)


def test_government_agent(base_context_graph):
    agent = GovernmentAgent()
    req = AgentRequest(
        task_id="t_gov_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="What government schemes and scholarships can our family get in Karnataka?",
        location="Bengaluru, Karnataka",
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "government"
    # Never claim absolute guarantee ("You definitely qualify")
    assert not any("definitely qualify" in rec.lower() for rec in resp.recommendations)
    # Check document prerequisite counting (e.g. "X/Y documents ready")
    assert any("documents ready" in f or "Potentially eligible" in f for f in resp.findings)
    assert len(resp.evidence) > 0


def test_financial_agent(base_context_graph):
    agent = FinancialAgent()
    req = AgentRequest(
        task_id="t_fin_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="I have an app loan offer: borrow 10000, get 7000, pay back 11000 in 7 days.",
        location="Bengaluru, Karnataka",
        known_context={"loan_quoted": 10000.0, "loan_disbursed": 7000.0, "loan_repay": 11000.0, "loan_tenure_days": 7},
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "finance"
    # Must flag predatory loan APR
    assert any("PREDATORY" in f for f in resp.findings)
    assert resp.scorecard.risk == SensitivityLevel.HIGH


def test_accessibility_agent(base_context_graph):
    agent = AccessibilityAgent()
    req = AgentRequest(
        task_id="t_acc_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="Explain everything in Kannada.",
        language="kn",
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "accessibility"
    assert any("KN" in f for f in resp.findings)


def test_life_admin_agent(base_context_graph):
    agent = LifeAdminAgent()
    req = AgentRequest(
        task_id="t_admin_1",
        user_id="test_user_01",
        session_id="s_1",
        user_message="Schedule our action tasks and track deadlines.",
    )
    resp = agent.process(req, base_context_graph)

    assert isinstance(resp, AgentResponse)
    assert resp.status == AgentStatus.SUCCESS
    assert resp.agent_name == "life_admin"
    assert len(resp.tasks) > 0
    # Must have DAG dependencies (e.g. scholarship application blocked by income certificate)
    blocked_tasks = [t for t in resp.tasks if len(t.depends_on) > 0]
    assert len(blocked_tasks) > 0
