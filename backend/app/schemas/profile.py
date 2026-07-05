from pydantic import BaseModel, field_validator
from typing import Optional


class ProfileCreateRequest(BaseModel):
    name: str
    age: int
    occupation: str
    monthly_income: float
    fixed_expenses: float = 0.0
    variable_expenses: float = 0.0
    existing_savings: float = 0.0
    total_debt: float = 0.0
    financial_goal: Optional[str] = None
    goal_amount: Optional[float] = None
    goal_timeframe_months: Optional[int] = None
    expense_details: Optional[str] = None  # JSON string

    @field_validator("age")
    @classmethod
    def age_range(cls, v: int) -> int:
        if v < 16 or v > 100:
            raise ValueError("Age must be between 16 and 100")
        return v

    @field_validator("monthly_income")
    @classmethod
    def income_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Monthly income must be greater than 0")
        return v

    @field_validator("fixed_expenses", "variable_expenses", "existing_savings", "total_debt")
    @classmethod
    def non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Value cannot be negative")
        return v


class ProfileUpdateRequest(ProfileCreateRequest):
    pass


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    name: str
    age: int
    occupation: str
    monthly_income: float
    fixed_expenses: float
    variable_expenses: float
    existing_savings: float
    total_debt: float
    financial_goal: Optional[str]
    goal_amount: Optional[float]
    goal_timeframe_months: Optional[int]
    expense_details: Optional[str]

    model_config = {"from_attributes": True}
