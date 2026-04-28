"""Node implementations for the Phase 2 KnowledgeFlow agent.

Why pure functions for nodes?
Each node takes the full state and returns only what it changed.
This makes nodes testable in isolation - you can call
query_router({'query': 'what is the revenue?', ...}) and check
the output without running the full graph.
"""

import json
from typing import Any

from langchain_openai import ChatOpenAI
from rich.console import Console

from knowledgeflow.agent.prompts import (
    ANSWER_PROMPT,
    REWRITER_PROMPT,
    ROUTER_PROMPT,
    SELF_CRITIQUE_PROMPT,
)
from knowledgeflow.agent.state import AgentState
from knowledgeflow.config import Settings
from knowledgeflow.retriever import Retriever


def _extract_json(text: str) -> dict[str, Any]:
    """Best-effort JSON extraction for robust LLM response parsing."""
    raw = text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(raw[start : end + 1])
        raise


class AgentNodes:
    """Container exposing pure node functions with shared dependencies."""

    def __init__(self, config: Settings, retriever: Retriever, console: Console | None = None) -> None:
        """Initialize reusable dependencies used by each node function."""
        self.config = config
        self.retriever = retriever
        self.console = console or Console()
        self.llm = ChatOpenAI(
            model=config.model_name,
            api_key=config.github_token,
            base_url=config.github_models_base_url,
            temperature=0,
        )

    def query_router(self, state: AgentState) -> dict[str, Any]:
        """Classify the incoming query into factual/summarisation/multi_hop.

        Reads:
            - state["query"]
        Writes:
            - state["query_type"]
        """
        response = self.llm.invoke(ROUTER_PROMPT.format_messages(question=state["query"]))
        raw = str(response.content).strip()
        query_type = "factual"
        reasoning = "Fallback classification due to parsing issue."
        try:
            parsed = _extract_json(raw)
            candidate = str(parsed.get("query_type", "factual")).strip().lower()
            if candidate in {"factual", "summarisation", "multi_hop"}:
                query_type = candidate
            reasoning = str(parsed.get("reasoning", reasoning)).strip()
        except json.JSONDecodeError:
            self.console.print("[yellow]Router JSON parse failed; defaulting query_type to factual.[/yellow]")
        self.console.print(f"[cyan]Query type:[/cyan] {query_type} - {reasoning}")
        return {"query_type": query_type}

    def retriever_node(self, state: AgentState) -> dict[str, Any]:
        """Retrieve candidate chunks, format context, and normalize source metadata.

        Reads:
            - state["query"]
            - state["retry_count"]
        Writes:
            - state["retrieved_chunks"]
            - state["context"]
            - state["sources"]
        """
        chunks = self.retriever.retrieve(state["query"])
        context = self.retriever.format_context(chunks) if chunks else ""
        sources = [
            {
                "source": str(chunk.metadata.get("source", "unknown")),
                "chunk_index": int(chunk.metadata.get("chunk_index", -1)),
                "char_count": int(chunk.metadata.get("char_count", len(chunk.page_content))),
            }
            for chunk in chunks
        ]
        if state["retry_count"] > 0:
            self.console.print(
                f"[yellow]Retry {state['retry_count']}: retrieved {len(chunks)} chunks for rewritten query[/yellow]"
            )
        else:
            self.console.print(f"Retrieved {len(chunks)} chunks")
        return {"retrieved_chunks": chunks, "context": context, "sources": sources}

    def answer_generator_node(self, state: AgentState) -> dict[str, Any]:
        """Generate grounded answer using original question and retrieved context.

        Reads:
            - state["original_query"]
            - state["context"]
            - state["query_type"]
            - state["retry_count"]
        Writes:
            - state["answer"]
            - state["final_answer"]
            - state["answer_metadata"]
        """
        response = self.llm.invoke(
            ANSWER_PROMPT.format_messages(context=state["context"], question=state["original_query"])
        )
        answer = str(response.content).strip()
        answer_metadata: dict[str, Any] = {
            "query_type": state["query_type"],
            "retry_count": state["retry_count"],
        }
        if state["retry_count"] > 0:
            answer_metadata["note"] = "Generated after at least one rewrite+retrieve retry cycle."
        self.console.print(f"Answer generated ({len(answer)} chars)")
        return {"answer": answer, "final_answer": answer, "answer_metadata": answer_metadata}

    def self_critique_node(self, state: AgentState) -> dict[str, Any]:
        """Evaluate answer faithfulness to retrieved context and produce confidence.

        Reads:
            - state["original_query"]
            - state["context"]
            - state["answer"]
        Writes:
            - state["confidence_score"]
            - state["critique_reasoning"]
        """
        # Without this node, the agent blindly returns whatever the LLM generates.
        # Self-critique catches cases where retrieved chunks are off-topic and
        # the LLM has started hallucinating to fill the gap.
        if not state["context"].strip():
            score = 0.0
            reasoning = "No supporting context was retrieved, so faithfulness confidence is low."
            self.console.print("[red]Confidence: 0.00 ![/red]")
            return {"confidence_score": score, "critique_reasoning": reasoning}

        response = self.llm.invoke(
            SELF_CRITIQUE_PROMPT.format_messages(
                question=state["original_query"],
                context=state["context"],
                answer=state["answer"],
            )
        )
        raw = str(response.content).strip()
        score = 0.5
        reasoning = "Fallback confidence because critique JSON parsing failed."
        try:
            parsed = _extract_json(raw)
            score = float(parsed.get("confidence_score", score))
            score = max(0.0, min(1.0, score))
            reasoning = str(parsed.get("reasoning", reasoning)).strip()
        except (json.JSONDecodeError, ValueError, TypeError):
            self.console.print("[yellow]Critique JSON parse failed; using default confidence 0.50.[/yellow]")

        color = "green" if score >= self.config.confidence_threshold else "red"
        marker = "✓" if score >= self.config.confidence_threshold else "!"
        self.console.print(f"[{color}]Confidence: {score:.2f} {marker}[/{color}]")
        return {"confidence_score": score, "critique_reasoning": reasoning}

    def query_rewriter_node(self, state: AgentState) -> dict[str, Any]:
        """Rewrite query for improved retrieval when confidence is low.

        Reads:
            - state["original_query"]
            - state["context"]
            - state["critique_reasoning"]
            - state["retry_count"]
        Writes:
            - state["query"]
            - state["retry_count"]
        """
        response = self.llm.invoke(
            REWRITER_PROMPT.format_messages(
                original_query=state["original_query"],
                context=state["context"],
                critique_reasoning=state["critique_reasoning"],
            )
        )
        rewritten_query = str(response.content).strip().strip('"').strip("'")
        if not rewritten_query:
            rewritten_query = state["original_query"]
        self.console.print(
            f"[yellow]Rewriting query: '{state['query']}' -> '{rewritten_query}'[/yellow]"
        )
        return {"query": rewritten_query, "retry_count": state["retry_count"] + 1}

