"""Text chunking utilities for retrieval-friendly document segments."""

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from rich.console import Console

from knowledgeflow.config import Settings


class ChunkSplitter:
    """Split loaded documents into retrieval chunks with useful metadata."""

    def __init__(self, config: Settings, console: Console | None = None) -> None:
        """Configure splitter behavior from project settings."""
        self.console = console or Console()
        # Recursive splitting tries larger semantic separators first (paragraph, line, space),
        # then falls back to smaller boundaries only when needed, which preserves meaning better
        # than a naive fixed-width splitter that can cut through ideas mid-sentence.
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
        )

    def split(self, documents: list[Document]) -> list[Document]:
        """Split documents into chunks and enrich each chunk's metadata."""
        chunks: list[Document] = []
        chunk_sizes: list[int] = []
        per_source_index: dict[str, int] = {}

        for document in documents:
            source_name: str = str(document.metadata.get("source", "unknown"))
            if source_name not in per_source_index:
                per_source_index[source_name] = 0

            split_docs: list[Document] = self._splitter.split_documents([document])
            for split_doc in split_docs:
                current_index: int = per_source_index[source_name]
                split_doc.metadata = {
                    **document.metadata,  # Preserve original metadata from parent document.
                    **split_doc.metadata,  # Keep any metadata produced by the splitter.
                    "chunk_index": current_index,
                    "char_count": len(split_doc.page_content),
                }
                per_source_index[source_name] = current_index + 1
                chunks.append(split_doc)
                chunk_sizes.append(len(split_doc.page_content))

        if chunk_sizes:
            average_size: float = sum(chunk_sizes) / len(chunk_sizes)
            self.console.print(
                "[bold cyan]Split summary:[/bold cyan] "
                f"total chunks={len(chunks)}, avg size={average_size:.1f}, "
                f"min={min(chunk_sizes)}, max={max(chunk_sizes)}."
            )
        else:
            self.console.print("[yellow]No chunks were produced from the provided documents.[/yellow]")

        return chunks
