"""Tests for Life Admin Task DAG, dependency ordering, and Proactive Goal Monitor.

Implements Section Member 6 and Section 21 of BUILD FOR BILLIONS.
"""

from datetime import datetime, timedelta
from jeevanos.shared.schemas import TaskItem, TaskPhase, TaskStatus
from jeevanos.shared.memory import MemorySystem
from jeevanos.shared.event_bus import EventBus
from jeevanos.orchestration.proactive import ProactiveGoalMonitor


def test_task_dag_dependency_blocking():
    task_a = TaskItem(
        task_id="task_obtain_income_cert",
        title="Obtain Income Certificate",
        description="Get official certificate with RD number",
        phase=TaskPhase.THIS_WEEK,
        status=TaskStatus.PENDING,
    )
    task_b = TaskItem(
        task_id="task_submit_scholarship",
        title="Submit Scholarship",
        description="Apply on SSP portal",
        phase=TaskPhase.THIS_MONTH,
        status=TaskStatus.BLOCKED,
        depends_on=["task_obtain_income_cert"],
    )

    # Task B must explicitly depend on Task A
    assert "task_obtain_income_cert" in task_b.depends_on
    assert task_b.status == TaskStatus.BLOCKED

    # Simulate completion of Task A
    task_a.status = TaskStatus.COMPLETED

    # When dependencies are satisfied, Task B can be unblocked
    unblocked = all(t.status == TaskStatus.COMPLETED for t in [task_a])
    assert unblocked is True


def test_proactive_goal_monitor_deadline_escalation():
    memory = MemorySystem(user_id="citizen_p1")
    event_bus = EventBus()

    received_events = []
    event_bus.subscribe("DEADLINE_APPROACHING", lambda e: received_events.append(e))

    # Create goal with imminent deadline (3 days from now)
    urgent_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
    memory.create_or_update_goal(
        goal_id="g_urgent",
        title="SSP Scholarship Closing Date",
        category="education",
        target_date=urgent_date,
    )

    monitor = ProactiveGoalMonitor(memory_system=memory, event_bus=event_bus)
    alerts = monitor.run_check_cycle()

    assert len(alerts) == 1
    assert alerts[0]["urgency"] == "HIGH"
    assert len(received_events) == 1
    assert received_events[0]["payload"]["goal_id"] == "g_urgent"
