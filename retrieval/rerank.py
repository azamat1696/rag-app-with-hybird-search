from sentence_transformers import CrossEncoder

MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

model = CrossEncoder(MODEL)

def rerank(question: str, chunks):
    if not chunks:
        return []
    pairs = [(question, chunk["text"]) for chunk in chunks]
    scores = model.predict(pairs)
    ranked = []
    for chunk, score in zip(chunks, scores):
        ranked.append({
            **chunk,
            "rerank_score": float(score)
        })
    ranked.sort(key=lambda x: x["rerank_score"],reverse=True)
    return ranked