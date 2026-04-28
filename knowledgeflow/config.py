"""Configuration loading for the Knowledgeflow CLI."""

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(slots=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    # GitHub token used to authenticate against GitHub Models inference endpoints.
    # If this is missing, embedding and generation requests fail with auth errors.
    github_token: str

    # Base URL for the GitHub Models OpenAI-compatible API.
    # Point this to another compatible endpoint only if you intentionally self-host.
    github_models_base_url: str = "https://models.inference.ai.azure.com"

    # Chat model used to generate grounded answers from retrieved context.
    # Larger models can improve reasoning but cost and latency increase.
    model_name: str = "openai/gpt-4o-mini"

    # Embedding model used to convert text chunks into vectors.
    # Stronger embedding models can improve retrieval quality at higher cost.
    embedding_model: str = "text-embedding-3-small"

    # Max characters per chunk before splitting.
    # Larger values keep more context but can reduce retrieval precision.
    chunk_size: int = 500

    # Number of overlapping characters between adjacent chunks.
    # Higher overlap preserves continuity but increases duplicate storage.
    chunk_overlap: int = 50

    # Number of most relevant chunks to return for each query.
    # Increasing this may improve recall, but can add noise to prompts.
    top_k: int = 5

    # Local directory where Chroma persists vectors and metadata.
    # Changing this points to a different vector index on disk.
    chroma_persist_dir: str = "./chroma_db"

    # Directory containing source documents for ingestion.
    # A larger corpus broadens coverage but increases ingest time.
    docs_dir: str = "./docs"

    # Self-critique score below this triggers a query rewrite.
    # Lower = more retries (more tokens spent, potentially better answers).
    # Higher = fewer retries (faster, but may return low-confidence answers).
    # Good range: 0.65 - 0.85
    confidence_threshold: float = 0.75

    # Maximum number of query rewrite + retrieval cycles.
    # Prevents infinite loops when the document doesn't contain the answer.
    max_retries: int = 2

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from .env and process environment."""
        load_dotenv()

        github_token: str = os.getenv("GITHUB_TOKEN", "").strip()
        if not github_token:
            raise ValueError("GITHUB_TOKEN is required. Copy .env.example to .env and set it.")

        return cls(
            github_token=github_token,
            github_models_base_url=os.getenv(
                "GITHUB_MODELS_BASE_URL",
                "https://models.inference.ai.azure.com",
            ),
            model_name=os.getenv("MODEL_NAME", "openai/gpt-4o-mini"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
            chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
            top_k=int(os.getenv("TOP_K", "5")),
            chroma_persist_dir=os.getenv("CHROMA_PERSIST_DIR", "./chroma_db"),
            docs_dir=os.getenv("DOCS_DIR", "./docs"),
            confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.75")),
            max_retries=int(os.getenv("MAX_RETRIES", "2")),
        )

    @property
    def chroma_path(self) -> Path:
        """Return Chroma persistence path as a Path object."""
        return Path(self.chroma_persist_dir).expanduser().resolve()

    @property
    def documents_path(self) -> Path:
        """Return docs directory path as a Path object."""
        return Path(self.docs_dir).expanduser().resolve()
