"""FastAPI Web Server for JeevanOS Interactive Dashboard.

Provides REST and WebSocket endpoints for real-time multi-agent execution,
agent trace streaming, human-in-the-loop consent approvals, and accessibility views.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from jeevanos.orchestration.orchestrator import JeevanOrchestrator, OrchestratorResult
from jeevanos.demo_scenarios import DEMO_SCENARIOS

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="JeevanOS API",
    description="Personal AI System for Essential Life Domains (BUILD FOR BILLIONS)",
    version="1.0.0",
)

# Ensure directories exist
(BASE_DIR / "static" / "css").mkdir(parents=True, exist_ok=True)
(BASE_DIR / "static" / "js").mkdir(parents=True, exist_ok=True)
(BASE_DIR / "templates").mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

orchestrator = JeevanOrchestrator()


class OrchestrateRequest(BaseModel):
    message: str
    language: str = "en"
    low_bandwidth: bool = False
    user_id: str = "citizen_001"


class ConsentRequest(BaseModel):
    action_id: str
    approved: bool


@app.get("/", response_class=HTMLResponse)
async def get_dashboard(request: Request):
    """Renders the primary JeevanOS visual multi-agent dashboard."""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "scenarios": DEMO_SCENARIOS}
    )


@app.get("/api/scenarios")
async def get_scenarios():
    """Returns curated demo scenarios for quick launch."""
    return DEMO_SCENARIOS


@app.post("/api/orchestrate")
async def execute_prompt(req: OrchestrateRequest):
    """Executes the full multi-agent pipeline and returns the verified action plan."""
    try:
        result = orchestrator.execute_request(
            user_message=req.message,
            user_id=req.user_id,
            language=req.language,
            accessibility_preferences={"low_bandwidth_mode": req.low_bandwidth},
        )
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/action/consent")
async def handle_consent(req: ConsentRequest):
    """Human-in-the-loop consent approval or denial for sensitive actions."""
    if req.approved:
        orchestrator.safety_engine.grant_consent(req.action_id)
        status = "CONSENT_GRANTED"
    else:
        orchestrator.safety_engine.revoke_consent(req.action_id)
        status = "CONSENT_DENIED"

    return {
        "action_id": req.action_id,
        "status": status,
        "audit_entry": orchestrator.safety_engine.get_audit_trail()[-1],
    }


@app.get("/api/goals")
async def get_active_goals(user_id: str = "citizen_001"):
    """Returns persistent goals managed by proactive goal memory."""
    mem = orchestrator.get_user_memory(user_id)
    return [g.model_dump() for g in mem.get_active_goals()]


@app.get("/api/health")
async def health_check():
    return {
        "status": "HEALTHY",
        "system": "JeevanOS",
        "agents": list(orchestrator.agents.keys()),
        "version": "1.0.0",
    }
