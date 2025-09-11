# app/services/llm_service.py
import os
import time
from typing import Optional, Tuple, TypedDict, List

from dotenv import load_dotenv
load_dotenv()

from app.tramites.tramites_dic import diccionario_tramites_lima
from app.services.embedding_index import TramiteIndex, embed_normalized  # <-- your index

from langchain_community.chat_models import ChatOpenAI
from langgraph.graph import StateGraph, END

# --- Instantiate models once ---
llm = ChatOpenAI(model="gpt-4o", temperature=0)

# Build the precomputed index once (uses your TramiteIndex)
indexer = TramiteIndex(diccionario_tramites_lima)

THRESHOLD = 0.55  # tune 0.50–0.60 with your logs

# --- Define the state schema ---
class GraphState(TypedDict):
    message: str
    category: Optional[str]
    response: Optional[str]
    history: List[dict]
    _timing: dict  # internal timing bag

# --- Graph Node Functions ---
def start_node(state: GraphState) -> GraphState:
    state.setdefault("history", [])
    state["_timing"] = {"t0": time.perf_counter()}
    return state

def embed_and_classify(state: GraphState) -> GraphState:
    t1 = time.perf_counter()
    q_vec = embed_normalized(state["message"])          # (D,)
    idx, score = indexer.most_similar_dot(q_vec)        # cosine via dot on normalized vecs
    state["category"] = indexer.categories[idx] if score >= THRESHOLD else None
    t2 = time.perf_counter()

    state["_timing"]["classify_s"] = (t2 - t1)  # seconds
    print(f"[TIMING] classify: {state['_timing']['classify_s']:.3f} s "
          f"(score={score:.3f}, category={state['category']})")
    return state

def chat_response(state: GraphState) -> GraphState:
    message = state["message"]
    category = state.get("category")

    if category is None:
        state["response"] = "Lo siento, solo puedo ayudar con trámites municipales de Lima."
        t_end = time.perf_counter()
        state["_timing"]["total_s"] = (t_end - state["_timing"]["t0"])  # seconds
        print("[TIMING] chat: skipped (out-of-domain)")
        print(f"[TIMING] total: {state['_timing']['total_s']:.3f} s")
        return state

    system_prompt = (
        "Eres un asistente experto SOLO en trámites municipales de Lima "
        f"(categoría: {category}). Responde únicamente preguntas sobre este tema. "
        "Si te preguntan algo fuera de este dominio, di: "
        "“Lo siento, solo puedo ayudar con trámites municipales de Lima.”"
    )

    t3 = time.perf_counter()
    chat = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message},
    ])
    t4 = time.perf_counter()

    state["response"] = chat.content
    state["history"].append({"user": message, "assistant": chat.content})

    state["_timing"]["chat_s"] = (t4 - t3)            # seconds
    state["_timing"]["total_s"] = (t4 - state["_timing"]["t0"])  # seconds
    print(f"[TIMING] chat: {state['_timing']['chat_s']:.3f} s")
    print(f"[TIMING] total: {state['_timing']['total_s']:.3f} s")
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
        state: GraphState = {
            "message": message,
            "history": history or [],
            "category": None,
            "response": None,
            "_timing": {},
        }
        final_state = self.graph.invoke(state)
        return final_state.get("category"), final_state.get("response")
