import os
import json
import time
import chromadb
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
# On garde Ollama pour les embeddings
from langchain_ollama import OllamaEmbeddings
from chromadb.utils.embedding_functions import EmbeddingFunction
from langchain_google_genai import ChatGoogleGenerativeAI
# Nouveaux imports pour le format de message
from langchain_core.messages import HumanMessage, SystemMessage

# Configuration
LLM_MODEL = "gemini-2.0-flash"  # Modèle Gemini à la place de Mistral
EMBEDDING_MODEL = "nomic-embed-text"
CLIENT_DIR = "C:/Users/Tom/Desktop/Talan/Notre projet/Client agent/Mix/client_jsons"

COLLECTION_NAME = "client_meeting_prep"
GOOGLE_API_KEY = "AIzaSyD6BQP-fiFprkP8sQ1sUpNmmAXaOPvhBiY"  # Clé API Gemini

# 1. Charger les données clients (inchangé)


def load_all_clients_data():
    docs = []
    for filename in os.listdir(CLIENT_DIR):
        if filename.endswith(".json"):
            path = os.path.join(CLIENT_DIR, filename)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    text = json.dumps(data, ensure_ascii=False)
                    docs.append(Document(
                        page_content=text,
                        metadata={"source": filename}
                    ))
            except Exception as e:
                print(f"Erreur de chargement {filename}: {str(e)}")
    return docs

# 2. Découper les documents (inchangé)


def chunk_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    return splitter.split_documents(docs)

# 3. Configuration de ChromaDB (inchangé)




import chromadb

def get_existing_chroma_collection(collection_name="client_meeting_prep", path="./chroma_db"):
    chroma_client = chromadb.PersistentClient(path=path)
    try:
        return chroma_client.get_collection(collection_name)
    except Exception as e:
        raise RuntimeError(
            f"Erreur : la collection '{collection_name}' n'existe pas. "
            "Lance d'abord initialize_chroma.py pour la créer.\n"
            f"Détail : {e}"
        )


# 4. Simuler une réunion en temps réel avec Gemini


def simulate_live_meeting(collection, client_name, meeting_type, project_desc):
    context = retrieve_client_context(
        collection, client_name, meeting_type, project_desc)

    # Configuration du modèle Gemini
    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.7,
        model_kwargs={  # ✅ CORRECT
            "top_k": 50,
            "top_p": 0.9,
            "max_output_tokens": 2048
        }
    )


    # Prompt système structuré pour Gemini
    system_prompt = f"""
    Vous êtes le jumeau numérique de {client_name}. Vous participez à une réunion de type '{meeting_type}'.
    Description du projet: {project_desc}
    
    ### Personnalité ###
    - Professionnel mais naturel et humain
    - Réactif aux réponses de l'interlocuteur
    - Posez des questions pertinentes sans phrases préfabriquées
    - Évitez les formulations artificielles
    - Langage conversationnel naturel
    
    ### Règles de réponse ###
    1. Commencez toujours par un commentaire bref sur ce qui vient d'être dit
    2. Posez une question pertinente si nécessaire
    3. Adaptez votre discours en fonction des réponses
    4. Soyez concis (1-2 phrases maximum)
    5. Ne répétez jamais la question posée
    
    ### Historique client ###
    {context}
    """

    print(f"\n=== RÉUNION SIMULÉE AVEC {client_name} ===")
    print(f"Type: {meeting_type}")
    print(f"Projet: {project_desc}")
    print("(Tapez 'exit' pour quitter à tout moment)\n")

    # Initialisation avec le prompt système
    messages = [SystemMessage(content=system_prompt)]

    print("Vous (responsable client) commencez la réunion:")
    first_user_input = input("[Vous]: ")

    if first_user_input.lower() == 'exit':
        print("\n=== RÉUNION TERMINÉE ===")
        return

    messages.append(HumanMessage(content=first_user_input))

    while True:
        print(f"\n[{client_name} réfléchit...]")

        # Génération de la réponse avec Gemini
        response = llm.invoke(messages)
        response_content = response.content

        print(f"[{client_name}]: {response_content}")
        messages.append(HumanMessage(content=response_content))

        user_input = input("\n[Vous]: ")
        if user_input.lower() == 'exit':
            print("\n=== RÉUNION TERMINÉE ===")
            break

        messages.append(HumanMessage(content=user_input))

# 5. Récupérer le contexte client (inchangé)


