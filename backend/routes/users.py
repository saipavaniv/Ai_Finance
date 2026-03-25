from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.client import supabase

router = APIRouter()


class UserCreate(BaseModel):
    email: str
    name: str


@router.post("/")
def create_user(user: UserCreate):
    # Check if user already exists
    existing = supabase.table("users").select("*").eq("email", user.email).execute()
    if existing.data:
        return existing.data[0]  # return existing user, not error

    result = supabase.table("users").insert({
        "email": user.email,
        "name": user.name
    }).execute()

    return result.data[0]


@router.get("/{user_id}")
def get_user(user_id: str):
    result = supabase.table("users").select("*").eq("user_id", user_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="User not found")
    return result.data[0]