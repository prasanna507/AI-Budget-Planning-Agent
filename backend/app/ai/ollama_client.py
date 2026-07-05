import json
import re
import httpx
from fastapi import HTTPException, status
from app.core.config import settings


def _is_ollama_running() -> bool:
    """Check if Ollama server is running."""
    try:
        r = httpx.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def _get_available_model() -> str:
    """Return the configured model if available, else first available model."""
    try:
        r = httpx.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=3)
        models = [m["name"] for m in r.json().get("models", [])]
        if not models:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="No Ollama models found. Run: ollama pull llama3.2",
            )
        # Use configured model if available, otherwise first available
        configured = settings.OLLAMA_MODEL
        for m in models:
            if configured in m:
                return m
        return models[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama not reachable: {str(e)}",
        )


def ollama_generate(prompt: str, max_tokens: int = 2048) -> str:
    """Send a prompt to Ollama and return the response text."""
    if not _is_ollama_running():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ollama is not running. Start it with: ollama serve",
        )

    model = _get_available_model()

    try:
        response = httpx.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": max_tokens,
                },
            },
            timeout=120,  # Ollama can be slow on first run
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Ollama timed out. The model may still be loading. Try again.",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Ollama error: {str(e)}",
        )


def ollama_generate_budget(prompt: str) -> dict:
    """Generate budget analysis using Ollama. Returns parsed JSON dict."""
    raw_text = ollama_generate(prompt, max_tokens=2048)

    # Strip markdown code fences
    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw_text)
    if json_match:
        raw_text = json_match.group(1).strip()

    # Find JSON object in response
    json_obj_match = re.search(r"\{[\s\S]*\}", raw_text)
    if json_obj_match:
        raw_text = json_obj_match.group(0)

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Ollama returned invalid JSON: {str(e)}",
        )


def ollama_chat(prompt: str) -> str:
    """Send a chat message to Ollama and return plain text response."""
    return ollama_generate(prompt, max_tokens=512)


def get_ollama_status() -> dict:
    """Return Ollama status info for the health endpoint."""
    if not _is_ollama_running():
        return {"running": False, "models": []}
    try:
        r = httpx.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=3)
        models = [m["name"] for m in r.json().get("models", [])]
        return {"running": True, "models": models, "active_model": settings.OLLAMA_MODEL}
    except Exception:
        return {"running": False, "models": []}
