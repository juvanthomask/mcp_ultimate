"""CLI entry point for the Knowledgeflow Phase 1 RAG pipeline."""

from argparse import ArgumentParser, Namespace

from rich.console import Console
from rich.panel import Panel
from rich.pretty import pprint

from knowledgeflow.agent.graph import build_graph
from knowledgeflow.agent.state import AgentState
from knowledgeflow.config import Settings
from knowledgeflow.embedder import VectorStore
from knowledgeflow.loader import DocumentLoader
from knowledgeflow.retriever import Retriever
from knowledgeflow.splitter import ChunkSplitter


def build_parser() -> ArgumentParser:
    """Construct CLI argument parser with ingest/query commands."""
    parser = ArgumentParser(description="Knowledgeflow: minimal RAG learning CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("ingest", help="Load, split, embed, and store documents.")

    query_parser = subparsers.add_parser("query", help="Ask a question over ingested documents.")
    query_parser.add_argument("question", type=str, help="Question to ask the RAG system.")
    query_parser.add_argument(
        "--debug",
        action="store_true",
        help="Print the full formatted context sent to the LLM.",
    )

    return parser


def run_ingest(config: Settings, console: Console) -> None:
    """Run the ingest pipeline from raw docs to persisted vectors."""
    loader = DocumentLoader(console=console)
    splitter = ChunkSplitter(config=config, console=console)
    vector_store = VectorStore(config=config, console=console)

    documents = loader.load_directory(config.documents_path)
    if not documents:
        console.print("[red]No supported documents were loaded. Nothing to ingest.[/red]")
        return

    chunks = splitter.split(documents)
    vector_store.clear()
    vector_store.add_documents(chunks)
    console.print(
        f"[bold green]Loaded {len(documents)} docs/pages · "
        f"Split into {len(chunks)} chunks · Stored {len(chunks)} vectors[/bold green]"
    )


def run_query(config: Settings, question: str, debug: bool, console: Console) -> None:
    """Run a LangGraph agent query workflow over an ingested vector store."""
    vector_store = VectorStore(config=config, console=console)
    if vector_store.is_empty():
        console.print(
            "[red]No documents ingested yet. Run: python main.py ingest[/red]"
        )
        return

    retriever = Retriever(vector_store=vector_store, config=config)
    agent = build_graph(config=config, retriever=retriever, console=console)

    initial_state: AgentState = {
        "query": question,
        "original_query": question,
        "query_type": "",
        "retrieved_chunks": [],
        "context": "",
        "answer": "",
        "confidence_score": 0.0,
        "critique_reasoning": "",
        "retry_count": 0,
        "sources": [],
        "final_answer": "",
        "answer_metadata": {},
    }

    console.print("\n[bold]Running KnowledgeFlow agent...[/bold]\n")
    final_state = agent.invoke(initial_state)

    console.print(Panel(final_state["final_answer"], title="Answer", border_style="green"))
    console.print(f"Query type:  [cyan]{final_state['query_type']}[/cyan]")
    console.print(f"Confidence:  [cyan]{final_state['confidence_score']:.2f}[/cyan]")
    if final_state["retry_count"] > 0:
        console.print(f"Retries:     [yellow]{final_state['retry_count']}[/yellow]")

    console.print("\n[bold]Sources used:[/bold]")
    for source in final_state["sources"]:
        console.print(
            f"  • {source['source']}  "
            f"(chunk {source['chunk_index']}, {source['char_count']} chars)"
        )

    if debug:
        console.print("\n[bold dim]Full agent state (debug):[/bold dim]")
        pprint(final_state)


def main() -> None:
    """Program entry point."""
    console = Console()
    parser = build_parser()
    args: Namespace = parser.parse_args()

    try:
        config = Settings.from_env()
    except ValueError as exc:
        console.print(f"[red]Configuration error:[/red] {exc}")
        return

    if args.command == "ingest":
        run_ingest(config=config, console=console)
    elif args.command == "query":
        run_query(config=config, question=args.question, debug=args.debug, console=console)


if __name__ == "__main__":
    main()
