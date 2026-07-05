import json
import re
from google import genai
from google.genai import types
from fastapi import HTTPException, status
from app.core.config import settings

# Models to try in order — first available one is used
MODELS_TO_TRY = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash-001",
]


def _get_client() -> genai.Client:
    """Initialize and return the Gemini client."""
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini API key is not configured.",
        )
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def _try_generate(prompt: str, max_tokens: int = 2048) -> str:
    """Try each model in order. Returns raw text or raises HTTPException."""
    client = _get_client()
    last_error = None

    for model in MODELS_TO_TRY:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=max_tokens,
                ),
            )
            return response.text.strip()
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="quota_exceeded",
                )
            if "404" in error_msg or "NOT_FOUND" in error_msg:
                last_error = error_msg
                continue
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"AI service error: {error_msg}",
            )

    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="quota_exceeded",
    )


def generate_budget_analysis(prompt: str) -> dict:
    """
    Send budget prompt to Gemini and return parsed JSON response.
    Raises HTTP 429 on quota exhaustion so budget_service can use mock fallback.
    """
    try:
        raw_text = _try_generate(prompt, max_tokens=2048)

        # Strip markdown code fences if Gemini wraps response in ```json ... ```
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw_text)
        if json_match:
            raw_text = json_match.group(1).strip()

        return json.loads(raw_text)

    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI returned invalid JSON: {str(e)}",
        )
    except HTTPException:
        raise


def chat_with_advisor(message: str, profile=None) -> str:
    """
    AI Chat: answer user financial questions in context of their profile.
    Falls back to a helpful offline message if quota exceeded.
    """
    # Build context from profile if available
    profile_context = ""
    if profile:
        profile_context = f"""
User Profile:
- Name: {profile.name}, Age: {profile.age}, Occupation: {profile.occupation}
- Monthly Income: ₹{profile.monthly_income:,.0f}
- Fixed Expenses: ₹{profile.fixed_expenses:,.0f}
- Variable Expenses: ₹{profile.variable_expenses:,.0f}
- Existing Savings: ₹{profile.existing_savings:,.0f}
- Total Debt: ₹{profile.total_debt:,.0f}
- Financial Goal: {profile.financial_goal or 'Not specified'}
- Goal Amount: ₹{f"{profile.goal_amount:,.0f}" if profile.goal_amount else "0"}
"""

    prompt = f"""You are a friendly, expert financial advisor AI chatbot named "BudgetAI".
Answer the user's financial question in a helpful, concise, and practical way.
Use simple language. Format with bullet points where helpful. Keep response under 200 words.
Never give investment advice for specific stocks. Focus on budgeting, saving, and debt reduction.

{profile_context}

User's Question: {message}

Respond directly and helpfully:"""

    try:
        return _try_generate(prompt, max_tokens=512)
    except HTTPException as e:
        if e.status_code == 429:
            # Offline fallback — rule-based responses
            return _offline_chat_response(message, profile)
        raise


