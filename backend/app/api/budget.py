from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.budget import BudgetGenerateRequest, BudgetResponse, BudgetSummary
from app.services.budget_service import BudgetService
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/budget", tags=["Budget"])


@router.post("/generate", response_model=BudgetResponse, status_code=201)
def generate_budget(
    data: BudgetGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a personalized AI budget plan based on user's financial profile."""
    return BudgetService.generate_budget(db, current_user.id, data.additional_context or "")


@router.get("/history", response_model=list[BudgetSummary])
def get_budget_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all previous budget plans for the authenticated user."""
    return BudgetService.get_budget_history(db, current_user.id)


@router.delete("/history", status_code=204)
def clear_budget_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete ALL budget plans for the authenticated user."""
    BudgetService.clear_all_budgets(db, current_user.id)


@router.get("/{budget_id}", response_model=BudgetResponse)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific budget plan by ID."""
    return BudgetService.get_budget_by_id(db, current_user.id, budget_id)


@router.delete("/{budget_id}", status_code=204)
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a specific budget plan."""
    BudgetService.delete_budget(db, current_user.id, budget_id)
