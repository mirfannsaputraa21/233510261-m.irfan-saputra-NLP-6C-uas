# main_agent.py
from typing import Literal, TypedDict
from langgraph.graph import StateGraph, END
from llm_services import (
    handle_kata_tunjuk, 
    handle_kata_kerja, 
    handle_kata_sifat, 
    handle_umum
)

class AgentState(TypedDict):
    query: str
    classification: str
    response: str
# node klasifikasi query

def classify_query(state: AgentState):
    query = state["query"].lower()
    
    kata_tunjuk = ["kono", "sono", "ano", "kore", "sore", "are", "tunjuk"]
    kata_kerja = ["taberu", "nomu", "iku", "kuru", "suru", "minum", "makan", "pergi", "datang"]
    kata_sifat = ["ii", "warui", "ookii", "bagus", "buruk", "besar", "kecil"]
    
    if any(word in query for word in kata_tunjuk):
        classification = "KATA_TUNJUK"
    elif any(word in query for word in kata_kerja):
        classification = "KATA_KERJA"
    elif any(word in query for word in kata_sifat):
        classification = "KATA_SIFAT"
    else:
        classification = "UMUM"
    
    print(f"[CLASSIFY] '{state['query']}' → {classification}")
    return {"classification": classification}
# node pemrosesan query
def process_query(state: AgentState):
    query = state["query"]
    classification = state["classification"]
    
    print(f"[PROCESS] Memproses query sebagai {classification}")
    
    if classification == "KATA_TUNJUK":
        response = handle_kata_tunjuk(query)
    elif classification == "KATA_KERJA":
        response = handle_kata_kerja(query)
    elif classification == "KATA_SIFAT":
        response = handle_kata_sifat(query)
    else:
        response = handle_umum(query)
    
    return {"response": response}

def route_query(state: AgentState) -> Literal["process_query", END]:
    if state.get("response"):
        return END
    else:
        return "process_query"
# conditional edge untuk menentukan jalur pemrosesan
def build_agent():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("classify_query", classify_query)
    workflow.add_node("process_query", process_query)
    
    workflow.set_entry_point("classify_query")
    
    workflow.add_conditional_edges(
        "classify_query",
        route_query,
        {
            "process_query": "process_query",
            END: END
        }
    )
    
    workflow.add_edge("process_query", END)
    
    return workflow.compile()

app = build_agent()