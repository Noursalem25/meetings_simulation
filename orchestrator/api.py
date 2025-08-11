from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

from .graph import MeetingOrchestrator
from .state import MeetingState


app = FastAPI()
orchestrator = MeetingOrchestrator()
active_states: Dict[str, MeetingState] = {}


class StartRequest(BaseModel):
    meeting_id: str
    client_name: str
    meeting_type: str
    project_description: Optional[str] = ""
    video_path: Optional[str] = None


class InputRequest(BaseModel):
    text: str


@app.post("/meetings/start")
def start_meeting(req: StartRequest):
    if req.meeting_id in active_states:
        raise HTTPException(status_code=400, detail="Meeting already exists")
    state = orchestrator.start_meeting(
        req.client_name, req.meeting_type, req.project_description or "", req.video_path)
    active_states[req.meeting_id] = state
    return {"meeting_id": req.meeting_id, "state": state}


@app.post("/meetings/{meeting_id}/input")
def add_input(meeting_id: str, req: InputRequest):
    if meeting_id not in active_states:
        raise HTTPException(status_code=404, detail="Meeting not found")
    state = active_states[meeting_id]
    state = orchestrator.add_manager_input(state, req.text)
    active_states[meeting_id] = state
    return {"meeting_id": meeting_id, "state": state}


@app.post("/meetings/{meeting_id}/end")
def end_meeting(meeting_id: str):
    if meeting_id not in active_states:
        raise HTTPException(status_code=404, detail="Meeting not found")
    state = orchestrator.end_meeting(active_states[meeting_id])
    active_states[meeting_id] = state
    return {"meeting_id": meeting_id, "state": state}


@app.get("/health")
def health():
    return {"status": "ok"}
