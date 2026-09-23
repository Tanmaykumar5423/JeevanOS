"""Shared Tool Gateway with Capability-Based Access Control.

Implements Section 7 of BUILD FOR BILLIONS:
Unified gateway routing tool calls with strict per-agent permission gates.
Prevents agents from invoking unauthorized APIs (e.g. Healthcare executing financial transactions).
"""

from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Optional, Set

logger = logging.getLogger("jeevanos.tool_gateway")


class ToolGateway:
    """Permissioned gateway for all agent-accessible tools and external APIs."""

    # Permission matrix: agent_name -> allowed tool categories
    PERMISSIONS: Dict[str, Set[str]] = {
        "healthcare": {"search", "maps", "calendar", "documents", "notifications", "voice"},
        "education": {"search", "calendar", "documents", "assessment", "notifications"},
        "government": {"search", "documents", "civic_db", "forms", "notifications"},
        "finance": {"calculator", "documents", "financial_search", "notifications"},
        "accessibility": {"voice", "documents", "simplifier", "translator"},
        "life_admin": {"calendar", "documents", "tasks", "notifications", "forms"},
        "orchestrator": {"*"},  # Orchestrator has supervisory access
    }

    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._tool_categories: Dict[str, str] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def register_tool(self, name: str, category: str, func: Callable):
        """Registers an executable tool into the gateway."""
        self._tools[name] = func
        self._tool_categories[name] = category

    def check_permission(self, agent_name: str, tool_name: str) -> bool:
        """Verifies if an agent is authorized to call a specific tool."""
        agent = agent_name.lower()
        allowed = self.PERMISSIONS.get(agent, set())
        if "*" in allowed:
            return True

        category = self._tool_categories.get(tool_name)
        if not category:
            # If tool unknown, default to denying
            return False

        return category in allowed or tool_name in allowed

    def execute(self, agent_name: str, tool_name: str, **kwargs) -> Any:
        """Executes the tool if authorized, logging the call."""
        if not self.check_permission(agent_name, tool_name):
            err_msg = (
                f"SECURITY VIOLATION: Agent '{agent_name}' is not authorized to use tool '{tool_name}' "
                f"(category: {self._tool_categories.get(tool_name, 'unknown')})."
            )
            logger.warning(err_msg)
            self._audit_log.append({
                "agent": agent_name,
                "tool": tool_name,
                "status": "DENIED",
                "error": err_msg,
            })
            raise PermissionError(err_msg)

        func = self._tools.get(tool_name)
        if not func:
            raise KeyError(f"Tool '{tool_name}' not found in ToolGateway registry.")

        try:
            result = func(**kwargs)
            self._audit_log.append({
                "agent": agent_name,
                "tool": tool_name,
                "status": "SUCCESS",
            })
            return result
        except Exception as e:
            self._audit_log.append({
                "agent": agent_name,
                "tool": tool_name,
                "status": "ERROR",
                "error": str(e),
            })
            raise

    def get_audit_log(self) -> List[Dict[str, Any]]:
        return list(self._audit_log)


_shared_gateway: Optional[ToolGateway] = None


def get_shared_tool_gateway() -> ToolGateway:
    """Returns singleton tool gateway pre-loaded with platform tools."""
    global _shared_gateway
    if _shared_gateway is None:
        gateway = ToolGateway()
        from jeevanos.tools.search import search_schemes, search_healthcare_facilities, search_education_opportunities
        from jeevanos.tools.maps import find_nearby_facilities, get_route_guidance
        from jeevanos.tools.documents import parse_document, verify_document_fields
        from jeevanos.tools.calculator import calculate_emi, analyze_budget, calculate_loan_apr
        from jeevanos.tools.calendar import schedule_event, get_upcoming_deadlines
        from jeevanos.tools.notifications import send_notification
        from jeevanos.tools.voice import synthesize_speech, transcribe_audio

        # Register search tools
        gateway.register_tool("search_schemes", "search", search_schemes)
        gateway.register_tool("search_healthcare_facilities", "search", search_healthcare_facilities)
        gateway.register_tool("search_education_opportunities", "search", search_education_opportunities)

        # Register maps tools
        gateway.register_tool("find_nearby_facilities", "maps", find_nearby_facilities)
        gateway.register_tool("get_route_guidance", "maps", get_route_guidance)

        # Register document tools
        gateway.register_tool("parse_document", "documents", parse_document)
        gateway.register_tool("verify_document_fields", "documents", verify_document_fields)

        # Register calculator tools
        gateway.register_tool("calculate_emi", "calculator", calculate_emi)
        gateway.register_tool("analyze_budget", "calculator", analyze_budget)
        gateway.register_tool("calculate_loan_apr", "calculator", calculate_loan_apr)

        # Register calendar & notification tools
        gateway.register_tool("schedule_event", "calendar", schedule_event)
        gateway.register_tool("get_upcoming_deadlines", "calendar", get_upcoming_deadlines)
        gateway.register_tool("send_notification", "notifications", send_notification)

        # Register voice tools
        gateway.register_tool("synthesize_speech", "voice", synthesize_speech)
        gateway.register_tool("transcribe_audio", "voice", transcribe_audio)

        _shared_gateway = gateway
    return _shared_gateway

