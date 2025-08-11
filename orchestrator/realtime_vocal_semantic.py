from __future__ import annotations

import os
import threading
import time
from queue import Queue, Empty
from typing import Optional, Dict, Any

import numpy as np
import speech_recognition as sr
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage


class RealTimeVocalSemantic:
    """
    Real-time vocal and semantic analyzer.

    - Captures audio from microphone in short chunks (phrase_time_limit seconds)
    - Computes basic vocal features per chunk (RMS volume, words-per-second pace)
    - Periodically runs semantic analysis over the rolling transcript using Gemini
    - Publishes incremental results to a Queue via get_latest()
    """

    def __init__(self, phrase_time_limit: float = 4.0, semantic_interval_s: float = 8.0):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.phrase_time_limit = phrase_time_limit
        self.semantic_interval_s = semantic_interval_s
        self.thread: Optional[threading.Thread] = None
        self.queue: Queue = Queue()
        self.running = False
        self._last_semantic_ts = 0.0
        self._rolling_transcript: str = ""
        self._llm: Optional[ChatGoogleGenerativeAI] = None

    def _ensure_llm(self):
        if self._llm is None:
            api_key = os.getenv("AIzaSyCmwhkDmdtjjNLQX8Er2XL3ZON2PnGOzzI")
            if not api_key:
                return None
            self._llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash", api_key=api_key)
        return self._llm

    @staticmethod
    def _rms_volume_from_audio(audio: sr.AudioData) -> float:
        # Convert to 16kHz, 16-bit for consistency
        raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
        if not raw:
            return 0.0
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        if samples.size == 0:
            return 0.0
        rms = float(np.sqrt(np.mean(np.square(samples))))
        # Normalize by int16 max to 0..1 range
        return min(1.0, rms / 32768.0)

    @staticmethod
    def _duration_seconds(audio: sr.AudioData) -> float:
        raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
        return len(raw) / (2 * 16000.0)

    def _semantic_analyze(self, transcript_window: str) -> Dict[str, Any]:
        llm = self._ensure_llm()
        if not llm:
            return {"topics": "N/A", "sentiment": "neutre", "clarity": 0.0}
        prompt = f"""
        Analysez le texte suivant et fournissez un JSON strictement valide avec:
        - topics: thèmes principaux séparés par des virgules
        - sentiment: positif, neutre ou négatif
        - clarity: un score entre 0.0 et 1.0

        Texte:
        {transcript_window}

        Répondez uniquement avec un JSON.
        """
        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            content = (response.content or "").strip()
            if "```json" in content:
                content = content.split("```json", 1)[
                    1].split("```", 1)[0].strip()
            elif "```" in content:
                content = content.split("```", 1)[1].split("```", 1)[0].strip()
            import json
            data = json.loads(content)
            return {
                "topics": data.get("topics", ""),
                "sentiment": data.get("sentiment", "neutre"),
                "clarity": float(data.get("clarity", 0.0)),
            }
        except Exception:
            return {"topics": "", "sentiment": "neutre", "clarity": 0.0}

    def _loop(self):
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self._last_semantic_ts = time.time()

            while self.running:
                try:
                    with self.microphone as source:
                        audio = self.recognizer.listen(
                            source, timeout=1, phrase_time_limit=self.phrase_time_limit)
                except sr.WaitTimeoutError:
                    # No speech detected in timeout window; continue
                    if (time.time() - self._last_semantic_ts) >= self.semantic_interval_s and self._rolling_transcript:
                        semantic = self._semantic_analyze(
                            self._rolling_transcript)
                        self.queue.put(
                            {"status": "running", "semantic_analysis": semantic})
                        self._rolling_transcript = ""
                        self._last_semantic_ts = time.time()
                    continue

                # Compute vocal features
                volume = self._rms_volume_from_audio(audio)
                duration = max(1e-6, self._duration_seconds(audio))

                # Transcribe chunk
                text = ""
                try:
                    text = self.recognizer.recognize_google(
                        audio, language="fr-FR")
                except sr.UnknownValueError:
                    text = ""
                except sr.RequestError:
                    text = ""

                # Pace
                words = len(text.split()) if text else 0
                pace_wps = words / duration if duration > 0 else 0.0

                vocal = {
                    "tone": "neutre",  # placeholder (no pitch extraction here)
                    "pace": pace_wps,
                    "volume": volume,
                    "duration": duration,
                    "last_text": text,
                }
                self.queue.put({"status": "running", "vocal_analysis": vocal})

                # Accumulate transcript for semantic window
                if text:
                    if self._rolling_transcript:
                        self._rolling_transcript += " " + text
                    else:
                        self._rolling_transcript = text

                # Periodic semantic analysis
                now = time.time()
                if (now - self._last_semantic_ts) >= self.semantic_interval_s and self._rolling_transcript:
                    semantic = self._semantic_analyze(self._rolling_transcript)
                    self.queue.put(
                        {"status": "running", "semantic_analysis": semantic})
                    self._rolling_transcript = ""
                    self._last_semantic_ts = now

        finally:
            self.running = False
            self.queue.put({"status": "stopped"})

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
