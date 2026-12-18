from retrieval.hybird_search import hybrid_search

def retrieve(question: str, limit: int = 5):
    return hybrid_search(question, limit)   