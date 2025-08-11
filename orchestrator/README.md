orchestrator folder

Wires existing agents with LangGraph in a simple loop:

- Nodes: init → digital_twin → assistant → collect_behavior → collect_vocal_semantic → digital_twin (loop)
- End: end via final_feedback node

Usage (Python):

```python
from orchestrator.graph import MeetingOrchestrator

orch = MeetingOrchestrator()
state = orch.start_meeting("Millésima", "réunion de suivi", "intégration ERP", video_path="./vid_ia.mp4")
state = orch.add_manager_input(state, "Bonjour, faisons le point sur l'avancement")
# ... repeat add_manager_input while meeting runs ...
state = orch.end_meeting(state)
print(state["final_feedback"])  # dict
```

Reuses:
- digitalTwin/langgraph2.py (Digital Twin)
- analyse_comportementale/langgraph_llm_client.py (behavior summary from logs)
- video_analyzer.py (vocal & semantic)
- agent assistant/assistant_agent.py (assistant)
- feedback_agent.py (final report)


