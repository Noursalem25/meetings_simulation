from typing import TypedDict, Optional, Dict, Any, List
from langgraph.graph.message import add_messages
from typing_extensions import Annotated


class MeetingState(TypedDict, total=False):
    client_name: str
    meeting_type: str
    project_description: Optional[str]
    video_path: Optional[str]

    # Turn control
    meeting_started: bool
    meeting_ended: bool
    current_turn: int
    last_manager_input: Optional[str]

    # Conversation
    messages: Annotated[List, add_messages]
    digital_twin_response: Optional[str]
    conversation_history: List[Dict[str, str]]

    # Analysis outputs
    facial_analysis: Optional[Dict[str, Any]]
    vocal_analysis: Optional[Dict[str, Any]]
    semantic_analysis: Optional[Dict[str, Any]]
    vocal_summary: Optional[Dict[str, Any]]
    semantic_summary: Optional[Dict[str, Any]]

    # Assistant
    real_time_feedback: Optional[str]

    # Final feedback
    final_feedback: Optional[Dict[str, Any]]

    # Error
    error: Optional[str]
