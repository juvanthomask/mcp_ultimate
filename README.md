# Knowledgeflow (Phase 1)

Knowledgeflow is a minimal, well-structured Retrieval-Augmented Generation (RAG) starter project designed for learning.  
Phase 1 focuses only on the core pipeline:

1. Ingest documents (Markdown and PDF)
2. Split them into chunks
3. Embed and store them in local Chroma
4. Retrieve relevant chunks for a question
5. Generate an answer grounded in retrieved context
6. Show the answer with source attribution

No API server, no agent graph, and no orchestration complexity yet.

## Prerequisites

- Python 3.11+
- A GitHub Models token (`GITHUB_TOKEN`)

## Setup

1. Clone or copy this project locally.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create your environment file:
   ```bash
   cp .env.example .env
   ```
4. Edit `.env` and set `GITHUB_TOKEN`.

## Usage

### 1) Ingest documents

```bash
make ingest
```

Expected behavior:
- Loads files from `docs/`
- Splits into chunks
- Stores vectors in `./chroma_db`
- Prints a summary like:
  `Loaded 3 docs/pages · Split into N chunks · Stored N vectors`

### 2) Query documents

```bash
make query QUESTION="What was Arclight's Q3 revenue?"
```

The CLI prints:
- A grounded answer panel
- Source chunks used
- A debug panel showing retrieved context chunks

You can inspect the exact prompt context passed to the model:

```bash
python3 main.py query "What are the password requirements?" --debug
```

### GitHub Models notes

- Default API base URL is `https://models.inference.ai.azure.com`.
- Default chat model is `openai/gpt-4o-mini`.
- If your account requires a different embedding model id, set `EMBEDDING_MODEL` in `.env`.

## What each file does

| Path | Purpose |
|---|---|
| `main.py` | CLI entry point; orchestrates ingest and query commands. |
| `knowledgeflow/config.py` | Loads environment settings into a dataclass. |
| `knowledgeflow/loader.py` | Loads Markdown and PDF files into LangChain `Document` objects. |
| `knowledgeflow/splitter.py` | Splits documents into overlapping chunks with metadata. |
| `knowledgeflow/embedder.py` | Embeds chunks and persists them in local Chroma vector store. |
| `knowledgeflow/retriever.py` | Runs similarity retrieval and formats LLM context. |
| `knowledgeflow/generator.py` | Generates grounded answers from retrieved context. |
| `docs/sample_report.md` | Fictional Q3 earnings report used for learning queries. |
| `docs/sample_policy.md` | Fictional IT security policy used for policy queries. |
| `docs/sample_faq.md` | Fictional CloudSync FAQ used for product/support queries. |
| `.env.example` | Environment variable template for local setup. |
| `requirements.txt` | Pinned Python dependencies. |
| `Makefile` | Convenience commands: `make ingest` and `make query`. |

## Key concepts learned in Phase 1

### Chunking
Chunking splits long documents into smaller pieces that fit cleanly into retrieval and prompting workflows.  
Chunk size matters:
- Too small -> chunks lose context and meaning.
- Too large -> retrieval can be less precise and prompts become noisy.

### Embeddings (plain English)
An embedding converts text into a list of numbers that captures semantic meaning.  
Texts with similar meaning end up with vectors that point in similar directions.

### Vector store
A vector store keeps:
- Embedding vectors
- Original chunk text
- Metadata (source file, page, chunk index, etc.)

This lets us retrieve relevant text and show citations later.

### What retrieval finds (and does not find)
Retrieval finds chunks semantically similar to the query.  
It does not "know everything" and cannot return facts that are absent from the ingested documents.

### Why grounding changes behavior
When we force the model to answer only from retrieved context, it behaves less like a free-form chatbot and more like a document-grounded assistant.  
This is the practical core of RAG in production settings.

## What comes next (Phase 2)

We will replace this simple retrieve->generate chain with a LangGraph `StateGraph`, adding:
- A query router
- A self-critique node
- Conditional retry logic
