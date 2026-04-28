"""CLI entry point for the Knowledgeflow Phase 1 RAG pipeline."""

from argparse import ArgumentParser, Namespace

from rich.console import Console
from rich.panel import Panel

from knowledgeflow.config import Settings
from knowledgeflow.embedder import VectorStore
from knowledgeflow.generator import AnswerGenerator
from knowledgeflow.loader import DocumentLoader
from knowledgeflow.retriever import Retriever
from knowledgeflow.splitter import ChunkSplitter
from knowledgeflow.state_graph import QueryStateGraph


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
    """Run a LangGraph query workflow over an ingested vector store."""
    vector_store = VectorStore(config=config, console=console)
    if vector_store.is_empty():
        console.print(
            "[red]Vector store is empty. Run `python main.py ingest` before querying.[/red]"
        )
        return

    retriever = Retriever(vector_store=vector_store, config=config)
    generator = AnswerGenerator(config=config)
    query_graph = QueryStateGraph(retriever=retriever, generator=generator, console=console)

    state = query_graph.run(question=question, debug=debug)
    retrieved_docs = state["retrieved_docs"]
    if not retrieved_docs:
        console.print(
            "[yellow]No relevant chunks passed the similarity threshold. "
            "Try a broader question or ingest more documents.[/yellow]"
        )
        return

    formatted_context = state["formatted_context"]
    answer = state["answer"]

    console.print(Panel(answer, title="Answer", border_style="green"))

    console.print("[bold]Sources used:[/bold]")
    for document in retrieved_docs:
        source = str(document.metadata.get("source", "unknown"))
        chunk_index = int(document.metadata.get("chunk_index", -1))
        char_count = int(document.metadata.get("char_count", len(document.page_content)))
        console.print(f"  • {source}  (chunk {chunk_index}, {char_count} chars)")

    raw_context = "\n\n".join(
        [
            (
                f"[Source: {doc.metadata.get('source', 'unknown')}, "
                f"chunk {doc.metadata.get('chunk_index', -1)}]\n"
                f"{doc.page_content}"
            )
            for doc in retrieved_docs
        ]
    )
    console.print(Panel(raw_context, title="Retrieved context (debug)", border_style="blue"))

    if debug:
        console.print(
            Panel(
                formatted_context,
                title="Full formatted context sent to LLM (--debug)",
                border_style="magenta",
            )
        )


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
