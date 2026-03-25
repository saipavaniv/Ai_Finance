from fastapi import APIRouter
from database.client import supabase
from collections import defaultdict

router = APIRouter()


def compute_health_score(transactions: list, goals: list) -> int:
    """
    Scores the user 0–100 based on their financial behavior.

    Breakdown:
    - 40 pts: Spending trend (are they spending more each month?)
    - 30 pts: Anomaly rate (how many flagged transactions?)
    - 30 pts: Savings goal progress (average % complete)
    """
    score = 100

    # --- Anomaly penalty ---
    total = len(transactions)
    anomalies = sum(1 for t in transactions if t.get("is_anomaly"))
    if total > 0:
        anomaly_rate = anomalies / total
        score -= int(anomaly_rate * 30)   # up to -30

    # --- Spending trend penalty ---
    # Group debits by month and check if spending is going up
    monthly = defaultdict(float)
    for t in transactions:
        if t["transaction_type"] == "debit":
            month = t["transaction_date"][:7]   # "YYYY-MM"
            monthly[month] += t["amount"]

    months_sorted = sorted(monthly.keys())
    if len(months_sorted) >= 2:
        last = monthly[months_sorted[-1]]
        prev = monthly[months_sorted[-2]]
        if last > prev * 1.2:   # spending grew >20%
            score -= 20
        elif last > prev:
            score -= 10

    # --- Goal progress bonus ---
    if goals:
        avg_progress = sum(
            min(g["current_amount"] / g["target_amount"], 1.0)
            for g in goals if g["target_amount"] > 0
        ) / len(goals)
        score += int(avg_progress * 10)    # up to +10 back

    return max(0, min(score, 100))   # clamp 0–100


@router.get("/{user_id}")
def get_analytics(user_id: str):
    # Fetch transactions
    txn_result = (
        supabase.table("transactions")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )
    transactions = txn_result.data

    # Fetch goals
    goal_result = supabase.table("savings_goals").select("*").eq("user_id", user_id).execute()
    goals = goal_result.data

    # --- Monthly totals ---
    monthly_spent = defaultdict(float)
    monthly_saved = defaultdict(float)
    category_totals = defaultdict(float)

    for t in transactions:
        month = t["transaction_date"][:7]
        if t["transaction_type"] == "debit":
            monthly_spent[month] += t["amount"]
            category_totals[t.get("predicted_category", "Uncategorized")] += t["amount"]
        else:
            monthly_saved[month] += t["amount"]

    # --- Health score ---
    health_score = compute_health_score(transactions, goals)

    # --- Summary numbers ---
    total_spent = sum(monthly_spent.values())
    total_saved = sum(monthly_saved.values())

    return {
        "health_score": health_score,
        "total_spent": round(total_spent, 2),
        "total_saved": round(total_saved, 2),
        "monthly_spent": dict(monthly_spent),    # { "2024-01": 5400.0, ... }
        "monthly_saved": dict(monthly_saved),
        "category_breakdown": dict(category_totals),  # for pie chart
        "anomaly_count": sum(1 for t in transactions if t.get("is_anomaly")),
        "goals": goals
    }