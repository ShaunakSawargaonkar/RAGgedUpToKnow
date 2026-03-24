from langgraph.graph import END, StateGraph

from app.graph.nodes import generate, retrieve
from app.graph.state import RAGState


def _build_graph():
    builder = StateGraph(RAGState)
    builder.add_node("retrieve", retrieve)
    builder.add_node("generate", generate)
    builder.set_entry_point("retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", END)
    return builder.compile()


# Compiled once at import time; reused across all requests.
rag_graph = _build_graph()
