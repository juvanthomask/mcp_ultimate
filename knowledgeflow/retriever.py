"""Retriever component for similarity-based context selection."""

from langchain_core.documents import Document

from knowledgeflow.config import Settings
from knowledgeflow.embedder import VectorStore


class Retriever:
    """Retrieve the most relevant chunks from the vector store."""

    SCORE_THRESHOLD: float = 0.2

    def __init__(self, vector_store: VectorStore, config: Settings) -> None:
        """Store retrieval dependencies."""
        self.vector_store = vector_store
        self.config = config

    def retrieve(self, query: str) -> list[Document]:
        """Retrieve top-k chunks using similarity scores and thresholding."""
        # Cosine similarity compares vector direction: we embed the query into a vector,
        # then select stored vectors pointing in the most similar direction.
        scored_docs: list[tuple[Document, float]] = self.vector_store.store.similarity_search_with_relevance_scores(
            query=query,
            k=self.config.top_k,
            score_threshold=self.SCORE_THRESHOLD,
        )
        filtered_docs: list[Document] = [document for document, _score in scored_docs]
        return filtered_docs

    def format_context(self, docs: list[Document]) -> str:
        """Format retrieved chunks into prompt-ready context text."""
        sections: list[str] = []
        for document in docs:
            source: str = str(document.metadata.get("source", "unknown"))
            chunk_index: int = int(document.metadata.get("chunk_index", -1))
            sections.append(
                f"[Source: {source}, chunk {chunk_index}]\n{document.page_content}"
            )
        return "\n\n---\n\n".join(sections)
