import ollama

MODEL = "llama3.2:3b"

def chat(question: str, context: str, history: list | None = None):
    prompt = f"""
    you are a helpfull assistant.
    Answer only using the Context for this question.
    Earlier messages are conversation history. Do not reuse their facts unless those facts are also in this Context.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """
    messages = list(history or [])
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(
        model=MODEL,
        messages=messages
    )
    return response.message.content