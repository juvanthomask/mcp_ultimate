"""LangGraph-based query workflow for retrieval-augmented generation."""

from typing import Literal, TypedDict

from langchain_core.documents import Document
from langgraph.graph import END, START, StateGraph
from rich.console import Console

from knowledgeflow.generator import AnswerGenerator
from knowledgeflow.retriever import Retriever


class QueryState(TypedDict):
    """Shared graph state passed between query nodes."""

    question: str
    retrieved_docs: list[Document]
    formatted_context: str
    answer: str
    debug: bool


class QueryStateGraph:
    """Compile and run a simple retrieve->generate state graph."""

    def __init__(
        self,
        retriever: Retriever,
        generator: AnswerGenerator,
        console: Console | None = None,
    ) -> None:
        """Build a reusable graph with retrieval and generation nodes."""
        self.retriever = retriever
        self.generator = generator
        self.console = console or Console()
        self.app = self._build_graph()

    def _retrieve_node(self, state: QueryState) -> QueryState:
        """Retrieve relevant chunks and store formatted context."""
        question = state["question"]
        if state.get("debug", False):
            self.console.print("[cyan]LangGraph[/cyan] node: retrieve")
        docs = self.retriever.retrieve(question)
        context = self.retriever.format_context(docs) if docs else ""
        if state.get("debug", False):
            self.console.print(f"[cyan]LangGraph[/cyan] retrieved {len(docs)} chunks")
        return {
            **state,
            "retrieved_docs": docs,
            "formatted_context": context,
        }

    def _route_after_retrieve(self, state: QueryState) -> Literal["generate", "__end__"]:
        """Branch to generation only when retrieval returns results."""
        if state["retrieved_docs"]:
            if state.get("debug", False):
                self.console.print("[cyan]LangGraph[/cyan] route: retrieve -> generate")
            return "generate"
        if state.get("debug", False):
            self.console.print("[cyan]LangGraph[/cyan] route: retrieve -> end (no docs)")
        return "__end__"

    def _generate_node(self, state: QueryState) -> QueryState:
        """Generate grounded answer from query and retrieved context."""
        if state.get("debug", False):
            self.console.print("[cyan]LangGraph[/cyan] node: generate")
        answer = self.generator.generate(
            query=state["question"],
            context=state["formatted_context"],
        )
        if state.get("debug", False):
            self.console.print("[cyan]LangGraph[/cyan] generation complete")
        return {**state, "answer": answer}

    def _build_graph(self):
        """Assemble and compile the query graph."""
        graph = StateGraph(QueryState)
        graph.add_node("retrieve", self._retrieve_node)
        graph.add_node("generate", self._generate_node)
        graph.add_edge(START, "retrieve")
        graph.add_conditional_edges(
            "retrieve",
            self._route_after_retrieve,
            {"generate": "generate", "__end__": END},
        )
        graph.add_edge("generate", END)
        return graph.compile()

    def run(self, question: str, debug: bool = False) -> QueryState:
        """Execute the graph for a single user question."""
        initial_state: QueryState = {
            "question": question,
            "retrieved_docs": [],
            "formatted_context": "",
            "answer": "",
            "debug": debug,
        }
        if debug:
            self.console.print("[cyan]LangGraph[/cyan] start")
        return self.app.invoke(initial_state)
