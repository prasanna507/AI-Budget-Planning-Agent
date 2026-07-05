import json
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.budget import Budget
from app.models.user_profile import UserProfile
from app.ai.prompt_builder import build_budget_prompt
from app.ai.gemini_client import generate_budget_analysis
from app.ai.ollama_client import ollama_generate_budget, _is_ollama_running
from app.ai.mock_response import generate_mock_budget
from app.core.config import settings


class BudgetService:

    @staticmethod
    def generate_budget(db: Session, user_id: int, additional_context: str = "") -> Budget:
        """
        Generate AI budget plan.
        Priority: Ollama (local) → Gemini (cloud) → Smart Mock (fallback)
        """
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Financial profile not found. Please complete your profile first.",
            )

        prompt = build_budget_prompt(profile, additional_context)
        ai_data = None
        source  = "mock"

        # ── 1. Try Ollama (local LLM) ────────────────────────────────────
        if settings.USE_OLLAMA and _is_ollama_running():
            try:
                ai_data = ollama_generate_budget(prompt)
                source  = "ollama"
                print(f"✅ Budget generated via Ollama ({settings.OLLAMA_MODEL})")
            except Exception as e:
                print(f"⚠️  Ollama failed: {e} — trying Gemini")

        # ── 2. Try Gemini (cloud) ─────────────────────────────────────────
        if ai_data is None:
            try:
                ai_data = generate_budget_analysis(prompt)
                source  = "gemini"
                print("✅ Budget generated via Gemini")
            except HTTPException as e:
                if e.status_code == 429:
                    print("⚠️  Gemini quota exceeded — using smart mock")
                else:
                    print(f"⚠️  Gemini error: {e.detail} — using smart mock")

        # ── 3. Smart mock fallback ────────────────────────────────────────
        if ai_data is None:
            ai_data = generate_mock_budget(profile)
            source  = "mock"
            print("ℹ️  Using smart mock budget calculation")

        # Tag the source
        ai_data["_source"] = source

        # Persist to database
        budget = Budget(
            user_id=user_id,
            ai_response=json.dumps(ai_data),
            health_score=ai_data.get("health_score"),
            monthly_savings_target=ai_data.get("monthly_savings_target"),
            goal_completion_months=ai_data.get("goal_completion_months"),
            budget_breakdown=json.dumps(ai_data.get("budget_breakdown", {})),
            recommendations=json.dumps(ai_data.get("recommendations", [])),
            expense_categories=json.dumps(ai_data.get("expense_categories", {})),
            month_year=datetime.now().strftime("%B-%Y"),
        )
        db.add(budget)
        db.commit()
        db.refresh(budget)
        return budget

    @staticmethod
    def get_budget_history(db: Session, user_id: int) -> list[Budget]:
        return (
            db.query(Budget)
            .filter(Budget.user_id == user_id)
            .order_by(Budget.created_at.desc())
            .all()
        )

    @staticmethod
    def get_budget_by_id(db: Session, user_id: int, budget_id: int) -> Budget:
        budget = (
            db.query(Budget)
            .filter(Budget.id == budget_id, Budget.user_id == user_id)
            .first()
        )
        if not budget:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
        return budget

    @staticmethod
    def clear_all_budgets(db: Session, user_id: int) -> None:
        db.query(Budget).filter(Budget.user_id == user_id).delete()
        db.commit()

    @staticmethod
    def delete_budget(db: Session, user_id: int, budget_id: int) -> None:
        budget = BudgetService.get_budget_by_id(db, user_id, budget_id)
        db.delete(budget)
        db.commit()
