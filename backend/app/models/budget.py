from sqlalchemy import Column, Integer, Float, Text, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Budget(Base):
    """Budget table — stores AI-generated budget plans."""
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    # AI Output
    ai_response = Column(Text, nullable=False)            # Full AI analysis (JSON)
    health_score = Column(Float, nullable=True)           # Financial health score 0-100
    monthly_savings_target = Column(Float, nullable=True)
    goal_completion_months = Column(Integer, nullable=True)

    # Budget Breakdown (JSON stored as Text)
    budget_breakdown = Column(Text, nullable=True)        # Category-wise allocation
    recommendations = Column(Text, nullable=True)         # AI recommendations list
    expense_categories = Column(Text, nullable=True)      # Categorized expenses

    # Meta
    month_year = Column(String(20), nullable=True)        # e.g., "July-2026"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="budgets")
