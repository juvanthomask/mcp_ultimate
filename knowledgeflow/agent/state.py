"""State schema shared across all LangGraph agent nodes."""

from typing import TypedDict

from langchain_core.documents import Document


class AgentState(TypedDict):
    """Single mutable state object that flows through the graph."""

    # Written initially by main.py and read by router/retriever/rewriter.
    query: str
    # Written initially by main.py and read by critique/rewriter/generator.
    original_query: str
    # Written by query_router and read by answer_generator for observability.
    query_type: str
    # Written by retriever node and read by answer_generator/debug output.
    retrieved_chunks: list[Document]
    # Written by retriever node and read by answer_generator/self_critique/rewriter.
    context: str
    # Written by answer_generator and read by self_critique.
    answer: str
    # Written by self_critique and read by graph routing.
    confidence_score: float
    # Written by self_critique and read by query_rewriter.
    critique_reasoning: str
    # Written by main.py then incremented by query_rewriter and read by retriever/routing.
    retry_count: int
    # Written by retriever node and read by main.py for source rendering.
    sources: list[dict]
    # Written by answer_generator and read by main.py for final display.
    final_answer: str
    # Written by answer_generator (metadata) and used only in debug display.
    answer_metadata: dict

