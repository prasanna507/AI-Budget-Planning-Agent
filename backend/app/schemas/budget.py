from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BudgetGenerateRequest(BaseModel):
    """Optional overrides; if not provided, uses profile data."""
    additional_context: Optional[str] = None


class BudgetResponse(BaseModel):
    id: int
    user_id: int
    ai_response: str
    health_score: Optional[float]
    monthly_savings_target: Optional[float]
    goal_completion_months: Optional[int]
    budget_breakdown: Optional[str]
    recommendations: Optional[str]
    expense_categories: Optional[str]
    month_year: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class BudgetSummary(BaseModel):
    id: int
    health_score: Optional[float]
    monthly_savings_target: Optional[float]
    month_year: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
