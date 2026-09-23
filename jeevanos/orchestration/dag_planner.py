"""Dynamic DAG Execution Planner and Visual Trace Generator.

Implements Section 5 and 20 of BUILD FOR BILLIONS:
Coordinates parallel and sequential agent steps in a directed acyclic graph (DAG),
and generates Mermaid/JSON visual traces for judge observability.
"""

from __future__ import annotations

from typing import Any, Dict, List, Set
import networkx as nx


class DAGExecutionPlanner:
    """Plans topological execution tiers and visual graphs for multi-agent workflows."""

    @classmethod
    def build_execution_dag(cls, selected_agents: List[str]) -> Dict[str, Any]:
        """Constructs a NetworkX DAG and segments agents into parallel/sequential execution tiers."""
        G = nx.DiGraph()

        # Add Start node
        G.add_node("start", label="User Request", tier=0)

        # Standard multi-agent hierarchy:
        # Tier 1: Domain Discovery (Education, Healthcare, Finance) can run in parallel
        # Tier 2: Government Services (Aggregates profiles from Tier 1)
        # Tier 3: Life Admin (Execution layer converting recommendations to tasks)
        # Tier 4: Accessibility (Universal adapter formatting the final outcome)

        tier_1_agents = [a for a in selected_agents if a in {"education", "healthcare", "finance"}]
        has_gov = "government" in selected_agents
        has_admin = "life_admin" in selected_agents
        has_acc = "accessibility" in selected_agents

        tiers: List[List[str]] = []

        if tier_1_agents:
            tiers.append(tier_1_agents)
            for a in tier_1_agents:
                G.add_node(a, label=a.replace("_", " ").title() + " Agent", tier=1)
                G.add_edge("start", a)
        else:
            if has_gov:
                tiers.append(["government"])
                G.add_node("government", label="Government Agent", tier=1)
                G.add_edge("start", "government")

        if has_gov and tier_1_agents:
            tiers.append(["government"])
            G.add_node("government", label="Government Agent", tier=2)
            for a in tier_1_agents:
                G.add_edge(a, "government")

        if has_admin:
            tiers.append(["life_admin"])
            G.add_node("life_admin", label="Life Admin Agent", tier=3)
            prev_tier = tiers[-2] if len(tiers) >= 2 else ["start"]
            for a in prev_tier:
                G.add_edge(a, "life_admin")

        if has_acc:
            tiers.append(["accessibility"])
            G.add_node("accessibility", label="Accessibility Agent", tier=4)
            if has_admin:
                G.add_edge("life_admin", "accessibility")
            else:
                prev_tier = tiers[-2] if len(tiers) >= 2 else ["start"]
                for a in prev_tier:
                    G.add_edge(a, "accessibility")

        # Generate Mermaid Graph
        mermaid_lines = ["graph TD", "    User[\"User Request\"] --> Orchestrator[\"🧠 Jeevan Orchestrator\"]"]

        if tier_1_agents:
            for a in tier_1_agents:
                node_name = a.capitalize()
                icon = "🏥" if a == "healthcare" else ("🎓" if a == "education" else "💰")
                mermaid_lines.append(f"    Orchestrator --> {node_name}[\"{icon} {a.replace('_', ' ').title()}\"]")

            if has_gov:
                for a in tier_1_agents:
                    node_name = a.capitalize()
                    mermaid_lines.append(f"    {node_name} --> Government[\"🏛️ Government Agent\"]")
            elif has_admin:
                for a in tier_1_agents:
                    node_name = a.capitalize()
                    mermaid_lines.append(f"    {node_name} --> LifeAdmin[\"📋 Life Admin\"]")
        elif has_gov:
            mermaid_lines.append("    Orchestrator --> Government[\"🏛️ Government Agent\"]")

        if has_gov and has_admin:
            mermaid_lines.append("    Government --> LifeAdmin[\"📋 Life Admin Agent\"]")

        if has_admin and has_acc:
            mermaid_lines.append("    LifeAdmin --> Accessibility[\"♿ Accessibility Agent\"]")
            mermaid_lines.append("    Accessibility --> Outcome[\"✅ Verified Action Plan\"]")
        elif has_acc:
            mermaid_lines.append("    Orchestrator --> Accessibility[\"♿ Accessibility Agent\"]")

        mermaid_str = "\n".join(mermaid_lines)

        return {
            "graph": G,
            "tiers": tiers,
            "mermaid": mermaid_str,
            "is_parallel": len(tier_1_agents) > 1,
            "total_nodes": G.number_of_nodes(),
        }
