import requests
from app.config import OLLAMA_URL

def ask_ai(prompt):
    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        data = r.json()
        return data.get("response", "")

    except Exception as e:
        return f"AI_ERROR: {str(e)}"
