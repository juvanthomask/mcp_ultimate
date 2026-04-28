"""Document loading utilities for markdown and PDF files."""

from pathlib import Path

import pdfplumber
from langchain_core.documents import Document
from rich.console import Console


class DocumentLoader:
    """Load source documents and normalize them into LangChain Document objects."""

    def __init__(self, console: Console | None = None) -> None:
        """Create a loader with an optional Rich console for output."""
        self.console = console or Console()

    def load_markdown(self, path: Path) -> list[Document]:
        """Load a markdown file as a single Document."""
        text: str = path.read_text(encoding="utf-8")
        document = Document(
            page_content=text,
            metadata={
                "source": path.name,
                "type": "markdown",
            },
        )
        return [document]

    def load_pdf(self, path: Path) -> list[Document]:
        """Load a PDF file page by page into Documents."""
        documents: list[Document] = []
        with pdfplumber.open(path) as pdf:
            for page_index, page in enumerate(pdf.pages, start=1):
                extracted_text: str = page.extract_text() or ""
                if not extracted_text.strip():
                    continue  # Skip empty pages so we do not store useless vectors.
                documents.append(
                    Document(
                        page_content=extracted_text,
                        metadata={
                            "source": path.name,
                            "page": page_index,
                            "type": "pdf",
                        },
                    )
                )
        return documents

    def load_directory(self, dir_path: Path) -> list[Document]:
        """Load all supported documents from a directory recursively."""
        if not dir_path.exists():
            raise FileNotFoundError(f"Documents directory does not exist: {dir_path}")
        if not dir_path.is_dir():
            raise NotADirectoryError(f"Provided path is not a directory: {dir_path}")

        supported_files: int = 0
        loaded_documents: list[Document] = []
        skipped_files: int = 0

        for file_path in sorted(dir_path.rglob("*")):
            if not file_path.is_file():
                continue

            suffix: str = file_path.suffix.lower()
            if suffix == ".md":
                loaded_documents.extend(self.load_markdown(file_path))
                supported_files += 1
            elif suffix == ".pdf":
                loaded_documents.extend(self.load_pdf(file_path))
                supported_files += 1
            else:
                skipped_files += 1
                self.console.print(f"[yellow]Skipping unsupported file:[/yellow] {file_path.name}")

        self.console.print(
            "[bold cyan]Load summary:[/bold cyan] "
            f"{supported_files} files loaded, {len(loaded_documents)} documents/pages created, "
            f"{skipped_files} files skipped."
        )
        return loaded_documents
