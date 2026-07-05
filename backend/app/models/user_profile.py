from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class UserProfile(Base):
    """User profile table — stores financial information collected from the user."""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    # Personal Info
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    occupation = Column(String(100), nullable=False)

    # Financial Info
    monthly_income = Column(Float, nullable=False)
    fixed_expenses = Column(Float, default=0.0)       # Rent, EMI, subscriptions
    variable_expenses = Column(Float, default=0.0)    # Food, transport, shopping
    existing_savings = Column(Float, default=0.0)
    total_debt = Column(Float, default=0.0)

    # Goals
    financial_goal = Column(String(255), nullable=True)
    goal_amount = Column(Float, nullable=True)
    goal_timeframe_months = Column(Integer, nullable=True)

    # Extra context
    expense_details = Column(Text, nullable=True)     # JSON string of expense breakdown

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="profile")
