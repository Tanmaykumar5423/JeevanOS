"""Interactive Rich CLI Runner for JeevanOS.

Allows testing and demonstrating all multi-agent workflows, DAG execution,
scorecards, and accessibility adaptations from the terminal.
"""

from __future__ import annotations

import argparse
import sys

# Force UTF-8 stdout for Windows consoles to support Kannada, Hindi, and symbols
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree
from rich import box

from jeevanos.orchestration.orchestrator import JeevanOrchestrator
from jeevanos.demo_scenarios import DEMO_SCENARIOS

console = Console(force_terminal=True, highlight=False)



def display_result(result, low_bandwidth: bool = False):
    """Renders formatted multi-agent execution results using Rich."""
    console.print()
    console.print(Panel(
        f"[bold cyan]User Request:[/bold cyan] {result.user_message}\n"
        f"[bold yellow]Agents Engaged:[/bold yellow] {', '.join(result.selected_agents).upper()}\n"
        f"[bold green]Master Status:[/bold green] COMPLETED (Session: {result.session_id})",
        title="[bold blue]JeevanOS Multi-Agent Execution[/bold blue]",
        border_style="blue",
    ))

    # Visual Agent Trace Table
    trace_table = Table(title="Visual Agent Trace & Execution Tiers", box=box.ROUNDED)
    trace_table.add_column("Tier", style="dim", width=8)
    trace_table.add_column("Agent", style="bold cyan", width=18)
    trace_table.add_column("Execution Mode", style="magenta", width=16)
    trace_table.add_column("Key Finding / Action", style="white")

    for tier_idx, agents in enumerate(result.dag_plan["tiers"], start=1):
        mode = "PARALLEL" if len(agents) > 1 else "SEQUENTIAL"
        for a in agents:
            resp = result.agent_responses.get(a)
            summary_snippet = resp.summary if resp else "Processed"
            trace_table.add_row(f"Tier {tier_idx}", a.upper(), mode, summary_snippet)

    console.print(trace_table)

    # Master Scorecard
    sc = result.master_scorecard
    score_table = Table(title="Agent Scorecard (Section 18)", box=box.SIMPLE_HEAVY)
    score_table.add_column("Metric", style="bold")
    score_table.add_column("Score / Level", style="cyan")
    score_table.add_column("Benchmark Target", style="dim")

    score_table.add_row("Relevance", f"{sc.relevance}%", ">= 90%")
    score_table.add_row("Evidence Verification", f"{sc.evidence}%", ">= 85%")
    score_table.add_row("System Confidence", f"{sc.confidence}%", ">= 80%")
    score_table.add_row("Completeness", f"{sc.completeness}%", ">= 80%")
    score_table.add_row("Urgency Assessment", str(sc.urgency.value), "Context-driven")
    score_table.add_row("Risk Profile", str(sc.risk.value), "Safety-monitored")

    console.print(score_table)

    # Why did you do this? Trace (Section 19)
    why_tree = Tree("[bold yellow]Why Did JeevanOS Do This? (Trace)[/bold yellow]")
    for line in result.why_trace[:8]:
        why_tree.add(f"[dim]{line}[/dim]")
    console.print(why_tree)
    console.print()

    # Actionable Task DAG (Life Admin)
    life_admin = result.agent_responses.get("life_admin")
    if life_admin and hasattr(life_admin, "tasks"):
        task_table = Table(title="📋 Life Admin Phased Task Board (Section Member 6)", box=box.ROUNDED)
        task_table.add_column("Phase", style="bold yellow", width=12)
        task_table.add_column("Task ID", style="dim", width=22)
        task_table.add_column("Title & Instructions", style="white")
        task_table.add_column("Dependencies", style="red", width=20)
        task_table.add_column("Approval Gate", style="cyan", width=14)

        for t in life_admin.tasks:
            t_dict = t.model_dump() if hasattr(t, "model_dump") else t
            dep_str = ", ".join(t_dict.get("depends_on", [])) or "None (Ready)"
            gate_str = "🔒 Human Consent" if t_dict.get("human_approval_required") else "Direct"
            phase_val = t_dict.get("phase", "THIS_WEEK")
            phase_str = phase_val.value if hasattr(phase_val, "value") else str(phase_val)
            task_table.add_row(phase_str, str(t_dict.get("task_id", "")), str(t_dict.get("title", "")), dep_str, gate_str)


        console.print(task_table)

    # Accessibility Output
    acc = result.agent_responses.get("accessibility")
    if acc:
        console.print(Panel(
            f"[bold green]Vernacular Translation / Speech Synthesis:[/bold green]\n"
            + "\n".join(acc.findings) + "\n\n"
            f"[bold magenta]Low-Bandwidth (SMS / 2G) Compressed Payload:[/bold magenta]\n"
            f"{acc.summary}",
            title="[bold yellow]♿ Accessibility & Universal Adaptation[/bold yellow]",
            border_style="yellow",
        ))


def main():
    parser = argparse.ArgumentParser(description="JeevanOS Multi-Agent Autonomous AI CLI Runner")
    parser.add_argument("--scenario", choices=["flagship", "civic_road", "predatory_loan", "emergency_triage"], default="flagship", help="Pre-loaded scenario to run")
    parser.add_argument("--lang", default="kn", choices=["en", "kn", "hi"], help="Language (en, kn, hi)")
    parser.add_argument("--message", type=str, help="Custom prompt to execute")
    parser.add_argument("--low-bandwidth", action="store_true", help="Enable low-bandwidth compression")

    args = parser.parse_args()

    orchestrator = JeevanOrchestrator()

    if args.message:
        msg = args.message
        lang = args.lang
    else:
        scenario = DEMO_SCENARIOS[args.scenario]
        msg = scenario["user_message"]
        lang = args.lang or scenario.get("language", "en")
        console.print(f"[bold cyan]Launching Scenario:[/bold cyan] {scenario['title']}")
        console.print(f"[dim]{scenario['description']}[/dim]\n")

    result = orchestrator.execute_request(
        user_message=msg,
        language=lang,
        accessibility_preferences={"low_bandwidth_mode": args.low_bandwidth},
    )

    display_result(result, low_bandwidth=args.low_bandwidth)


if __name__ == "__main__":
    main()
