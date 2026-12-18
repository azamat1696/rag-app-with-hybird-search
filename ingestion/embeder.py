import ollama
import uuid

MODEL = "nomic-embed-text"

def embed_text(chunks, document_id, filename):
    embeddings = []
    for chunk in chunks:
        response = ollama.embed(
            model=MODEL,
            input=chunk
        )
        embeddings.append({
            "text": chunk,
            "embedding": response["embeddings"][0],
            "document_id": document_id,
            "filename": filename,
            "chunk_id": str(uuid.uuid4())
        })
    return embeddings