from app.models.user_profile import UserProfile


def generate_mock_budget(profile: UserProfile) -> dict:
    """
    Generate a realistic mock budget when Gemini API is unavailable.
    Covers every field the AI prompt requests.
    """
    income        = profile.monthly_income or 0
    fixed         = profile.fixed_expenses or 0
    variable      = profile.variable_expenses or 0
    savings       = profile.existing_savings or 0
    debt          = profile.total_debt or 0
    goal_amount   = profile.goal_amount or 0
    goal_name     = profile.financial_goal or "your financial goal"
    total_exp     = fixed + variable
    disposable    = income - total_exp
    savings_rate  = (disposable / income * 100) if income > 0 else 0

    # Health score
    if savings_rate >= 30:   health_score, health_label = 85, "Excellent"
    elif savings_rate >= 20: health_score, health_label = 72, "Good"
    elif savings_rate >= 10: health_score, health_label = 55, "Fair"
    else:                    health_score, health_label = 35, "Needs Improvement"

    savings_target    = round(max(disposable * 0.5, income * 0.2), 2)
    goal_months       = round(goal_amount / savings_target) if (goal_amount > 0 and savings_target > 0) else 12
    emergency_months  = round(savings / total_exp, 1) if total_exp > 0 else 0
    debt_free_months  = round(debt / (savings_target * 0.3)) if (debt > 0 and savings_target > 0) else 0
    six_month_current = round(disposable * 6, 2)
    six_month_optimized = round(savings_target * 6, 2)

    return {
        # ── Core scores ──────────────────────────────────────────────
        "health_score": health_score,
        "health_score_explanation": (
            f"{health_label} financial health. You save {savings_rate:.1f}% of your income. "
            f"{'Great discipline!' if savings_rate >= 20 else 'Aim for at least 20% savings rate.'}"
        ),

        # ── Savings targets ───────────────────────────────────────────
        "monthly_savings_target": savings_target,
        "goal_completion_months": goal_months,
        "six_month_savings_estimate": six_month_optimized,

        # ── Personalized budget (suggested) ───────────────────────────
        "personalized_budget": {
            "housing":        round(income * 0.30, 2),
            "food":           round(income * 0.12, 2),
            "transport":      round(income * 0.08, 2),
            "utilities":      round(income * 0.05, 2),
            "healthcare":     round(income * 0.03, 2),
            "entertainment":  round(income * 0.05, 2),
            "savings":        savings_target,
            "debt_repayment": round(income * 0.05, 2) if debt > 0 else 0,
            "emergency_fund": round(income * 0.05, 2),
            "others":         round(income * 0.07, 2),
        },

        # ── Current expense categories ────────────────────────────────
        "expense_categories": {
            "housing":        round(fixed * 0.60, 2),
            "food":           round(variable * 0.40, 2),
            "transport":      round(variable * 0.20, 2),
            "utilities":      round(fixed * 0.20, 2),
            "healthcare":     round(income * 0.03, 2),
            "entertainment":  round(variable * 0.15, 2),
            "savings":        savings_target,
            "debt_repayment": round(income * 0.05, 2) if debt > 0 else 0,
            "others":         round(variable * 0.25, 2),
        },

        # ── 50/30/20 breakdown ────────────────────────────────────────
        "budget_breakdown": {
            "needs_percentage":   round(total_exp / income * 100, 1) if income > 0 else 50,
            "wants_percentage":   round(variable / income * 100 * 0.4, 1) if income > 0 else 30,
            "savings_percentage": round(savings_rate, 1),
            "recommended_50_30_20": (
                f"Based on your ₹{income:,.0f} income — "
                f"Needs (50%): ₹{income*0.5:,.0f} | "
                f"Wants (30%): ₹{income*0.3:,.0f} | "
                f"Savings (20%): ₹{income*0.2:,.0f}"
            ),
        },

        # ── Cost-cutting opportunities ────────────────────────────────
        "cost_cutting_opportunities": [
            {
                "category": "Food",
                "current_spend":  round(variable * 0.40, 2),
                "suggested_spend": round(variable * 0.30, 2),
                "monthly_saving": round(variable * 0.10, 2),
                "six_month_saving": round(variable * 0.10 * 6, 2),
                "tip": "Meal prep on weekends. Reduce eating out to 2x/week. Use grocery lists to avoid impulse buying."
            },
            {
                "category": "Entertainment",
                "current_spend":  round(variable * 0.15, 2),
                "suggested_spend": round(variable * 0.08, 2),
                "monthly_saving": round(variable * 0.07, 2),
                "six_month_saving": round(variable * 0.07 * 6, 2),
                "tip": "Share OTT subscriptions. Use free streaming apps. Explore free local events and parks."
            },
            {
                "category": "Transport",
                "current_spend":  round(variable * 0.20, 2),
                "suggested_spend": round(variable * 0.14, 2),
                "monthly_saving": round(variable * 0.06, 2),
                "six_month_saving": round(variable * 0.06 * 6, 2),
                "tip": "Use public transport or carpooling. Combine errands into one trip to save fuel."
            },
        ],

        # ── Recommendations ────────────────────────────────────────────
        "recommendations": [
            f"Save ₹{savings_target:,.0f} every month via auto-transfer on salary day.",
            f"Fixed expenses are ₹{fixed:,.0f} — audit subscriptions and cancel unused ones.",
            f"Keep variable spending under ₹{round(variable * 0.85):,.0f} by tracking daily expenses.",
            "Build 3–6 months emergency fund before starting investments.",
            f"{'Pay off ₹' + f'{debt:,.0f}' + ' debt — allocate 20–30% of savings to debt repayment.' if debt > 0 else 'No debt — great! Start a SIP or RD with at least ₹' + f'{round(income*0.1):,.0f}' + '/month.'}",
        ],

        # ── Step-by-step plan ──────────────────────────────────────────
        "step_by_step_plan": [
            f"This week: Open a separate savings account and set up auto-transfer of ₹{savings_target:,.0f} on payday.",
            f"This month: Track every expense in a notebook or app. Cut one unnecessary subscription.",
            f"In 3 months: Review your spending — you should have saved ₹{savings_target*3:,.0f}. Adjust if needed.",
            f"In 6 months: You could have ₹{six_month_optimized:,.0f} saved. {'Your goal of ' + goal_name + ' will be ' + str(round(goal_months/6*100)) + '% complete!' if goal_amount > 0 else 'Reassess and set a new financial goal.'}",
            "Long-term: Once emergency fund is built, invest in index funds or FD for wealth creation.",
        ],

        # ── Spending habits ────────────────────────────────────────────
        "spending_habits_analysis": (
            f"You earn ₹{income:,.0f}/month and spend ₹{total_exp:,.0f}/month — "
            f"that's {round(total_exp/income*100) if income > 0 else 0}% of your income. "
            f"Your current savings rate is {savings_rate:.1f}%, which is "
            f"{'above average — keep it up!' if savings_rate >= 20 else 'below the recommended 20%. Small cuts in food and entertainment can make a big difference.'}. "
            f"With ₹{savings:,.0f} existing savings, you have {emergency_months} months of emergency coverage."
        ),

        # ── Areas to reduce ────────────────────────────────────────────
        "areas_to_reduce": [
            {
                "category": "food",
                "current":  round(variable * 0.40, 2),
                "suggested": round(variable * 0.30, 2),
                "saving":   round(variable * 0.10, 2),
                "tip": "Meal prep and reduce dining out — saves ₹{} per month.".format(round(variable * 0.10))
            },
            {
                "category": "entertainment",
                "current":  round(variable * 0.15, 2),
                "suggested": round(variable * 0.08, 2),
                "saving":   round(variable * 0.07, 2),
                "tip": "Share OTT subscriptions and use free entertainment options."
            },
            {
                "category": "transport",
                "current":  round(variable * 0.20, 2),
                "suggested": round(variable * 0.14, 2),
                "saving":   round(variable * 0.06, 2),
                "tip": "Use public transport or carpool 3 days/week."
            },
        ],

        # ── 6-month projection ─────────────────────────────────────────
        "six_month_projection": {
            "current_path_savings":   six_month_current,
            "optimized_path_savings": six_month_optimized,
            "additional_savings":     round(six_month_optimized - six_month_current, 2),
            "goal_achievable":        (goal_amount > 0 and six_month_optimized >= goal_amount),
            "projection_message": (
                f"By following this plan, you could save ₹{six_month_optimized:,.0f} in 6 months — "
                f"{'enough to reach your goal of ' + goal_name + '!' if goal_amount > 0 and six_month_optimized >= goal_amount else 'getting you ' + str(round(six_month_optimized/goal_amount*100) if goal_amount > 0 else 0) + '% of the way to ' + goal_name + '.'}"
            ),
        },

        # ── Simple explanation ─────────────────────────────────────────
        "simple_explanation": (
            f"Hi {profile.name}! You earn ₹{income:,.0f}/month. "
            f"Save ₹{savings_target:,.0f} every month and you'll reach {goal_name} in about {goal_months} months. "
            f"Your financial health score is {health_score}/100 ({health_label}). "
            f"Small daily habits — like tracking expenses and cooking at home — make a huge difference!"
        ),

        # ── Motivational message ───────────────────────────────────────
        "motivational_message": (
            f"You've got this, {profile.name}! 🚀 "
            f"Every rupee you save today brings you closer to {goal_name}. "
            f"Start small — save ₹{round(savings_target/30):,} today. "
            f"Consistency beats perfection. Your future self will thank you!"
        ),

        # ── Emergency & debt ───────────────────────────────────────────
        "emergency_fund_months": emergency_months,
        "debt_free_months":      debt_free_months,

        # ── Meta ────────────────────────────────────────────────────────
        "_mock": True,
        "_note": "Smart estimate based on your profile. Connect Gemini AI for a fully personalized AI analysis.",
    }
