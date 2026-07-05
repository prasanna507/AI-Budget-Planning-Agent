from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.user_profile import UserProfile
from app.ai.gemini_client import chat_with_advisor, _offline_chat_response
from app.ai.ollama_client import ollama_chat, _is_ollama_running

router = APIRouter(prefix="/api/chat", tags=["AI Chat"])


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    source: str = "offline"


def _build_chat_prompt(message: str, profile=None) -> str:
    """Build a chat prompt with user context for Ollama."""
    profile_ctx = ""
    if profile:
        profile_ctx = f"""
User Profile:
- Name: {profile.name}, Age: {profile.age}, Occupation: {profile.occupation}
- Monthly Income: ₹{profile.monthly_income:,.0f}
- Fixed Expenses: ₹{profile.fixed_expenses:,.0f}
- Variable Expenses: ₹{profile.variable_expenses:,.0f}
- Existing Savings: ₹{profile.existing_savings:,.0f}
- Total Debt: ₹{profile.total_debt:,.0f}
- Goal: {profile.financial_goal or 'Not set'} (₹{f"{profile.goal_amount:,.0f}" if profile.goal_amount else "0"})
"""
    return f"""You are BudgetAI, a friendly expert financial advisor chatbot.
Give practical, personalized budget and finance advice. Be concise (under 150 words).
Use bullet points. Focus only on personal finance — budgeting, saving, debt, goals, investments.
{profile_ctx}
User: {message}
BudgetAI:"""


@router.post("", response_model=ChatResponse)
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """AI chat — Ollama → Gemini → Smart offline fallback."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    # ── 1. Try Ollama (local, free, no quota) ────────────────────────────
    if settings.USE_OLLAMA and _is_ollama_running():
        try:
            prompt = _build_chat_prompt(data.message, profile)
            reply  = ollama_chat(prompt)
            return ChatResponse(reply=reply, source="ollama")
        except Exception as e:
            print(f"⚠️  Ollama chat failed: {e}")

    # ── 2. Try Gemini ─────────────────────────────────────────────────────
    try:
        reply = chat_with_advisor(data.message, profile)
        return ChatResponse(reply=reply, source="gemini")
    except Exception:
        pass

    # ── 3. Smart offline fallback ─────────────────────────────────────────
    reply = _offline_chat_response(data.message, profile)
    return ChatResponse(reply=reply, source="offline")


@router.get("/status")
def chat_status():
    """Check which AI backend is active."""
    ollama_running = _is_ollama_running()
    return {
        "ollama": {
            "enabled": settings.USE_OLLAMA,
            "running": ollama_running,
            "model": settings.OLLAMA_MODEL if ollama_running else None,
        },
        "gemini": {
            "configured": bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"),
        },
        "active": "ollama" if (settings.USE_OLLAMA and ollama_running) else "gemini" if settings.GEMINI_API_KEY else "offline",
    }
