# utils.py
import os
import requests
from sentence_transformers import SentenceTransformer

# Load a small embedding model (downloads on first run)
_EMBED_MODEL = None
def get_embedding_model():
    global _EMBED_MODEL
    if _EMBED_MODEL is None:
        _EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _EMBED_MODEL

def embed_text(text):
    """Return embedding list for a single text chunk."""
    model = get_embedding_model()
    emb = model.encode(text)
    return emb.tolist()

def query_groq(api_key: str, model: str, prompt: str):
    """Query Groq OpenAI-compatible endpoint (works as shown earlier)."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    if resp.status_code == 200:
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    else:
        raise RuntimeError(f"Groq API error {resp.status_code}: {resp.text}")

def query_gemini(api_key: str, endpoint_url: str, prompt: str):
    """
    Placeholder for Gemini API calls.
    Gemini/Vertex-AI has specific auth and URL formats; many users use a wrapper or server-side proxy.
    If you have a REST endpoint that accepts {prompt} and returns text, set GEMINI_API_URL in Streamlit secrets and pass it here.
    """
    if not endpoint_url:
        raise ValueError("Gemini endpoint URL not provided.")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {"prompt": prompt}
    resp = requests.post(endpoint_url, headers=headers, json=payload, timeout=60)
    if resp.status_code == 200:
        return resp.json().get("output") or resp.text
    else:
        raise RuntimeError(f"Gemini API error {resp.status_code}: {resp.text}")

