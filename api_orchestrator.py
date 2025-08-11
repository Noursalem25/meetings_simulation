# -*- coding: utf-8 -*-
from config import Config
from main_langgraph_orchestrator import MeetingOrchestrator, MeetingState
import uuid
from datetime import datetime
import asyncio
import json
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


app = FastAPI(
    title="Orchestrateur LangGraph - Simulation Réunion Client",
    description="API pour orchestrer les agents IA lors de simulations de réunions client",
    version="1.0.0"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modèles Pydantic


class MeetingRequest(BaseModel):
    client_name: str
    meeting_type: str
    project_description: Optional[str] = ""


class ManagerInput(BaseModel):
    message: str


class MeetingResponse(BaseModel):
    meeting_id: str
    status: str
    digital_twin_response: Optional[str] = None
    real_time_feedback: Optional[str] = None
    current_analysis: Optional[Dict[str, Any]] = None


class FeedbackResponse(BaseModel):
    score: float
    remarks: List[str]
    advice: List[str]
    scenarios: List[str]


# Stockage des réunions actives
active_meetings: Dict[str, Dict[str, Any]] = {}

# Orchestrateur global
orchestrator = MeetingOrchestrator()


@app.on_event("startup")
async def startup_event():
    """Événement de démarrage de l'API"""
    # Valider la configuration
    config_validation = Config.validate_config()
    if not config_validation["is_valid"]:
        print("ERREURS DE CONFIGURATION:")
        for error in config_validation["errors"]:
            print(f"  - {error}")
        raise Exception("Configuration invalide")

    if config_validation["warnings"]:
        print("AVERTISSEMENTS:")
        for warning in config_validation["warnings"]:
            print(f"  - {warning}")

    print("API démarrée avec succès!")


@app.get("/")
async def root():
    """Endpoint racine"""
    return {
        "message": "Orchestrateur LangGraph - Simulation Réunion Client",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Vérification de santé de l'API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_meetings": len(active_meetings)
    }


@app.get("/clients")
async def get_available_clients():
    """Récupère la liste des clients disponibles"""
    return {
        "clients": Config.AVAILABLE_CLIENTS,
        "count": len(Config.AVAILABLE_CLIENTS)
    }


@app.get("/meeting-types")
async def get_meeting_types():
    """Récupère la liste des types de réunions supportés"""
    return {
        "meeting_types": Config.MEETING_TYPES,
        "count": len(Config.MEETING_TYPES)
    }


@app.post("/meetings/start", response_model=MeetingResponse)
async def start_meeting(request: MeetingRequest):
    """Démarre une nouvelle réunion"""
    try:
        # Valider les paramètres
        if request.client_name not in Config.AVAILABLE_CLIENTS:
            raise HTTPException(
                status_code=400,
                detail=f"Client non supporté. Clients disponibles: {Config.AVAILABLE_CLIENTS}"
            )

        if request.meeting_type not in Config.MEETING_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Type de réunion non supporté. Types disponibles: {Config.MEETING_TYPES}"
            )

        # Générer un ID unique pour la réunion
        meeting_id = str(uuid.uuid4())

        # Démarrer la réunion avec l'orchestrateur
        state = orchestrator.start_meeting(
            client_name=request.client_name,
            meeting_type=request.meeting_type,
            project_description=request.project_description
        )

        # Stocker la réunion active
        active_meetings[meeting_id] = {
            "state": state,
            "client_name": request.client_name,
            "meeting_type": request.meeting_type,
            "project_description": request.project_description,
            "started_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat()
        }

        return MeetingResponse(
            meeting_id=meeting_id,
            status="started",
            digital_twin_response=state.get("digital_twin_response"),
            real_time_feedback=state.get("real_time_feedback"),
            current_analysis={
                "facial": state.get("facial_analysis"),
                "vocal": state.get("vocal_analysis"),
                "semantic": state.get("semantic_analysis")
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors du démarrage de la réunion: {str(e)}")


@app.post("/meetings/{meeting_id}/input", response_model=MeetingResponse)
async def add_manager_input(meeting_id: str, input_data: ManagerInput):
    """Ajoute une entrée du manager et continue la réunion"""
    try:
        if meeting_id not in active_meetings:
            raise HTTPException(status_code=404, detail="Réunion non trouvée")

        meeting_data = active_meetings[meeting_id]
        current_state = meeting_data["state"]

        # Ajouter l'entrée du manager et continuer la réunion
        updated_state = orchestrator.add_manager_input(
            current_state, input_data.message)

        # Mettre à jour l'état de la réunion
        meeting_data["state"] = updated_state
        meeting_data["last_activity"] = datetime.now().isoformat()

        return MeetingResponse(
            meeting_id=meeting_id,
            status="continued",
            digital_twin_response=updated_state.get("digital_twin_response"),
            real_time_feedback=updated_state.get("real_time_feedback"),
            current_analysis={
                "facial": updated_state.get("facial_analysis"),
                "vocal": updated_state.get("vocal_analysis"),
                "semantic": updated_state.get("semantic_analysis")
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de l'ajout de l'entrée: {str(e)}")


@app.post("/meetings/{meeting_id}/end", response_model=FeedbackResponse)
async def end_meeting(meeting_id: str):
    """Termine une réunion et génère le feedback final"""
    try:
        if meeting_id not in active_meetings:
            raise HTTPException(status_code=404, detail="Réunion non trouvée")

        meeting_data = active_meetings[meeting_id]
        current_state = meeting_data["state"]

        # Terminer la réunion
        final_state = orchestrator.end_meeting(current_state)

        # Récupérer le feedback final
        final_feedback = final_state.get("final_feedback", {})

        # Supprimer la réunion des réunions actives
        del active_meetings[meeting_id]

        return FeedbackResponse(
            score=final_feedback.get("score", 0.0),
            remarks=final_feedback.get("remarks", []),
            advice=final_feedback.get("advice", []),
            scenarios=final_feedback.get("scenarios", [])
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de la fin de la réunion: {str(e)}")


@app.get("/meetings/{meeting_id}/status")
async def get_meeting_status(meeting_id: str):
    """Récupère le statut d'une réunion"""
    if meeting_id not in active_meetings:
        raise HTTPException(status_code=404, detail="Réunion non trouvée")

    meeting_data = active_meetings[meeting_id]
    state = meeting_data["state"]

    return {
        "meeting_id": meeting_id,
        "status": "active" if not state.get("meeting_ended") else "ended",
        "client_name": meeting_data["client_name"],
        "meeting_type": meeting_data["meeting_type"],
        "started_at": meeting_data["started_at"],
        "last_activity": meeting_data["last_activity"],
        "current_turn": state.get("current_turn", 0),
        "conversation_length": len(state.get("conversation_history", [])),
        "current_analysis": {
            "facial": state.get("facial_analysis"),
            "vocal": state.get("vocal_analysis"),
            "semantic": state.get("semantic_analysis")
        }
    }


@app.get("/meetings")
async def list_active_meetings():
    """Liste toutes les réunions actives"""
    meetings_list = []
    for meeting_id, meeting_data in active_meetings.items():
        meetings_list.append({
            "meeting_id": meeting_id,
            "client_name": meeting_data["client_name"],
            "meeting_type": meeting_data["meeting_type"],
            "started_at": meeting_data["started_at"],
            "last_activity": meeting_data["last_activity"],
            "current_turn": meeting_data["state"].get("current_turn", 0)
        })

    return {
        "active_meetings": meetings_list,
        "count": len(meetings_list)
    }

# WebSocket pour les mises à jour en temps réel


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Supprimer les connexions fermées
                self.active_connections.remove(connection)


manager = ConnectionManager()


@app.websocket("/ws/{meeting_id}")
async def websocket_endpoint(websocket: WebSocket, meeting_id: str):
    """WebSocket pour les mises à jour en temps réel d'une réunion"""
    await manager.connect(websocket)
    try:
        while True:
            # Attendre les messages du client
            data = await websocket.receive_text()
            message_data = json.loads(data)

            if meeting_id not in active_meetings:
                await manager.send_personal_message(
                    json.dumps({"error": "Réunion non trouvée"}),
                    websocket
                )
                continue

            # Traiter le message selon le type
            message_type = message_data.get("type")

            if message_type == "input":
                # Ajouter l'entrée du manager
                input_text = message_data.get("message", "")
                meeting_data = active_meetings[meeting_id]
                current_state = meeting_data["state"]

                updated_state = orchestrator.add_manager_input(
                    current_state, input_text)
                meeting_data["state"] = updated_state
                meeting_data["last_activity"] = datetime.now().isoformat()

                # Envoyer la réponse
                response = {
                    "type": "update",
                    "digital_twin_response": updated_state.get("digital_twin_response"),
                    "real_time_feedback": updated_state.get("real_time_feedback"),
                    "current_analysis": {
                        "facial": updated_state.get("facial_analysis"),
                        "vocal": updated_state.get("vocal_analysis"),
                        "semantic": updated_state.get("semantic_analysis")
                    }
                }

                await manager.send_personal_message(json.dumps(response), websocket)

            elif message_type == "end":
                # Terminer la réunion
                meeting_data = active_meetings[meeting_id]
                current_state = meeting_data["state"]

                final_state = orchestrator.end_meeting(current_state)
                final_feedback = final_state.get("final_feedback", {})

                response = {
                    "type": "ended",
                    "feedback": final_feedback
                }

                await manager.send_personal_message(json.dumps(response), websocket)

                # Supprimer la réunion
                del active_meetings[meeting_id]
                break

            elif message_type == "ping":
                # Répondre au ping
                await manager.send_personal_message(json.dumps({"type": "pong"}), websocket)

    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.delete("/meetings/{meeting_id}")
async def force_end_meeting(meeting_id: str):
    """Force la fin d'une réunion"""
    if meeting_id not in active_meetings:
        raise HTTPException(status_code=404, detail="Réunion non trouvée")

    # Arrêter l'analyse comportementale si elle est en cours
    meeting_data = active_meetings[meeting_id]
    orchestrator.behavioral_agent.stop_analysis()

    # Supprimer la réunion
    del active_meetings[meeting_id]

    return {"message": f"Réunion {meeting_id} terminée de force"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

