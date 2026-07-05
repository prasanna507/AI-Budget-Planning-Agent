from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.core.config import settings
from app.db.session import engine
from app.db.base import Base

# Import all models so Alembic and create_all can detect them
import app.models  # noqa: F401

# Import routers
from app.api import auth, profile, budget, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup: create DB tables if they don't exist.
    Use Alembic migrations in production instead.
    """
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables verified/created.")
    except Exception as e:
        print(f"⚠️  Database not available at startup: {e}")
        print("   The app will still start. Ensure MySQL is running before making API calls.")
    yield
    # Shutdown logic (if needed) goes here


# ── FastAPI app ──────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Budget Planning Agent",
    description="Personalized monthly budget planning powered by Google Gemini AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ─────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(budget.router)
app.include_router(chat.router)


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": "AI Budget Planning Agent", "version": "1.0.0"}


# ── Root — visible status page ────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root():
    from app.ai.ollama_client import get_ollama_status
    ollama = get_ollama_status()
    ollama_badge = (
        f'<span class="badge ollama">🦙 Ollama Running — {ollama["active_model"]}</span>'
        if ollama["running"] else
        '<span class="badge offline">🔴 Ollama Offline</span>'
    )
    gemini_badge = (
        '<span class="badge gemini">✨ Gemini Configured</span>'
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        else '<span class="badge offline">⚠️ Gemini Not Configured</span>'
    )
    active = "🦙 Ollama" if ollama["running"] else ("✨ Gemini" if settings.GEMINI_API_KEY else "🔧 Smart Offline")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>AI Budget Planner — API Server</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }}
    .card {{ background: #1e293b; border-radius: 20px; padding: 40px; max-width: 680px; width: 100%; border: 1px solid #334155; box-shadow: 0 25px 50px rgba(0,0,0,0.5); }}
    .logo {{ display: flex; align-items: center; gap: 12px; margin-bottom: 28px; }}
    .logo-icon {{ background: linear-gradient(135deg, #3b82f6, #8b5cf6); border-radius: 12px; width: 48px; height: 48px; display: flex; align-items: center; justify-content: center; font-size: 24px; }}
    h1 {{ font-size: 1.5rem; font-weight: 700; color: #f1f5f9; }}
    .subtitle {{ color: #94a3b8; font-size: 0.875rem; margin-top: 4px; }}
    .status-row {{ display: flex; align-items: center; gap: 8px; margin-bottom: 20px; padding: 14px 18px; background: #0f172a; border-radius: 12px; border: 1px solid #1e3a5f; }}
    .dot {{ width: 10px; height: 10px; border-radius: 50%; background: #22c55e; animation: pulse 2s infinite; flex-shrink: 0; }}
    @keyframes pulse {{ 0%,100% {{ opacity:1; }} 50% {{ opacity:0.4; }} }}
    .status-text {{ color: #86efac; font-size: 0.875rem; font-weight: 600; }}
    .active-ai {{ margin-left: auto; color: #93c5fd; font-size: 0.8rem; }}
    .section {{ margin-bottom: 24px; }}
    .section h3 {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #64748b; margin-bottom: 10px; }}
    .badges {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }}
    .badge {{ padding: 6px 14px; border-radius: 99px; font-size: 0.8rem; font-weight: 600; }}
    .badge.ollama {{ background: #3b0764; color: #d8b4fe; border: 1px solid #7c3aed; }}
    .badge.gemini {{ background: #1e3a5f; color: #93c5fd; border: 1px solid #3b82f6; }}
    .badge.offline {{ background: #1c1917; color: #a8a29e; border: 1px solid #44403c; }}
    .endpoints {{ background: #0f172a; border-radius: 12px; overflow: hidden; border: 1px solid #1e293b; }}
    .endpoint {{ display: flex; align-items: center; gap: 12px; padding: 12px 16px; border-bottom: 1px solid #1e293b; text-decoration: none; color: inherit; transition: background 0.15s; }}
    .endpoint:last-child {{ border-bottom: none; }}
    .endpoint:hover {{ background: #1e293b; }}
    .method {{ font-size: 0.7rem; font-weight: 700; padding: 3px 8px; border-radius: 6px; min-width: 42px; text-align: center; }}
    .get {{ background: #14532d; color: #86efac; }}
    .post {{ background: #1e3a5f; color: #93c5fd; }}
    .del {{ background: #4c0519; color: #fca5a5; }}
    .path {{ font-family: monospace; font-size: 0.85rem; color: #cbd5e1; }}
    .desc {{ margin-left: auto; font-size: 0.75rem; color: #64748b; }}
    .links {{ display: flex; gap: 10px; margin-top: 20px; }}
    .link-btn {{ flex: 1; padding: 12px; border-radius: 10px; text-align: center; font-size: 0.85rem; font-weight: 600; text-decoration: none; transition: opacity 0.15s; }}
    .link-btn:hover {{ opacity: 0.85; }}
    .btn-docs {{ background: #3b82f6; color: white; }}
    .btn-health {{ background: #22c55e; color: #052e16; }}
    .btn-app {{ background: linear-gradient(135deg, #8b5cf6, #3b82f6); color: white; }}
    .version {{ margin-top: 20px; text-align: center; color: #475569; font-size: 0.75rem; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="logo">
      <div class="logo-icon">💰</div>
      <div>
        <h1>AI Budget Planning Agent</h1>
        <p class="subtitle">REST API Server — v1.0.0</p>
      </div>
    </div>

    <div class="status-row">
      <div class="dot"></div>
      <span class="status-text">Server Online</span>
      <span class="active-ai">Active AI: {active}</span>
    </div>

    <div class="section">
      <h3>AI Backends</h3>
      <div class="badges">
        {ollama_badge}
        {gemini_badge}
      </div>
    </div>

    <div class="section">
      <h3>API Endpoints</h3>
      <div class="endpoints">
        <div class="endpoint"><span class="method post">POST</span><span class="path">/api/auth/register</span><span class="desc">Register user</span></div>
        <div class="endpoint"><span class="method post">POST</span><span class="path">/api/auth/login</span><span class="desc">Login → JWT token</span></div>
        <div class="endpoint"><span class="method get">GET</span><span class="path">/api/auth/me</span><span class="desc">Current user info</span></div>
        <div class="endpoint"><span class="method post">POST</span><span class="path">/api/profile</span><span class="desc">Create / update profile</span></div>
        <div class="endpoint"><span class="method get">GET</span><span class="path">/api/profile</span><span class="desc">Get profile</span></div>
        <div class="endpoint"><span class="method post">POST</span><span class="path">/api/budget/generate</span><span class="desc">Generate AI budget</span></div>
        <div class="endpoint"><span class="method get">GET</span><span class="path">/api/budget/history</span><span class="desc">Budget history</span></div>
        <div class="endpoint"><span class="method post">POST</span><span class="path">/api/chat</span><span class="desc">AI chat advisor</span></div>
        <div class="endpoint"><span class="method get">GET</span><span class="path">/api/chat/status</span><span class="desc">AI backend status</span></div>
        <div class="endpoint"><span class="method get">GET</span><span class="path">/health</span><span class="desc">Health check</span></div>
      </div>
    </div>

    <div class="links">
      <a href="/docs" class="link-btn btn-docs">📖 API Docs</a>
      <a href="/health" class="link-btn btn-health">❤️ Health</a>
      <a href="http://localhost:3000" class="link-btn btn-app">🚀 Open App</a>
    </div>

    <p class="version">Python FastAPI · SQLite · Google Gemini · Ollama {settings.OLLAMA_MODEL}</p>
  </div>
</body>
</html>"""
