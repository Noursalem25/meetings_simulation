from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableLambda
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import TypedDict, List
from agent_setup import load_all_clients_data, chunk_documents, get_existing_chroma_collection, retrieve_client_context, LLM_MODEL, GOOGLE_API_KEY
from Voice import upload_and_transcribe, speak_kokoro

# === STRUCTURE D'ÉTAT ===
class GraphState(TypedDict, total=False):
    client_name: str
    meeting_type: str
    project_desc: str
    messages: List
    user_input: str
    last_response: str

# === NODES ===
def node_construction_initiale(state):
    docs = load_all_clients_data()
    chunks = chunk_documents(docs)
    collection = get_existing_chroma_collection()
    context = retrieve_client_context(collection, state['client_name'], state['meeting_type'], state['project_desc'])
    system_prompt = f"""
    Vous êtes le jumeau numérique de {state['client_name']}. Vous participez à une réunion de type '{state['meeting_type']}'.
    Projet: {state['project_desc']}

    ### Historique client ###
    {context}
    """
    state["messages"] = [SystemMessage(content=system_prompt)]
    return state

def node_generation(state):
    user_input = state["user_input"]
    messages = state["messages"]
    messages.append(HumanMessage(content=user_input))
    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.7,
        model_kwargs={"top_k": 50, "top_p": 0.9, "max_output_tokens": 2048}
    )
    response = llm.invoke(messages)
    messages.append(response)
    state["messages"] = messages
    state["last_response"] = response.content
    return state

# === GRAPH ===
builder = StateGraph(GraphState)
builder.add_node("initialisation", RunnableLambda(node_construction_initiale))
builder.add_node("dialogue", RunnableLambda(node_generation))
builder.set_entry_point("initialisation")
builder.add_edge("initialisation", "dialogue")
builder.add_edge("dialogue", END)
graph = builder.compile()

# === INTERFACES ===
def initialize_graph(client_name, meeting_type, project_desc):
    state = {
        "client_name": client_name,
        "meeting_type": meeting_type,
        "project_desc": project_desc,
        "messages": []  # nécessaire pour éviter erreur future
    }
    return graph, state


def run_graph(graph, state, user_input):
    state["user_input"] = user_input
    state = graph.invoke(state)
    return state, state["last_response"]

# === UI : Tkinter pour choix du client ===
def ask_user_for_parameters():
    import tkinter as tk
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

# === MAIN LOOP ===
if __name__ == "__main__":
    params = ask_user_for_parameters()
    graph, state = initialize_graph(
        client_name=params['client_name'],
        meeting_type=params['meeting_type'],
        project_desc=params['project_desc']
    )
    while True:
        user_input = upload_and_transcribe()
        if user_input.lower() == "exit":
            print("\n=== Réunion terminée ===")
            break
        state, response = run_graph(graph, state, user_input)
        print("🤖 Client:", response)
        speak_kokoro(response)
