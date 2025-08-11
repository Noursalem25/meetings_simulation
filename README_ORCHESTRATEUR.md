# Orchestrateur LangGraph - Simulation Réunion Client

## 🎯 Vue d'ensemble

Ce projet implémente une architecture LangGraph complète pour orchestrer des agents IA lors de simulations de réunions client. Le système connecte plusieurs agents spécialisés pour créer une expérience de simulation réaliste et interactive.

## 🏗️ Architecture

### Agents Connectés

1. **Agent Digital Twin** (`DigitalTwinAgent`)
   - Simule le comportement d'un client réel
   - Utilise les données clients stockées dans `digitalTwin/client_jsons/`
   - Génère des réponses contextuelles basées sur le type de réunion

2. **Agent d'Analyse Comportementale** (`BehavioralAnalysisAgent`)
   - Analyse les expressions faciales en temps réel
   - Détecte les émotions (Happy, Sad, Angry, etc.)
   - Mesure l'engagement et la confiance
   - Utilise le modèle `fer2013_mini_XCEPTION.119-0.65.hdf5`

3. **Agent d'Analyse Vocale et Sémantique** (`VocalSemanticAgent`)
   - Analyse les caractéristiques vocales (ton, rythme, volume)
   - Analyse le contenu sémantique de la conversation
   - Détecte le sentiment et les thèmes principaux

4. **Agent Assistant** (`AssistantAgent`)
   - Fournit une assistance en temps réel au manager
   - Détecte les situations nécessitant une intervention
   - Donne des conseils contextuels

5. **Agent de Feedback** (`FeedbackAgent`)
   - Génère un rapport final de performance
   - Calcule un score global
   - Fournit des remarques, conseils et scénarios d'entraînement

### Flux de Données

```
Manager Input → Digital Twin → Behavioral Analysis → Vocal/Semantic Analysis → Assistant Check → Real-time Feedback → Loop
                                                                                    ↓
                                                                              Final Feedback (End)
```

## 🚀 Installation

### Prérequis

- Python 3.8+
- Webcam (pour l'analyse comportementale)
- Microphone (pour l'analyse vocale)
- Clé API Gemini

### Installation des dépendances

```bash
pip install -r requirements_orchestrator.txt
```

### Configuration

1. Créer un fichier `.env` à la racine du projet :
```env
GEMINI_API_KEY=votre_clé_api_gemini
```

2. Vérifier que les fichiers clients sont présents dans `digitalTwin/client_jsons/`

3. Vérifier que le modèle comportemental est présent dans `analyse_comportementale/`

## 📖 Utilisation

### Mode Ligne de Commande

```bash
python main_langgraph_orchestrator.py
```

### Mode API

```bash
python api_orchestrator.py
```

L'API sera accessible sur `http://localhost:8001`

### Tests

```bash
python test_orchestrator.py
```

## 🔌 API Endpoints

### Réunions

- `POST /meetings/start` - Démarrer une nouvelle réunion
- `POST /meetings/{meeting_id}/input` - Ajouter une entrée du manager
- `POST /meetings/{meeting_id}/end` - Terminer une réunion
- `GET /meetings/{meeting_id}/status` - Statut d'une réunion
- `GET /meetings` - Liste des réunions actives
- `DELETE /meetings/{meeting_id}` - Forcer la fin d'une réunion

### Configuration

- `GET /clients` - Clients disponibles
- `GET /meeting-types` - Types de réunions supportés
- `GET /health` - Santé de l'API

### WebSocket

- `WS /ws/{meeting_id}` - Connexion WebSocket pour mises à jour temps réel

## 📊 Types de Réunions Supportés

- `présentation_projet` - Présentation de projet
- `négociation` - Négociation commerciale
- `suivi_client` - Suivi client
- `découverte_besoins` - Découverte de besoins
- `démo_produit` - Démonstration produit
- `réunion_générale` - Réunion générale

## 👥 Clients Disponibles

- `altyn`
- `bouygues_telecom`
- `bpifrance`
- `distalmotion`
- `millesima`

## 🔧 Configuration Avancée

### Modifier la configuration

Éditez `config.py` pour ajuster :
- Seuils d'assistance
- Poids des scores
- Paramètres d'analyse
- Types de réunions
- Clients disponibles

### Ajouter un nouveau client

1. Créer un fichier JSON dans `digitalTwin/client_jsons/`
2. Ajouter le nom du client dans `Config.AVAILABLE_CLIENTS`

### Ajouter un nouveau type de réunion

1. Ajouter le type dans `Config.MEETING_TYPES`
2. Créer un template de prompt dans `Config.get_meeting_prompt_template()`

## 🧪 Tests

Le script `test_orchestrator.py` teste :
- Configuration du système
- Initialisation des agents
- Fonctionnement de l'orchestrateur
- Endpoints API
- Génération de feedback

## 📈 Métriques et Feedback

### Score Global

Le score est calculé sur 100 points avec les pondérations :
- Analyse comportementale : 30%
- Analyse vocale : 20%
- Analyse sémantique : 30%
- Facteurs conversationnels : 20%

### Feedback en Temps Réel

L'assistant intervient automatiquement quand :
- Émotions négatives détectées
- Faible confiance dans l'analyse
- Clarté vocale faible
- Sentiment négatif détecté

### Rapport Final

Le rapport final inclut :
- Score global de performance
- Remarques détaillées
- Conseils d'amélioration
- Scénarios d'entraînement

## 🔍 Dépannage

### Erreurs courantes

1. **Clé API manquante**
   - Vérifier le fichier `.env`
   - S'assurer que `GEMINI_API_KEY` est défini

2. **Modèle comportemental introuvable**
   - Vérifier que `fer2013_mini_XCEPTION.119-0.65.hdf5` est présent
   - Le système fonctionnera sans webcam en mode simulation

3. **Fichiers clients manquants**
   - Vérifier le répertoire `digitalTwin/client_jsons/`
   - Créer des fichiers JSON pour les clients

### Logs

Les logs sont affichés dans la console. Pour plus de détails, ajoutez :
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contribution

Pour contribuer au projet :

1. Fork le repository
2. Créer une branche feature
3. Implémenter les modifications
4. Ajouter des tests
5. Soumettre une pull request

## 📄 Licence

Ce projet est sous licence MIT.

## 🆘 Support

Pour toute question ou problème :
1. Consulter la documentation
2. Exécuter les tests
3. Vérifier la configuration
4. Ouvrir une issue sur GitHub

---

**Note** : Ce système est conçu pour l'entraînement et la simulation. Les données d'analyse sont simulées en l'absence de webcam/microphone.

