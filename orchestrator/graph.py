from __future__ import annotations

from typing import Dict, Any

from langgraph.graph import StateGraph, START, END


from .state import MeetingState
from .agents import (
    DigitalTwinAgent,
    BehavioralAnalysisAgent,
    VocalSemanticAgent,
    AssistantAgent,
    FeedbackAgent,
)


class MeetingOrchestrator:
    def __init__(self):
        self.digital_twin: DigitalTwinAgent | None = None
        self.behavior_agent = BehavioralAnalysisAgent()
        self.vocal_semantic_agent = VocalSemanticAgent()
        self.assistant_agent = AssistantAgent()
        self.feedback_agent = FeedbackAgent()
        self.app = self._build_graph()

    # Graph nodes
    def _init_meeting_node(self, state: MeetingState) -> MeetingState:
        if not self.digital_twin:
            self.digital_twin = DigitalTwinAgent(
                state["client_name"], state["meeting_type"], state.get(
                    "project_description")
            )
        # Start background analyses (non-blocking)
        self.behavior_agent.start()
        # Start real-time vocal/semantic (microphone-based)
        self.vocal_semantic_agent.start()
        return {**state, "meeting_started": True, "current_turn": state.get("current_turn", 0)}

    def _digital_twin_node(self, state: MeetingState) -> MeetingState:
        user_input = state.get("last_manager_input") or "Bonjour"
        response = self.digital_twin.respond(
            user_input) if self.digital_twin else ""
        history = state.get("conversation_history", []) + [
            {"role": "user", "content": user_input},
            {"role": "assistant", "content": response},
        ]
        return {**state, "digital_twin_response": response, "conversation_history": history}

    def _assistant_node(self, state: MeetingState) -> MeetingState:
        tip = self.assistant_agent.advise(
            state["client_name"], state["meeting_type"], state.get(
                "project_description") or "", state.get("last_manager_input") or ""
        )
        return {**state, "real_time_feedback": tip}

    def _collect_behavior_node(self, state: MeetingState) -> MeetingState:
        msg = self.behavior_agent.get_latest()
        if not msg:
            return state
        # Keep last summary only
        if msg.get("status") == "completed":
            return {**state, "facial_analysis": {"summary": msg.get("summary")}}
        return state

    def _collect_vocal_semantic_node(self, state: MeetingState) -> MeetingState:
        msg = self.vocal_semantic_agent.get_latest()
        if not msg:
            return state
        vocal = {**(state.get("vocal_analysis") or {}), **(msg.get("vocal_analysis") or {})} if msg.get("vocal_analysis") else state.get("vocal_analysis") or {}
        semantic = msg.get("semantic_analysis") or state.get("semantic_analysis") or {}
        return {**state, "vocal_analysis": vocal, "semantic_analysis": semantic}

    def _final_feedback_node(self, state: MeetingState) -> MeetingState:
        # Stop background agents
        self.behavior_agent.stop()
        self.vocal_semantic_agent.stop()

        facial = state.get("facial_analysis") or {}
        vocal = state.get("vocal_analysis") or {}
        semantic = state.get("semantic_analysis") or {}
        digital = {
            "Résumé général": "Résumé automatique basé sur le dialogue",
            "Points positifs": [],
            "Points à améliorer": [],
            "Conseils": [],
            "Scénarios": [],
        }
        final_report = self.feedback_agent.generate(
            facial, vocal, semantic, digital)
        return {**state, "final_feedback": final_report, "meeting_ended": True}

    def _build_graph(self):
        workflow = StateGraph(MeetingState)
        workflow.add_node("init", self._init_meeting_node)
        workflow.add_node("digital_twin", self._digital_twin_node)
        workflow.add_node("assistant", self._assistant_node)
        workflow.add_node("collect_behavior", self._collect_behavior_node)
        workflow.add_node("collect_vocal_semantic",
                          self._collect_vocal_semantic_node)
        workflow.add_node("final_feedback", self._final_feedback_node)

        workflow.add_edge(START, "init")
        workflow.add_edge("init", "digital_twin")
        workflow.add_edge("digital_twin", "assistant")
        workflow.add_edge("assistant", "collect_behavior")
        workflow.add_edge("collect_behavior", "collect_vocal_semantic")
        workflow.add_edge("collect_vocal_semantic", "final_feedback")
        workflow.add_edge("final_feedback", END)

        return workflow.compile()

    # Public API
    def start_meeting(self, client_name: str, meeting_type: str, project_description: str = "", video_path: str | None = None) -> MeetingState:
        init_state: MeetingState = {
            "client_name": client_name,
            "meeting_type": meeting_type,
            "project_description": project_description,
            "conversation_history": [],
            "messages": [],
            "meeting_started": False,
            "meeting_ended": False,
            "current_turn": 0,
        }
        if video_path:
            init_state["video_path"] = video_path  # type: ignore[index]
        return self.app.invoke(init_state)

    def add_manager_input(self, state: MeetingState, text: str) -> MeetingState:
        state = {**state, "last_manager_input": text,
                 "current_turn": state.get("current_turn", 0) + 1}
        return self.app.invoke(state)

    def end_meeting(self, state: MeetingState) -> MeetingState:
        # Force final feedback node
        return self.app.invoke({**state}, start_at="final_feedback")
