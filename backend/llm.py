import json
import urllib.error
import urllib.request
from collections.abc import Iterator

OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "qwen2.5:3b"
NUM_CTX = 4096  

def _send(path: str, data: dict):
    """Open a connection to Ollama. On HTTP errors, show Ollama's own message."""
    req = urllib.request.Request(
        OLLAMA_URL + path,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        return urllib.request.urlopen(req)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama {error.code} on {path}: {detail}") from None
    except urllib.error.URLError:
        raise RuntimeError("Cannot reach Ollama. Is the Ollama app running?") from None


def post(path: str, data: dict) -> dict:
    """Send JSON to Ollama and return the JSON reply."""
    with _send(path, data) as res:
        return json.loads(res.read().decode("utf-8"))


def build_prompt(question: str, pages: list[dict]) -> str:
    """Paste the retrieved pages and the question into one prompt."""
    context = "\n\n".join(f"[Page {p['page']}]\n{p['text']}" for p in pages)
    return (
        "Answer the question using ONLY the document pages below. "
        "Answer in the same language as the question. "
        "Be specific with numbers (days, percentages). "
        "Cite the page number(s) like (Page 3). "
        "If the answer is not in the pages, say you cannot find it.\n\n"
        f"{context}\n\nQuestion: {question}"
    )


def stream_answer(question: str, pages: list[dict]) -> Iterator[str]:
    """Ask the LLM and yield the answer piece by piece."""
    body = {
        "model": LLM_MODEL,
        "messages": [{"role": "user", "content": build_prompt(question, pages)}],
        "stream": True,
        "keep_alive": "30m",
        "options": {"num_ctx": NUM_CTX, "temperature": 0},
    }
    with _send("/api/chat", body) as res:
        for line in res:  # Ollama sends one JSON object per line
            if line.strip():
                chunk = json.loads(line.decode("utf-8"))
                yield chunk.get("message", {}).get("content", "")