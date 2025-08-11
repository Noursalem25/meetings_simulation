# -*- coding: utf-8 -*-
"""
Script de test pour l'orchestrateur LangGraph
"""

from config import Config
from main_langgraph_orchestrator import MeetingOrchestrator
import sys
import os
import json
import time
from datetime import datetime

# Ajouter le répertoire courant au path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def test_configuration():
    """Test de la configuration"""
    print("=== TEST DE CONFIGURATION ===")

    validation = Config.validate_config()
    print(f"Configuration valide: {validation['is_valid']}")

    if validation['errors']:
        print("Erreurs:")
        for error in validation['errors']:
            print(f"  - {error}")

    if validation['warnings']:
        print("Avertissements:")
        for warning in validation['warnings']:
            print(f"  - {warning}")

    print(f"Clients disponibles: {Config.AVAILABLE_CLIENTS}")
    print(f"Types de réunions: {Config.MEETING_TYPES}")
    print()


def test_digital_twin_agent():
    """Test de l'agent Digital Twin"""
    print("=== TEST AGENT DIGITAL TWIN ===")

    try:
        from main_langgraph_orchestrator import DigitalTwinAgent

        agent = DigitalTwinAgent()
        print(f"Agent Digital Twin initialisé")
        print(f"Nombre de clients chargés: {len(agent.client_data)}")

        # Test avec un client
        if Config.AVAILABLE_CLIENTS:
            test_client = Config.AVAILABLE_CLIENTS[0]
            print(f"Test avec le client: {test_client}")

            # Créer un état de test
            test_state = {
                "client_name": test_client,
                "meeting_type": "présentation_projet",
                "project_description": "Test de projet",
                "conversation_history": []
            }

            # Générer une réponse
            result = agent.generate_response(test_state)
            print(
                f"Réponse générée: {result.get('digital_twin_response', 'Aucune réponse')[:100]}...")

        print("✅ Test Digital Twin réussi")

    except Exception as e:
        print(f"❌ Erreur Digital Twin: {e}")

    print()


def test_behavioral_analysis_agent():
    """Test de l'agent d'analyse comportementale"""
    print("=== TEST AGENT ANALYSE COMPORTEMENTALE ===")

    try:
        from main_langgraph_orchestrator import BehavioralAnalysisAgent

        agent = BehavioralAnalysisAgent()
        print("Agent d'analyse comportementale initialisé")

        # Test d'analyse (sans webcam)
        test_state = {
            "facial_analysis": None,
            "messages": []
        }

        result = agent.analyze_behavior(test_state)
        print(f"Analyse comportementale: {result.get('facial_analysis', {})}")

        print("✅ Test analyse comportementale réussi")

    except Exception as e:
        print(f"❌ Erreur analyse comportementale: {e}")

    print()


def test_vocal_semantic_agent():
    """Test de l'agent d'analyse vocale et sémantique"""
    print("=== TEST AGENT ANALYSE VOCALE ET SÉMANTIQUE ===")

    try:
        from main_langgraph_orchestrator import VocalSemanticAgent

        agent = VocalSemanticAgent()
        print("Agent d'analyse vocale et sémantique initialisé")

        # Test avec une conversation
        test_state = {
            "conversation_history": [
                {"manager": "Bonjour, comment allez-vous?",
                    "client": "Très bien, merci!"},
                {"manager": "Parfait, parlons de votre projet.",
                    "client": "D'accord, j'ai besoin d'une solution."}
            ],
            "messages": []
        }

        result = agent.analyze_vocal_semantic(test_state)
        print(f"Analyse vocale: {result.get('vocal_analysis', {})}")
        print(f"Analyse sémantique: {result.get('semantic_analysis', {})}")

        print("✅ Test analyse vocale et sémantique réussi")

    except Exception as e:
        print(f"❌ Erreur analyse vocale et sémantique: {e}")

    print()


def test_assistant_agent():
    """Test de l'agent assistant"""
    print("=== TEST AGENT ASSISTANT ===")

    try:
        from main_langgraph_orchestrator import AssistantAgent

        agent = AssistantAgent()
        print("Agent assistant initialisé")

        # Test avec un état qui nécessite une assistance
        test_state = {
            "client_name": "test_client",
            "meeting_type": "négociation",
            "project_description": "Test",
            "facial_analysis": {"emotion": "Angry", "confidence": 0.2},
            "vocal_analysis": {"clarity": 0.5},
            "semantic_analysis": {"sentiment": "négatif"},
            "conversation_history": [],
            "messages": []
        }

        result = agent.provide_assistance(test_state)
        print(
            f"Assistance fournie: {result.get('real_time_feedback', 'Aucune assistance')}")

        print("✅ Test assistant réussi")

    except Exception as e:
        print(f"❌ Erreur assistant: {e}")

    print()


