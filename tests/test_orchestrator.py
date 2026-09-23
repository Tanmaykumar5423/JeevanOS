"""Integration tests for Jeevan Orchestrator, DAG execution, and Flagship scenario.

Implements Section 4, 5, 12, 18, 19, 20 of BUILD FOR BILLIONS.
"""

import pytest
from jeevanos.orchestration.orchestrator import JeevanOrchestrator
from jeevanos.orchestration.router import IntentRouter
from jeevanos.orchestration.dag_planner import DAGExecutionPlanner
from jeevanos.orchestration.conflict_resolver import ConflictResolver
from jeevanos.demo_scenarios import DEMO_SCENARIOS


def test_intent_router_multi_domain():
    msg = "I'm a student from a low-income family. My father lost his job and my mother needs treatment."
    agents = IntentRouter.classify_intents(msg)

    assert "education" in agents
    assert "healthcare" in agents
    assert "finance" in agents
    assert "government" in agents
    assert "life_admin" in agents
    assert "accessibility" in agents


def test_dag_execution_planner():
    selected = ["education", "healthcare", "finance", "government", "life_admin", "accessibility"]
    dag = DAGExecutionPlanner.build_execution_dag(selected)

    assert dag["is_parallel"] is True
    # Tier 1 should contain the parallel agents
    assert set(dag["tiers"][0]) == {"education", "healthcare", "finance"}
    # Tier 2 should be government
    assert dag["tiers"][1] == ["government"]
    # Mermaid graph should contain proper nodes
    assert "graph TD" in dag["mermaid"]


def test_flagship_scenario_end_to_end():
    orchestrator = JeevanOrchestrator()
    sc = DEMO_SCENARIOS["flagship"]

    result = orchestrator.execute_request(
        user_message=sc["user_message"],
        language="kn",
    )

    # 1. Verification of participating agents
    assert set(result.selected_agents) == set(sc["expected_agents"])
    assert len(result.agent_responses) == 6

    # 2. Master Scorecard Verification (Section 18)
    assert result.master_scorecard.relevance >= 90.0
    assert result.master_scorecard.evidence >= 85.0
    assert result.master_scorecard.confidence >= 80.0
    assert result.master_scorecard.completeness >= 80.0

    # 3. Why-Trace Verification (Section 19)
    assert len(result.why_trace) > 5

    # 4. Phased Task DAG Verification (Section Member 6)
    assert len(result.action_tasks) > 0
    # Must have both immediate (TODAY) and dependency-blocked tasks
    today_tasks = [t for t in result.action_tasks if t.phase == "TODAY"]
    blocked_tasks = [t for t in result.action_tasks if len(t.depends_on) > 0]
    assert len(today_tasks) > 0
    assert len(blocked_tasks) > 0

    # 5. Accessibility Vernacular Adaptation (Section Member 5)
    assert result.accessibility_adaptation["language"] == "kn"

    # 6. Proactive Goal Memory Verification (Section 21)
    assert result.persisted_goal is not None
    assert "Goal" in result.persisted_goal["title"] or "Support" in result.persisted_goal["title"]
