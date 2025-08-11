# -*- coding: utf-8 -*-
"""
Configuration centralisée pour l'orchestrateur LangGraph
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()


class Config:
    """Configuration centralisée du système"""

    # Configuration API
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    LLM_MODEL = "gemini-2.0-flash"

    # Chemins des fichiers
    CLIENT_JSONS_DIR = "digitalTwin/client_jsons"
    BEHAVIORAL_MODEL_PATH = "analyse_comportementale/fer2013_mini_XCEPTION.119-0.65.hdf5"
    CHROMA_DB_PATH = "./chroma_db"

    # Configuration de l'analyse comportementale
    BEHAVIORAL_ANALYSIS_FPS = 10
    FACE_DETECTION_SCALE_FACTOR = 1.3
    FACE_DETECTION_MIN_NEIGHBORS = 5
    MOVEMENT_THRESHOLD = 30

    # Configuration de l'analyse vocale
    AUDIO_SAMPLE_RATE = 16000
    AUDIO_CHUNK_SIZE = 1024

    # Configuration LangGraph
    MAX_CONVERSATION_TURNS = 50
    ASSISTANCE_THRESHOLD = 0.3
    ENGAGEMENT_THRESHOLD = 0.5

    # Configuration du feedback
    SCORE_WEIGHTS = {
        "facial": 0.3,
        "vocal": 0.2,
        "semantic": 0.3,
        "conversation": 0.2
    }

    # Types de réunions supportés
    MEETING_TYPES = [
        "présentation_projet",
        "négociation",
        "suivi_client",
        "découverte_besoins",
        "démo_produit",
        "réunion_générale"
    ]

    # Clients disponibles
    AVAILABLE_CLIENTS = [
        "altyn",
        "bouygues_telecom",
        "bpifrance",
        "distalmotion",
        "millesima"
    ]

    @classmethod
    def get_client_data_path(cls, client_name: str) -> str:
        """Retourne le chemin vers les données d'un client"""
        return os.path.join(cls.CLIENT_JSONS_DIR, f"{client_name}.json")

    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """Valide la configuration et retourne les erreurs"""
        errors = []
        warnings = []

        # Vérifier la clé API
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY non définie dans .env")

        # Vérifier les chemins
        if not os.path.exists(cls.CLIENT_JSONS_DIR):
            errors.append(
                f"Répertoire clients introuvable: {cls.CLIENT_JSONS_DIR}")

        if not os.path.exists(cls.BEHAVIORAL_MODEL_PATH):
            warnings.append(
                f"Modèle comportemental introuvable: {cls.BEHAVIORAL_MODEL_PATH}")

        return {
            "errors": errors,
            "warnings": warnings,
            "is_valid": len(errors) == 0
        }

    @classmethod
    def get_meeting_prompt_template(cls, meeting_type: str) -> str:
        """Retourne le template de prompt pour un type de réunion"""
        templates = {
            "présentation_projet": """
            Vous participez à une présentation de projet. Votre rôle est de:
            - Poser des questions pertinentes sur les détails techniques
            - Demander des clarifications sur les délais et budgets
            - Exprimer des préoccupations réalistes
            - Montrer de l'intérêt pour les bénéfices business
            """,
            "négociation": """
            Vous participez à une négociation. Votre rôle est de:
            - Négocier les prix et conditions
            - Demander des concessions
            - Exprimer des préoccupations sur les risques
            - Chercher des garanties et assurances
            """,
            "suivi_client": """
            Vous participez à un suivi client. Votre rôle est de:
            - Faire un retour sur les services précédents
            - Exprimer des besoins d'évolution
            - Discuter des améliorations possibles
            - Planifier les prochaines étapes
            """,
            "découverte_besoins": """
            Vous participez à une découverte de besoins. Votre rôle est de:
            - Décrire vos problèmes actuels
            - Expliquer vos objectifs business
            - Exprimer vos contraintes
            - Poser des questions sur les solutions proposées
            """,
            "démo_produit": """
            Vous participez à une démonstration produit. Votre rôle est de:
            - Poser des questions sur les fonctionnalités
            - Demander des exemples d'utilisation
            - Exprimer des préoccupations sur l'adoption
            - Comparer avec vos solutions actuelles
            """,
            "réunion_générale": """
            Vous participez à une réunion générale. Votre rôle est de:
            - Participer activement à la discussion
            - Poser des questions générales
            - Exprimer vos opinions et préoccupations
            - Contribuer aux décisions
            """
        }

        return templates.get(meeting_type, templates["réunion_générale"])

    @classmethod
    def get_assistance_triggers(cls) -> Dict[str, Any]:
        """Retourne les déclencheurs d'assistance"""
        return {
            "negative_emotions": ["Angry", "Fear", "Sad", "Disgust"],
            "low_confidence_threshold": 0.3,
            "low_clarity_threshold": 0.6,
            "negative_sentiment": "négatif",
            "high_stress_indicators": ["tension", "stress", "inquiétude"]
        }