def test_feedback_agent():
    """Test de l'agent de feedback"""
    print("=== TEST AGENT FEEDBACK ===")

    try:
        from main_langgraph_orchestrator import FeedbackAgent

        agent = FeedbackAgent()
        print("Agent de feedback initialisé")

        # Test avec des données d'analyse
        test_state = {
            "facial_analysis": {
                "emotion": "Happy",
                "confidence": 0.8,
                "engagement": 0.7
            },
            "vocal_analysis": {
                "clarity": 0.8,
                "tone": "positif"
            },
            "semantic_analysis": {
                "sentiment": "positif",
                "clarity": 0.9
            },
            "conversation_history": [
                {"manager": "Bonjour", "client": "Bonjour"},
                {"manager": "Comment allez-vous?", "client": "Très bien"}
            ],
            "messages": []
        }

        result = agent.generate_final_feedback(test_state)
        feedback = result.get('final_feedback', {})
        print(f"Score: {feedback.get('score', 'N/A')}")
        print(f"Remarques: {feedback.get('remarks', [])}")
        print(f"Conseils: {feedback.get('advice', [])}")

        print("✅ Test feedback réussi")

    except Exception as e:
        print(f"❌ Erreur feedback: {e}")

    print()


def test_orchestrator():
    """Test de l'orchestrateur complet"""
    print("=== TEST ORCHESTRATEUR COMPLET ===")

    try:
        orchestrator = MeetingOrchestrator()
        print("Orchestrateur initialisé")

        # Démarrer une réunion de test
        print("Démarrage d'une réunion de test...")
        state = orchestrator.start_meeting(
            client_name=Config.AVAILABLE_CLIENTS[0] if Config.AVAILABLE_CLIENTS else "test_client",
            meeting_type="présentation_projet",
            project_description="Test d'orchestrateur"
        )

        print(f"Réunion démarrée: {state.get('meeting_started')}")
        print(
            f"Réponse Digital Twin: {state.get('digital_twin_response', 'Aucune')[:50]}...")

        # Ajouter une entrée du manager
        print("Ajout d'une entrée manager...")
        updated_state = orchestrator.add_manager_input(
            state, "Bonjour, je suis ravi de vous rencontrer!")

        print(f"Tour actuel: {updated_state.get('current_turn')}")
        print(
            f"Réponse Digital Twin: {updated_state.get('digital_twin_response', 'Aucune')[:50]}...")

        # Terminer la réunion
        print("Terminaison de la réunion...")
        final_state = orchestrator.end_meeting(updated_state)

        feedback = final_state.get('final_feedback', {})
        print(f"Feedback final - Score: {feedback.get('score', 'N/A')}")

        print("✅ Test orchestrateur réussi")

    except Exception as e:
        print(f"❌ Erreur orchestrateur: {e}")
        import traceback
        traceback.print_exc()

    print()


def test_api_endpoints():
    """Test des endpoints API"""
    print("=== TEST ENDPOINTS API ===")

    try:
        import requests

        # URL de base (à ajuster selon votre configuration)
        base_url = "http://localhost:8001"

        # Test de santé
        print("Test endpoint /health...")
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Endpoint /health fonctionne")
        else:
            print(f"❌ Endpoint /health échoué: {response.status_code}")

        # Test des clients disponibles
        print("Test endpoint /clients...")
        response = requests.get(f"{base_url}/clients")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Clients disponibles: {data.get('clients', [])}")
        else:
            print(f"❌ Endpoint /clients échoué: {response.status_code}")

        # Test des types de réunions
        print("Test endpoint /meeting-types...")
        response = requests.get(f"{base_url}/meeting-types")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Types de réunions: {data.get('meeting_types', [])}")
        else:
            print(f"❌ Endpoint /meeting-types échoué: {response.status_code}")

    except requests.exceptions.ConnectionError:
        print("⚠️  API non accessible (serveur non démarré)")
    except Exception as e:
        print(f"❌ Erreur test API: {e}")

    print()


def main():
    """Fonction principale de test"""
    print("🧪 TESTS DE L'ORCHESTRATEUR LANGGRAPH")
    print("=" * 50)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Tests individuels
    test_configuration()
    test_digital_twin_agent()
    test_behavioral_analysis_agent()
    test_vocal_semantic_agent()
    test_assistant_agent()
    test_feedback_agent()
    test_orchestrator()
    test_api_endpoints()

    print("=" * 50)
    print("🎉 TESTS TERMINÉS")
    print()
    print("Pour démarrer l'API:")
    print("  python api_orchestrator.py")
    print()
    print("Pour tester l'orchestrateur en ligne de commande:")
    print("  python main_langgraph_orchestrator.py")


if __name__ == "__main__":
    main()

