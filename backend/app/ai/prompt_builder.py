from app.models.user_profile import UserProfile


def build_budget_prompt(profile: UserProfile, additional_context: str = "") -> str:
    """
    Build a rich, structured prompt for Gemini AI.
    Instructs the AI to act as a friendly expert financial advisor and return
    a fully structured JSON budget plan.
    """

    total_expenses  = (profile.fixed_expenses or 0) + (profile.variable_expenses or 0)
    disposable      = (profile.monthly_income or 0) - total_expenses
    savings_rate    = (disposable / profile.monthly_income * 100) if profile.monthly_income > 0 else 0
    six_month_save  = disposable * 6
    goal_amt        = f"₹{profile.goal_amount:,.2f}" if profile.goal_amount else "Not specified"
    goal_months     = profile.goal_timeframe_months or "Not specified"

    prompt = f"""
You are an expert financial advisor who genuinely cares about helping people achieve financial freedom.
Your tone is friendly, encouraging, and practical — like a trusted friend who happens to be a finance expert.

Analyze the user's complete financial profile below and produce a **personalized monthly budget plan**.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 USER FINANCIAL PROFILE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Name            : {profile.name}
• Age             : {profile.age}
• Occupation      : {profile.occupation}
• Monthly Income  : ₹{profile.monthly_income:,.2f}

💸 EXPENSES
• Fixed Expenses  : ₹{profile.fixed_expenses:,.2f}   (Rent, EMI, Insurance, Subscriptions)
• Variable Expenses: ₹{profile.variable_expenses:,.2f}  (Food, Transport, Shopping, Entertainment)
• Total Expenses  : ₹{total_expenses:,.2f}
• Disposable Income: ₹{disposable:,.2f}
• Current Savings Rate: {savings_rate:.1f}%

💰 SAVINGS & DEBT
• Existing Savings : ₹{profile.existing_savings:,.2f}
• Total Debt       : ₹{profile.total_debt:,.2f}

🎯 FINANCIAL GOALS
• Goal             : {profile.financial_goal or "Not specified"}
• Target Amount    : {goal_amt}
• Timeframe        : {goal_months} months

📋 EXPENSE DETAILS
{profile.expense_details or "No detailed breakdown provided."}

💬 USER'S ADDITIONAL CONTEXT
{additional_context or "None provided."}

📊 QUICK SNAPSHOT
• Estimated savings after 6 months (at current rate): ₹{six_month_save:,.2f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 YOUR TASK AS FINANCIAL ADVISOR
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Analyze income, expenses, savings, and goals.
2. Suggest a personalized monthly budget using the 50/30/20 rule as a guide.
3. Identify specific cost-cutting opportunities with practical tips.
4. Estimate realistic savings after 6 months if they follow your plan.
5. Provide step-by-step actionable financial advice.
6. Give a financial health score with honest explanation.
7. Explain everything in simple, friendly, encouraging language.

Return ONLY a valid JSON object — no markdown, no explanation outside JSON:

{{
  "health_score": <integer 0-100>,
  "health_score_explanation": "<honest 1-2 sentence assessment of their financial health>",

  "monthly_savings_target": <recommended monthly savings in rupees>,
  "goal_completion_months": <realistic months to reach their financial goal>,
  "six_month_savings_estimate": <estimated total savings after 6 months following your plan>,

  "personalized_budget": {{
    "housing":        <suggested monthly amount>,
    "food":           <suggested monthly amount>,
    "transport":      <suggested monthly amount>,
    "utilities":      <suggested monthly amount>,
    "healthcare":     <suggested monthly amount>,
    "entertainment":  <suggested monthly amount>,
    "savings":        <suggested monthly savings amount>,
    "debt_repayment": <suggested monthly debt payment>,
    "emergency_fund": <suggested monthly emergency fund contribution>,
    "others":         <other expenses>
  }},

  "expense_categories": {{
    "housing":        <current estimated amount>,
    "food":           <current estimated amount>,
    "transport":      <current estimated amount>,
    "utilities":      <current estimated amount>,
    "healthcare":     <current estimated amount>,
    "entertainment":  <current estimated amount>,
    "savings":        <current savings amount>,
    "debt_repayment": <current debt repayment>,
    "others":         <other expenses>
  }},

  "budget_breakdown": {{
    "needs_percentage":   <% of income going to needs>,
    "wants_percentage":   <% of income going to wants>,
    "savings_percentage": <% of income going to savings>,
    "recommended_50_30_20": "<explain the 50/30/20 rule applied to their exact income with rupee amounts>"
  }},

  "cost_cutting_opportunities": [
    {{
      "category": "<expense category>",
      "current_spend": <current amount>,
      "suggested_spend": <suggested amount>,
      "monthly_saving": <amount saved per month>,
      "six_month_saving": <amount saved over 6 months>,
      "tip": "<specific, practical, actionable tip>"
    }}
  ],

  "recommendations": [
    "<Recommendation 1 — specific and actionable>",
    "<Recommendation 2 — specific and actionable>",
    "<Recommendation 3 — specific and actionable>",
    "<Recommendation 4 — specific and actionable>",
    "<Recommendation 5 — specific and actionable>"
  ],

  "step_by_step_plan": [
    "<Step 1: What to do this week>",
    "<Step 2: What to do this month>",
    "<Step 3: What to do in 3 months>",
    "<Step 4: What to do in 6 months>",
    "<Step 5: Long-term action>"
  ],

  "spending_habits_analysis": "<2-3 sentence paragraph analyzing their spending patterns, what they are doing well, and where they can improve>",

  "areas_to_reduce": [
    {{
      "category": "<category name>",
      "current": <current amount>,
      "suggested": <suggested amount>,
      "saving": <monthly saving>,
      "tip": "<friendly, practical tip>"
    }}
  ],

  "six_month_projection": {{
    "current_path_savings": <savings after 6 months if nothing changes>,
    "optimized_path_savings": <savings after 6 months if they follow your plan>,
    "additional_savings": <difference between the two>,
    "goal_achievable": <true or false>,
    "projection_message": "<encouraging message about their 6-month financial journey>"
  }},

  "simple_explanation": "<Write 3-4 friendly sentences explaining the budget plan as if talking to a friend. Be encouraging, honest, and practical. Mention their specific goal and how they can reach it.>",

  "emergency_fund_months": <months of expenses covered by current savings>,
  "debt_free_months": <estimated months to become debt free at recommended payment rate>,

  "motivational_message": "<A short, personalized motivational message addressing them by name, acknowledging their goal, and encouraging them to take the first step today.>"
}}
""".strip()

    return prompt
