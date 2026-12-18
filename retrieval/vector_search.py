import ollama
from db.qdrant import client, COLLECTION_NAME

MODEL = "nomic-embed-text"


def vector_search(query: str, limit: int = 5):

    response = ollama.embed(
        model=MODEL,
        input=query
    )
    query_embedding = response["embeddings"][0]

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=limit
    )
    chunks = []
    for point in results.points:
        payload = point.payload
        if payload is None:
            continue
        chunks.append({
            "text": payload["text"],
            "document_id": payload["document_id"],
            "filename": payload["filename"],
            "chunk_index": payload.get("chunk_index", payload.get("chunk_id", str(point.id)))
        })
    return chunks