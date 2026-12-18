from llm.chat import chat
from retrieval.retriever import retrieve
from memory.history import add_message, get_history

def ask(question: str, session_id: str):
    chunks = retrieve(question)
    context = "\n".join(
        chunk["text"]
        for chunk in chunks
    )
    history = get_history(session_id)
    answer = chat(question, context, history=history)

    add_message(session_id, "user", question)
    add_message(session_id, "assistant", content=answer or "")
    sources = [
        {
            "text": chunk["text"],
            "filename": chunk.get("filename", "Source"),
        } for chunk in chunks
    ]
    return {
        "answer": answer,
        "sources": sources
    }