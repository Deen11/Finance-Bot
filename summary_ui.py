"""Telegram-friendly presentation helpers for finance summaries."""

import calendar
from datetime import datetime


CATEGORY_EMOJIS = {
    "Food": "🍜",
    "Transport": "🚆",
    "Shopping": "🛍️",
    "Family": "👨‍👩‍👧",
    "Savings": "🏦",
    "Subscriptions": "🔁",
    "Income": "💰",
    "Other": "📦",
}


def progress_bar(value: float, total: float, width: int = 10) -> str:
    """Build a compact progress bar capped at its display width."""
    if total <= 0 or width <= 0:
        return "░" * max(width, 0)
    filled = min(width, max(0, round(value / total * width)))
    return "█" * filled + "░" * (width - filled)


def render_monthly_summary(
    data: dict,
    budget: float,
    now: datetime,
    *,
    title: str = "Monthly overview",
) -> str:
    """Render an actionable month-to-date summary for a Telegram message."""
    expenses = float(data.get("expenses", 0))
    income = float(data.get("income", 0))
    net = float(data.get("net", income - expenses))
    categories = data.get("categories", {})

    days_in_month = calendar.monthrange(now.year, now.month)[1]
    days_elapsed = now.day
    days_left = days_in_month - days_elapsed + 1
    daily_average = expenses / days_elapsed if days_elapsed else 0
    projected = daily_average * days_in_month

    budget_pct = expenses / budget * 100 if budget > 0 else 0
    remaining = budget - expenses
    budget_bar = progress_bar(expenses, budget)

    if budget <= 0:
        budget_status = "Budget tracking is off"
        allowance_line = ""
        pace_line = ""
    elif remaining < 0:
        budget_status = f"🚨 *${abs(remaining):,.2f} over budget*"
        allowance_line = ""
        pace_line = f"At this pace: `${projected:,.2f}` by month-end"
    elif remaining == 0:
        budget_status = "🚨 *Budget limit reached*"
        allowance_line = ""
        pace_line = f"At this pace: `${projected:,.2f}` by month-end"
    else:
        status_emoji = "⚠️" if budget_pct >= 80 or projected > budget else "✅"
        budget_status = f"{status_emoji} *${remaining:,.2f} left*"
        daily_allowance = remaining / days_left if days_left else 0
        allowance_line = f"Safe to spend: `${daily_allowance:,.2f}/day`"
        pace_emoji = "✅" if projected <= budget else "⚠️"
        pace_line = f"{pace_emoji} At this pace: `${projected:,.2f}` by month-end"

    category_lines = []
    for category, amount in categories.items():
        amount = float(amount)
        share = amount / expenses * 100 if expenses else 0
        emoji = CATEGORY_EMOJIS.get(category, "▪️")
        category_lines.append(
            f"{emoji} *{category}*  `${amount:,.2f}` · {share:.0f}%\n"
            f"`{progress_bar(amount, expenses)}`"
        )
    breakdown = "\n".join(category_lines) if category_lines else "_No expenses logged yet._"

    net_emoji = "🟢" if net >= 0 else "🔴"
    pacing_lines = "\n".join(line for line in (allowance_line, pace_line) if line)
    if pacing_lines:
        pacing_lines = f"\n{pacing_lines}"

    return (
        f"📊 *{title}*\n"
        f"_{data.get('month', now.strftime('%B %Y'))}_\n\n"
        f"*BUDGET*\n"
        f"`{budget_bar}` *{budget_pct:.0f}%*\n"
        f"{budget_status}{pacing_lines}\n\n"
        f"*CASH FLOW*\n"
        f"💰 Income   `${income:,.2f}`\n"
        f"💸 Spent    `${expenses:,.2f}`\n"
        f"{net_emoji} Net      `${net:,.2f}`\n\n"
        f"*WHERE IT WENT*\n"
        f"{breakdown}\n\n"
        f"_Updated {now.strftime('%d %b, %I:%M %p')}_\n"
        f"/today · /budget · /history"
    )
