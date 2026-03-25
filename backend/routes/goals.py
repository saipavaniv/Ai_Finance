from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.client import supabase

router = APIRouter()


class GoalCreate(BaseModel):
    user_id: str
    goal_name: str
    target_amount: float
    current_amount: float = 0
    deadline: str           # "YYYY-MM-DD"


class GoalUpdate(BaseModel):
    current_amount: float


@router.post("/")
def create_goal(goal: GoalCreate):
    result = supabase.table("savings_goals").insert({
        "user_id": goal.user_id,
        "goal_name": goal.goal_name,
        "target_amount": goal.target_amount,
        "current_amount": goal.current_amount,
        "deadline": goal.deadline
    }).execute()

    return result.data[0]


@router.get("/{user_id}")
def get_goals(user_id: str):
    result = supabase.table("savings_goals").select("*").eq("user_id", user_id).execute()
    return result.data


@router.put("/{goal_id}")
def update_goal_progress(goal_id: str, update: GoalUpdate):
    result = supabase.table("savings_goals").update({
        "current_amount": update.current_amount
    }).eq("goal_id", goal_id).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Goal not found")

    return result.data[0]