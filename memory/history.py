history = {}


def get_history(session_id: str):
    return history.get(session_id, [])

def add_message(session_id: str, role: str, content: str): 
    if session_id not in history:
        history[session_id] = []

    history[session_id].append({
        "role": role,
        "content": content
    })
 