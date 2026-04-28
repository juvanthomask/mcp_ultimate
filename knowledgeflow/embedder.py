"""Embedding and persistent vector storage utilities."""

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn

from knowledgeflow.config import Settings


class VectorStore:
    """Wrapper around Chroma for local, persistent vector storage."""

    def __init__(self, config: Settings, console: Console | None = None) -> None:
        """Initialize embedding model and Chroma collection."""
        self.console = console or Console()
        self.config = config
        self.embeddings = OpenAIEmbeddings(
            model=config.embedding_model,
            api_key=config.github_token,
            base_url=config.github_models_base_url,
        )
        # A vector store keeps three linked things: embedding vectors, original chunk text,
        # and metadata (source, page, chunk index, etc.) so we can retrieve and cite context.
        self.store = Chroma(
            collection_name="knowledgeflow",
            embedding_function=self.embeddings,
            persist_directory=str(config.chroma_path),
        )

    def is_empty(self) -> bool:
        """Return True when no vectors are currently stored."""
        count: int = self.store._collection.count()
        return count == 0

    def add_documents(self, chunks: list[Document]) -> None:
        """Add chunk documents to Chroma in small batches with progress."""
        if not chunks:
            self.console.print("[yellow]No chunks provided for embedding.[/yellow]")
            return

        batch_size: int = 100
        total_batches: int = (len(chunks) + batch_size - 1) // batch_size

        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total} batches"),
            TimeElapsedColumn(),
            console=self.console,
        ) as progress:
            task_id = progress.add_task("Embedding and storing chunks", total=total_batches)

            for start in range(0, len(chunks), batch_size):
                batch: list[Document] = chunks[start : start + batch_size]
                # Embedding maps each text chunk into ~1536 floating-point numbers
                # so semantically similar texts end up close together in vector space.
                self.store.add_documents(batch)
                progress.advance(task_id, 1)

        stored_vectors: int = self.store._collection.count()
        self.console.print(f"[green]Vector store now contains {stored_vectors} vectors.[/green]")

    def clear(self) -> None:
        """Delete and recreate the Chroma collection."""
        self.store.delete_collection()
        self.store = Chroma(
            collection_name="knowledgeflow",
            embedding_function=self.embeddings,
            persist_directory=str(self.config.chroma_path),
        )
        self.console.print("[yellow]Vector store cleared and reinitialized.[/yellow]")