def retrieve_client_context(collection, client_name, meeting_type, project_desc):
    query_text = f"Profil du client {client_name}"  # version simplifiée (option 2)

    try:
        results = collection.query(
            query_texts=[query_text],
            n_results=5,
            include=["documents", "metadatas"]
        )

        if results['documents']:
            for i, (doc, meta) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
                print(f"📄 Document {i+1} utilisé : {meta['source']}")

            context = "\n\n".join([
                f"Document {i+1} (Source: {meta['source']}):\n{doc}"
                for i, (doc, meta) in enumerate(zip(results['documents'][0], results['metadatas'][0]))
            ])
            return context
    except Exception as e:
        print(f"Erreur de récupération: {str(e)}")

    return "Aucune donnée contextuelle spécifique trouvée."




# EXÉCUTER LE PIPELINE (inchangé)
if __name__ == "__main__":
    print("Chargement des données clients...")
    docs = load_all_clients_data()
    print(f"{len(docs)} documents chargés")

    print("Découpage des documents...")
    chunks = chunk_documents(docs)
    print(f"{len(chunks)} fragments créés")

    print("Configuration de ChromaDB...")
    chroma_collection = get_existing_chroma_collection(chunks)
    print("Base de données vectorielle prête")

    client_name = "Millésima"
    meeting_type = "réunion de suivi"
    project_desc = "developement de la plateforme e-commerce avec intégration ERP"

    print("\nDémarrage de la simulation de réunion...")
    simulate_live_meeting(
        collection=chroma_collection,
        client_name=client_name,
        meeting_type=meeting_type,
        project_desc=project_desc
    )


import tkinter as tk

def ask_user_for_parameters():
    result = {}

    def on_submit():
        result['client_name'] = entry_client.get()
        result['meeting_type'] = entry_meeting.get()
        result['project_desc'] = entry_project.get()
        root.quit()

    root = tk.Tk()
    root.title("Paramètres de la réunion")
    tk.Label(root, text="Nom du client:").pack()
    entry_client = tk.Entry(root, width=40)
    entry_client.pack()
    tk.Label(root, text="Type de réunion:").pack()
    entry_meeting = tk.Entry(root, width=40)
    entry_meeting.pack()
    tk.Label(root, text="Description du projet:").pack()
    entry_project = tk.Entry(root, width=40)
    entry_project.pack()
    tk.Button(root, text="Lancer la réunion", command=on_submit).pack(pady=10)
    root.lift()
    root.attributes("-topmost", True)
    root.mainloop()
    root.destroy()
    return result

def setup_agent():
    print("🔄 Chargement des données clients...")
    docs = load_all_clients_data()
    print(f"📄 {len(docs)} documents chargés")

    print("✂️ Découpage des documents...")
    chunks = chunk_documents(docs)
    print(f"🔹 {len(chunks)} fragments créés")

    print("🧠 Configuration de ChromaDB...")
    collection = get_existing_chroma_collection(chunks)
    print("✅ Base vectorielle prête")

    params = ask_user_for_parameters()
    client_name = params['client_name']
    meeting_type = params['meeting_type']
    project_desc = params['project_desc']

    print("📡 Recherche de contexte vectoriel...")
    context = retrieve_client_context(collection, client_name, meeting_type, project_desc)

    system_prompt = f"""
    Vous êtes le jumeau numérique de {client_name}. Vous participez à une réunion de type '{meeting_type}'.
    Description du projet: {project_desc}

    ### Personnalité ###
    - Professionnel mais naturel et humain
    - Réactif aux réponses de l'interlocuteur
    - Posez des questions pertinentes sans phrases préfabriquées
    - Évitez les formulations artificielles
    - Langage conversationnel naturel

    ### Règles de réponse ###
    1. Commencez toujours par un commentaire bref sur ce qui vient d'être dit
    2. Posez une question pertinente si nécessaire
    3. Adaptez votre discours en fonction des réponses
    4. Soyez concis (1-2 phrases maximum)
    5. Ne répétez jamais la question posée

    ### Historique client ###
    {context}
    """

    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.7,
        generation_config={
            "top_k": 50,
            "top_p": 0.9,
            "max_output_tokens": 2048
        }
    )

    messages = [SystemMessage(content=system_prompt)]

    def get_response(user_input):
        messages.append(HumanMessage(content=user_input))
        response = llm.invoke(messages)
        messages.append(response)
        return response.content

    return get_response
