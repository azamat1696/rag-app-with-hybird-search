# Hybrid RAG API

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white">
  <img alt="Qdrant" src="https://img.shields.io/badge/Qdrant-vectors-DC382C">
  <img alt="Ollama" src="https://img.shields.io/badge/Ollama-local%20LLM-111111">
</p> 

Local retrieval-augmented generation over PDFs. Upload a document, chunk and embed it, then answer questions from a mix of vector search and keyword search.

The companion chat UI lives in a separate project and talks to this API on `http://127.0.0.1:8000`.

## What it does

1. Accepts a PDF. It will be stored in the `uploads` directory.
2. Converts and chunks it with Docling.
3. Embeds each chunk with Ollama `nomic-embed-text`.
4. Stores vectors and text in Qdrant.
5. On a question, runs vector search and BM25, merges the hits, and reranks them.
6. Answers with Ollama `llama3.2:3b`, using only the retrieved context for that question.

```mermaid
flowchart LR
    PDF[PDF upload] --> Docling[Docling chunker]
    Docling --> Embed[nomic-embed-text]
    Embed --> Qdrant[(Qdrant)]

    Q[Question] --> Vector[Vector search]
    Q --> BM25[BM25 keyword search]
    Qdrant --> Vector
    Qdrant --> BM25
    Vector --> Merge[Merge]
    BM25 --> Merge
    Merge --> Rerank[Cross-encoder rerank]
    Rerank --> LLM[llama3.2:3b]
    LLM --> Answer[Answer and sources]
```

## Stack

| Piece | Role |
| --- | --- |
| FastAPI | HTTP API |
| Docling | PDF parsing and hybrid chunking |
| Ollama `nomic-embed-text` | 768-d embeddings |
| Ollama `llama3.2:3b` | Answers |
| Qdrant | Vector store, cosine distance |
| `rank-bm25` | Keyword search over stored chunks |
| `cross-encoder/ms-marco-MiniLM-L-6-v2` | Reranks the merged hits |

Each question keeps the top 5 chunks after rerank. Conversation history is kept in memory per `session_id` and is not treated as document context.

## Requirements

- Python 3.12
- Docker, for Qdrant
- [Ollama](https://ollama.com), running locally

## Run it

Start Qdrant. The image name is `qdrant/qdrant`. The storage path inside the container is `/qdrant/storage`.

```bash
docker run -d --name qdrant \
  -p 6333:6333 \
  -v qdrant_storage:/qdrant/storage \
  qdrant/qdrant
```

If the container already exists:

```bash
docker start qdrant
```

Pull the local models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Create the virtualenv and install the app dependencies:

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install fastapi "uvicorn[standard]" qdrant-client ollama docling onnxruntime rank-bm25 sentence-transformers
```

Start the API:

```bash
./venv/bin/uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs: http://127.0.0.1:8000/docs
- Qdrant dashboard: http://127.0.0.1:6333/dashboard

The first PDF conversion downloads Docling and tokenizer files. Later uploads reuse that cache.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Health-style hello |
| `POST` | `/upload/` | Ingest one PDF |
| `POST` | `/documents/` | List indexed documents |
| `DELETE` | `/documents/{document_id}` | Delete one document and its chunks |
| `POST` | `/chat/` | Ask a question |

`POST /upload/` expects multipart field `file` and accepts `application/pdf` only.

`POST /chat/` body:

```json
{
  "question": "What projects are listed?",
  "session_id": "optional-client-id"
}
```

Response:

```json
{
  "answer": "…",
  "sources": [
    { "text": "chunk text", "filename": "stored-file.pdf" }
  ]
}
```

Send the same `session_id` to keep the conversation. Omit it and the server creates one for that request only. History lives in process memory, so a restart clears it.

`POST /documents/` returns a list:

```json
[
  {
    "document_id": "…",
    "filename": "….pdf",
    "chunks": 9
  }
]
```

## Layout

```text
api/          upload, chat, and document routes
db/           Qdrant client and collection helpers
ingestion/    PDF chunking and embedding
llm/          Ollama chat
memory/       per-session message history
rag/          question pipeline
retrieval/    vector search, BM25, merge, rerank
main.py       FastAPI app
uploads/      saved PDFs
```

## Notes

- Qdrant must be listening on `localhost:6333` before an upload.
- Ollama must be running before upload or chat. Embeddings use `nomic-embed-text`. Answers use `llama3.2:3b`.
- A public Hugging Face download runs the first time Docling or the reranker loads. An expired saved token can block even public models. Remove `~/.cache/huggingface/token` or sign in again with `huggingface-cli login`.
