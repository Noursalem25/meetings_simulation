from __future__ import annotations

import json
import os
import importlib.util
import threading
from queue import Queue, Empty
from typing import Dict, Any, Optional

from langchain_core.messages import HumanMessage
import sys

import feedback_agent as feedback_api


def _import_attr(module_path: str, attr_name: str):
    spec = importlib.util.spec_from_file_location("_dyn_mod", module_path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        # Ensure module's directory is on sys.path for its relative imports
        module_dir = os.path.dirname(module_path)
        if module_dir not in sys.path:
            sys.path.insert(0, module_dir)
        spec.loader.exec_module(module)  # type: ignore[attr-defined]
        return getattr(module, attr_name)
    raise ImportError(f"Cannot import {attr_name} from {module_path}")


class DigitalTwinAgent:
    def __init__(self, client_name: str, meeting_type: str, project_description: Optional[str]):
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        dt_path = os.path.join(repo_root, "digitalTwin", "langgraph2.py")
        initialize_graph = _import_attr(dt_path, "initialize_graph")
        self._run_graph = _import_attr(dt_path, "run_graph")
        self.graph, self.state = initialize_graph(
            client_name, meeting_type, project_description or "")

    def respond(self, user_input: str) -> str:
        self.state, response = self._run_graph(
            self.graph, self.state, user_input)
        return response


class BehavioralAnalysisAgent:
    def __init__(self):
        self.thread: Optional[threading.Thread] = None
        self.queue: Queue = Queue()
        self.running = False

    def _loop(self):
        """Runs the existing pipeline that writes logs and LLM summary to file, then posts periodic snapshots."""
        # The provided script `langgraph_llm_client.py` runs synchronously and writes results to files.
        # Here we simply invoke it once at the end via its summary function and push minimal placeholders while running.
        try:
            # Streaming placeholders to indicate it's running
            for i in range(3):
                if not self.running:
                    break
                self.queue.put({"status": "running", "tick": i})
                threading.Event().wait(1.0)

            # Final summary (reads logs/session_log.json and produces an LLM analysis string)
            repo_root = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))
            beh_path = os.path.join(
                repo_root, "analyse_comportementale", "langgraph_llm_client.py")
            run_behavior_llm_summary = _import_attr(
                beh_path, "run_langgraph_analysis")
            summary_text = run_behavior_llm_summary()
            self.queue.put({"status": "completed", "summary": summary_text})
        except Exception as e:
            self.queue.put({"status": "error", "error": str(e)})
        finally:
            self.running = False

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def get_latest(self, timeout: float = 0.01) -> Optional[Dict[str, Any]]:
        try:
            return self.queue.get(timeout=timeout)
        except Empty:
            return None


class VocalSemanticAgent:
    def __init__(self):
        # Switch to real-time implementation
        from .realtime_vocal_semantic import RealTimeVocalSemantic
        self.rt = RealTimeVocalSemantic()
        self.thread: Optional[threading.Thread] = None
        self.queue: Queue = Queue()
        self.running = False
        self.latest_result: Optional[Dict[str, Any]] = None

    def _loop(self):
        try:
            self.rt.start()
            while self.running:
                msg = self.rt.get_latest(timeout=0.2)
                if msg:
                    self.queue.put(msg)
                if not self.rt.running:
                    break
        finally:
            self.running = False

    def start(self, video_path: str | None = None):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        try:
            self.rt.stop()
        except Exception:
            pass

    def get_latest(self, timeout: float = 0.01) -> Optional[Dict[str, Any]]:
        try:
            return self.queue.get(timeout=timeout)
        except Empty:
            return None


class AssistantAgent:
    def __init__(self):
        self._assistant_fn = self._load_assistant_response()

    def _load_assistant_response(self):
        """Dynamically import assistant_response from 'agent assistant/assistant_agent.py' despite space in folder name."""
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        module_path = os.path.join(
            repo_root, "agent assistant", "assistant_agent.py")
        spec = importlib.util.spec_from_file_location(
            "assistant_agent_dyn", module_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)  # type: ignore[attr-defined]
            if hasattr(module, "assistant_response"):
                return getattr(module, "assistant_response")
        # Fallback: return lambda that explains missing import

        def _fallback(client_name, meeting_type, project_topic, question):
            return "Assistant indisponible: impossible de charger assistant_agent.py"
        return _fallback

    def advise(self, client_name: str, meeting_type: str, project_description: str, manager_question: str) -> str:
        return self._assistant_fn(client_name, meeting_type, project_description, manager_question)


class FeedbackAgent:
    def generate(self, facial_data: Dict[str, Any], vocal_data: Dict[str, Any], semantic_data: Dict[str, Any], digital_twin_data: Dict[str, Any]) -> Dict[str, Any]:
        # Compose request as strings since feedback_agent endpoint expects strings normally; here we reuse internal function directly.
        state = feedback_api.FeedbackState(  # type: ignore
            facial_data=facial_data,
            vocal_data=vocal_data,
            semantic_data=semantic_data,
            digital_twin_data=digital_twin_data,
            score=0.0,
            remarks=[],
            advice=[],
            scenarios=[],
        )
        return feedback_api.generate_feedback(state)
