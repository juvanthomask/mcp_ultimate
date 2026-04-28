"""Graph builder for the Phase 2 KnowledgeFlow agent.

Why LangGraph instead of a simple chain?
A chain is linear: A->B->C, always. A graph has conditional edges -
it can loop, branch, and retry based on runtime state. This matters
because retrieval quality isn't deterministic: sometimes the first
retrieval misses, and we need logic to detect and recover from that.
LangGraph makes that control flow explicit and inspectable.
"""

from pathlib import Path

from langgraph.graph import END, START, StateGraph
from rich.console import Console

from knowledgeflow.agent.nodes import AgentNodes
from knowledgeflow.agent.state import AgentState
from knowledgeflow.config import Settings
from knowledgeflow.retriever import Retriever


def build_graph(config: Settings, retriever: Retriever, console: Console | None = None):
    """Build, compile, and return the KnowledgeFlow Phase 2 agent graph."""
    node_impl = AgentNodes(config=config, retriever=retriever, console=console)
    graph = StateGraph(AgentState)

    graph.add_node("query_router", node_impl.query_router)
    graph.add_node("retriever", node_impl.retriever_node)
    graph.add_node("self_critique", node_impl.self_critique_node)
    graph.add_node("query_rewriter", node_impl.query_rewriter_node)
    graph.add_node("answer_generator", node_impl.answer_generator_node)

    graph.add_edge(START, "query_router")
    graph.add_edge("query_router", "retriever")
    graph.add_edge("retriever", "answer_generator")
    graph.add_edge("answer_generator", "self_critique")
    graph.add_edge("query_rewriter", "retriever")

    def should_retry(state: AgentState) -> str:
        """Route after critique based on confidence and retry budget.

        If confidence is low AND we have retries left, rewrite and retry retrieval.
        Why max retries? Diminishing returns - if rewrites don't improve retrieval,
        the corpus likely does not contain the answer.
        """
        if state["confidence_score"] < config.confidence_threshold and state["retry_count"] < config.max_retries:
            return "rewrite"
        return "done"

    graph.add_conditional_edges(
        "self_critique",
        should_retry,
        {"rewrite": "query_rewriter", "done": END},
    )

    compiled = graph.compile()

    # This auto-generated diagram updates every time the graph is built.
    # Open docs/agent_graph.md in any Mermaid viewer (GitHub renders it natively)
    # to see the current graph structure.
    mermaid_text = compiled.get_graph().draw_mermaid()
    Path("docs/agent_graph.md").write_text(
        f"# KnowledgeFlow Agent Graph\n\n```mermaid\n{mermaid_text}\n```\n",
        encoding="utf-8",
    )

    return compiled