def _offline_chat_response(message: str, profile=None) -> str:
    """
    Smart rule-based financial advisor.
    Uses the user's actual profile numbers to give personalized advice.
    Also extracts inline amounts from the message (e.g. 'I have 4000 per month').
    """
    import re as _re
    msg = message.lower().strip()

    # Pull real numbers from profile
    income        = getattr(profile, 'monthly_income', 0) or 0
    fixed         = getattr(profile, 'fixed_expenses', 0) or 0
    variable      = getattr(profile, 'variable_expenses', 0) or 0
    savings       = getattr(profile, 'existing_savings', 0) or 0
    debt          = getattr(profile, 'total_debt', 0) or 0
    goal          = getattr(profile, 'financial_goal', None) or 'your goal'
    goal_amount   = getattr(profile, 'goal_amount', 0) or 0
    goal_months   = getattr(profile, 'goal_timeframe_months', 0) or 0
    name          = getattr(profile, 'name', 'there') or 'there'

    # ── Extract inline income from message ─────────────────────────────
    # e.g. "I have 4000 per month", "my salary is 50000", "i earn 7000"
    inline_income_match = _re.search(
        r'(?:have|earn|get|salary|income|make|only|just)\s+(?:only\s+|just\s+)?(?:rs\.?|₹)?\s*(\d[\d,]*)\s*(?:per\s+month|/month|monthly|pm)?',
        msg
    )
    if not inline_income_match:
        # Also try plain "4000 per month" or "4000/month"
        inline_income_match = _re.search(r'(\d[\d,]+)\s*(?:per\s+month|/month|monthly|pm\b)', msg)

    if inline_income_match:
        extracted = int(inline_income_match.group(1).replace(',', ''))
        # Only override if meaningfully different from profile (or profile is 0)
        if extracted > 100:
            income = extracted
            # Always re-estimate expenses proportionally when income overridden
            fixed    = round(income * 0.30)
            variable = round(income * 0.25)

    total_exp   = fixed + variable
    disposable  = income - total_exp
    save_20     = round(income * 0.20)
    monthly_save = round(max(disposable * 0.5, save_20)) if income > 0 else 0
    emergency_3m = round(total_exp * 3)

    # ── Budget / plan ────────────────────────────────────────────────────
    if any(w in msg for w in ['budget', 'plan', 'planning', 'allocat', 'split', 'divide', 'how much', 'rupee', 'monthly']):
        if income > 0:
            return (
                f"💰 **Personalized Budget Plan for {name}**\n\n"
                f"Your monthly income: ₹{income:,.0f}\n\n"
                f"**Recommended 50/30/20 Split:**\n"
                f"• 🏠 Needs (50%): ₹{income*0.5:,.0f} — Rent, food, transport, bills\n"
                f"• 🎯 Wants (30%): ₹{income*0.3:,.0f} — Entertainment, shopping, dining out\n"
                f"• 💰 Savings (20%): ₹{save_20:,.0f} — Emergency fund, goals, investments\n\n"
                f"**Your current situation:**\n"
                f"• Fixed expenses: ₹{fixed:,.0f}/month\n"
                f"• Variable expenses: ₹{variable:,.0f}/month\n"
                f"• Disposable income: ₹{disposable:,.0f}/month\n\n"
                f"**Action:** Set up an auto-transfer of ₹{monthly_save:,.0f} to savings on the 1st of every month."
            )
        return "Please fill in your Profile first so I can give you a personalized budget plan! Go to Profile → fill your income and expenses → come back here."

    # ── Save a specific amount ────────────────────────────────────────────
    if any(w in msg for w in ['save', 'saving', 'savings', '10000', '5000', '20000', 'target', 'lakh']):
        # Try to extract a number from the message
        import re
        numbers = re.findall(r'\d+', msg)
        target  = int(numbers[0]) if numbers else (goal_amount or 10000)
        months_needed = round(target / monthly_save) if monthly_save > 0 else 12
        if income > 0:
            return (
                f"💰 **Savings Plan for ₹{target:,}**\n\n"
                f"Based on your ₹{income:,.0f} income:\n\n"
                f"• Save ₹{monthly_save:,.0f}/month → reach ₹{target:,} in **{months_needed} months**\n"
                f"• Save ₹{round(target/6):,}/month → reach it in **6 months**\n"
                f"• Save ₹{round(target/12):,}/month → reach it in **12 months**\n\n"
                f"**How to save more:**\n"
                f"• 🍱 Cook at home — save ₹{round(variable*0.1):,}/month on food\n"
                f"• 📱 Cancel unused subscriptions — save ₹500–₹1,000/month\n"
                f"• 🚌 Use public transport 3 days/week — save ₹{round(variable*0.05):,}/month\n"
                f"• 🎮 Cut entertainment by 30% — save ₹{round(variable*0.08):,}/month\n\n"
                f"Total potential saving: ₹{round(variable*0.23 + 750):,}/month extra!"
            )
        return f"To save ₹{target:,}, aim to put aside a fixed amount every month. Use the 50/30/20 rule — save at least 20% of your income. Fill your Profile for a personalized calculation!"

    # ── Debt ─────────────────────────────────────────────────────────────
    if any(w in msg for w in ['debt', 'loan', 'emi', 'borrow', 'credit', 'repay', 'pay off']):
        if debt > 0 and income > 0:
            debt_payment = round(income * 0.20)
            months_debt  = round(debt / debt_payment) if debt_payment > 0 else 0
            return (
                f"💳 **Debt Repayment Plan for {name}**\n\n"
                f"Your total debt: ₹{debt:,.0f}\n"
                f"Your income: ₹{income:,.0f}/month\n\n"
                f"**Recommended Plan:**\n"
                f"• Pay ₹{debt_payment:,.0f}/month toward debt (20% of income)\n"
                f"• Estimated debt-free in: **{months_debt} months**\n\n"
                f"**Strategies to pay off faster:**\n"
                f"• 🏔️ Avalanche method: Pay highest interest loan first\n"
                f"• ❄️ Snowball method: Clear smallest debt first for motivation\n"
                f"• 💸 Pay ₹{round(debt_payment*1.5):,}/month → debt-free in {round(debt/(debt_payment*1.5))} months\n"
                f"• Avoid new loans/credit card debt while paying off\n"
                f"• Use any bonus/extra income to make lump-sum payments"
            )
        return (
            "💳 **Debt Repayment Tips:**\n"
            "• Pay more than the minimum EMI every month\n"
            "• Avalanche method: pay highest interest debt first\n"
            "• Never miss an EMI — it damages your credit score\n"
            "• Allocate 20% of your income to debt repayment\n"
            "• Once debt is cleared, redirect that EMI amount to savings!"
        )

    # ── Goal ─────────────────────────────────────────────────────────────
    if any(w in msg for w in ['goal', 'target', 'bike', 'car', 'house', 'phone', 'mobile', 'trip', 'vacation', 'marry', 'wedding', 'education']):
        if goal_amount > 0 and income > 0:
            months_to_goal = round(goal_amount / monthly_save) if monthly_save > 0 else 0
            return (
                f"🎯 **Goal Achievement Plan — {goal}**\n\n"
                f"Target amount: ₹{goal_amount:,.0f}\n"
                f"Your timeframe: {goal_months} months\n"
                f"Monthly income: ₹{income:,.0f}\n\n"
                f"**What you need to save:**\n"
                f"• To reach in {goal_months} months: ₹{goal_needed:,}/month\n"
                f"• At current savings rate: ₹{monthly_save:,}/month → {months_to_goal} months\n\n"
                f"**To reach faster:**\n"
                f"• Cut food expenses by 15% → save ₹{round(variable*0.06):,} extra/month\n"
                f"• Cut entertainment by 30% → save ₹{round(variable*0.05):,} extra/month\n"
                f"• Total extra possible: ₹{round(variable*0.11):,}/month\n\n"
                f"Stay consistent — ₹{round(goal_needed/30):,}/day gets you there!"
            )
        return (
            f"🎯 **Goal Planning Tips:**\n"
            f"• Define a clear goal with a specific amount and deadline\n"
            f"• Break it down: if goal is ₹1,20,000 in 12 months → save ₹10,000/month\n"
            f"• Open a separate savings account for your goal\n"
            f"• Set up auto-transfer on payday\n"
            f"• Track progress weekly — celebrate small milestones!"
        )

    # ── Emergency fund ────────────────────────────────────────────────────
    if any(w in msg for w in ['emergency', 'fund', 'rainy', 'crisis', 'unexpected']):
        if income > 0:
            return (
                f"🛡️ **Emergency Fund Plan for {name}**\n\n"
                f"Your monthly expenses: ₹{total_exp:,.0f}\n"
                f"**Target emergency fund (3 months): ₹{emergency_3m:,.0f}**\n"
                f"Your current savings: ₹{savings:,.0f}\n"
                f"Still needed: ₹{max(0, emergency_3m - savings):,.0f}\n\n"
                f"**How to build it:**\n"
                f"• Save ₹{round((emergency_3m - savings) / 6):,}/month → ready in 6 months\n"
                f"• Keep it in a high-interest savings account or liquid fund\n"
                f"• Don't invest this money — it must be instantly accessible\n"
                f"• Never use it for non-emergencies!\n\n"
                f"Once you hit 3 months, aim for 6 months = ₹{total_exp*6:,.0f}"
            )

    # ── Investment ────────────────────────────────────────────────────────
    if any(w in msg for w in ['invest', 'sip', 'mutual fund', 'stock', 'fd', 'fixed deposit', 'rd', 'nps', 'ppf']):
        if income > 0:
            invest_amount = round(income * 0.10)
            return (
                f"📈 **Basic Investment Guidance for {name}**\n\n"
                f"With ₹{income:,.0f} income, you can invest ₹{invest_amount:,}/month (10%)\n\n"
                f"**Beginner Investment Order:**\n"
                f"1️⃣ First: Build emergency fund (₹{emergency_3m:,.0f})\n"
                f"2️⃣ Then: Pay off high-interest debt\n"
                f"3️⃣ Then: Start SIP in index fund (₹{invest_amount:,}/month)\n"
                f"4️⃣ Then: PPF/NPS for tax saving + retirement\n\n"
                f"**Low-risk options:**\n"
                f"• Fixed Deposit — safe, 6-7% returns\n"
                f"• RD (Recurring Deposit) — good for goals\n"
                f"• Index Fund SIP — best long-term wealth builder\n\n"
                f"⚠️ Always consult a SEBI-registered advisor for specific stock advice."
            )

    # ── Income-specific ───────────────────────────────────────────────────
    if any(w in msg for w in ['income', 'salary', 'earn', 'freelan', 'extra income', 'side hustle']):
        if income > 0:
            return (
                f"💼 **Income & Savings Analysis for {name}**\n\n"
                f"Monthly income: ₹{income:,.0f}\n"
                f"Total expenses: ₹{total_exp:,.0f} ({round(total_exp/income*100) if income else 0}% of income)\n"
                f"Disposable: ₹{disposable:,.0f} ({round(disposable/income*100) if income else 0}% of income)\n\n"
                f"**Ideal allocation:**\n"
                f"• Needs: ₹{round(income*0.5):,} (50%)\n"
                f"• Wants: ₹{round(income*0.3):,} (30%)\n"
                f"• Savings: ₹{round(income*0.2):,} (20%)\n\n"
                f"**To increase income:**\n"
                f"• Freelancing in your skill area\n"
                f"• Sell unused items online\n"
                f"• Part-time tutoring or consulting\n"
                f"• Upskill with a certification to get a raise"
            )

    # ── Generic fallback — still financial ───────────────────────────────
    if income > 0:
        return (
            f"💡 **Financial Advice for {name}**\n\n"
            f"Based on your profile (₹{income:,.0f}/month income):\n\n"
            f"**Your key numbers:**\n"
            f"• Monthly expenses: ₹{total_exp:,.0f}\n"
            f"• Available to save: ₹{disposable:,.0f}\n"
            f"• Recommended savings: ₹{monthly_save:,.0f}/month\n\n"
            f"**Top 3 actions for you right now:**\n"
            f"1. Save ₹{monthly_save:,.0f} every month via auto-transfer\n"
            f"2. Build emergency fund of ₹{emergency_3m:,.0f} (3 months expenses)\n"
            f"3. {'Pay off ₹' + f'{debt:,.0f}' + ' debt — allocate ₹' + f'{round(income*0.2):,}' + '/month' if debt > 0 else 'Start a SIP of ₹' + f'{round(income*0.1):,}' + '/month for long-term growth'}\n\n"
            f"Ask me anything specific — savings, debt, goals, or budgeting!"
        )

    return (
        "💡 **I'm your BudgetAI Financial Advisor!**\n\n"
        "I can help you with personalized advice on:\n"
        "• 💰 How to budget your income\n"
        "• 🎯 How to reach your financial goals\n"
        "• 💳 How to pay off debt faster\n"
        "• 🛡️ Building an emergency fund\n"
        "• 📈 Basic investment guidance\n\n"
        "Fill in your **Profile** first for personalized numbers.\n"
        "Then try: *'How should I budget ₹50,000?'* or *'How can I save for a bike?'*"
    )
