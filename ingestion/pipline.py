from ingestion.chunker import chunk_pdf
from ingestion.embeder import embed_text
from db.qdrant import create_collection, store_embeddings

def ingest_pdf(pdf_path: str, document_id: str, filename: str):
    chunks = chunk_pdf(pdf_path)
    embeddings = embed_text(chunks, document_id, filename)

    if embeddings:
        vector_size = len(embeddings[0]["embedding"])
        create_collection(vector_size)
        store_embeddings(embeddings)

    return {
        "chunks": len(chunks),
        "embeddings": len(embeddings)
    }