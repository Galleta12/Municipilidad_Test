import os
import numpy as np
from typing import Optional, Tuple, Dict, Any, TypedDict

from dotenv import load_dotenv
load_dotenv()

from app.utils.embeddings import cosine_similarity
from app.tramites.tramites_dic import diccionario_tramites_lima

from langchain_community.chat_models import ChatOpenAI
from langgraph.graph import StateGraph, END
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Instantiate models once
embedding_model = "text-embedding-ada-002"
llm = ChatOpenAI(model="gpt-4o", temperature=0)

# --- Define the state schema ---
class GraphState(TypedDict):
    message: str
    category: Optional[str]
    response: Optional[str]
    history: list

# --- Graph Node Functions ---
def start_node(state: GraphState) -> GraphState:
    state.setdefault("history", [])
    return state

def embed_and_classify(state: GraphState) -> GraphState:
    message = state["message"]
    msg_emb = embed_text(message)

    sims = {
        e["palabra_clave"]: cosine_similarity(msg_emb, embed_text(e["palabra_clave"]))
        for e in diccionario_tramites_lima
    }
    best_kw, best_score = max(sims.items(), key=lambda kv: kv[1])
    threshold = 0.5
    if best_score < threshold:
        state["category"] = None
    else:
        state["category"] = next(
            (e["categoria"] for e in diccionario_tramites_lima if e["palabra_clave"] == best_kw),
            None
        )
    return state

def embed_text(text: str) -> np.ndarray:
    resp = client.embeddings.create(
        model=embedding_model,
        input=[text]
    )
    return np.array(resp.data[0].embedding)

def chat_response(state: GraphState) -> GraphState:
    message = state["message"]
    category = state.get("category")

    if category is None:
        state["response"] = "Lo siento, solo puedo ayudar con trámites municipales de Lima."
        return state

    system_prompt = (
        "Eres un asistente experto SOLO en trámites municipales de Lima "
        f"(categoría: {category}). Responde únicamente preguntas sobre este tema. "
        "Si te preguntan algo fuera de este dominio, di: "
        "“Lo siento, solo puedo ayudar con trámites municipales de Lima.”"
    )

    chat = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message}
    ])
    state["response"] = chat.content
    state["history"].append({"user": message, "assistant": chat.content})
    return state

# --- LangGraph Setup ---
def build_graph():
    builder = StateGraph(GraphState)
    builder.add_node("start", start_node)
    builder.add_node("classify", embed_and_classify)
    builder.add_node("chat", chat_response)

    builder.set_entry_point("start")
    builder.add_edge("start", "classify")
    builder.add_edge("classify", "chat")
    builder.add_edge("chat", END)

    return builder.compile()

class LLMService:
    """
    Service that uses LangGraph to classify and generate answers.
    """
    def __init__(self):
        self.graph = build_graph()

    def run(self, message: str, history: Optional[list] = None) -> Tuple[Optional[str], str]:
        state: GraphState = {"message": message, "history": history or [], "category": None, "response": None}
        final_state = self.graph.invoke(state)
        return final_state.get("category"), final_state.get("response")
