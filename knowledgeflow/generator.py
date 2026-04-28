"""LLM answer generation from retrieved context."""

from langchain_openai import ChatOpenAI

from knowledgeflow.config import Settings


class AnswerGenerator:
    """Generate grounded answers from query + retrieved context."""

    def __init__(self, config: Settings) -> None:
        """Initialize chat model from settings."""
        self.llm = ChatOpenAI(
            model=config.model_name,
            api_key=config.github_token,
            base_url=config.github_models_base_url,
            temperature=0,
        )

    def generate(self, query: str, context: str) -> str:
        """Generate an answer strictly based on provided context."""
        # Explicit grounding instructions reduce hallucinations: the model is told
        # to treat retrieved context as the only allowed knowledge source in this turn.
        prompt: str = (
            "You are a precise assistant for retrieval-augmented generation.\n\n"
            "CONTEXT:\n"
            f"{context}\n\n"
            "QUESTION:\n"
            f"{query}\n\n"
            "Instruction: Answer using ONLY the information in the context above. "
            "If the answer is not in the context, say so clearly. "
            "Do not make up information."
        )
        response = self.llm.invoke(prompt)
        return str(response.content).strip()
