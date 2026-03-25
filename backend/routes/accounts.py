from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.client import supabase

router = APIRouter()


class AccountCreate(BaseModel):
    user_id: str
    account_name: str
    account_type: str        # e.g. "savings", "credit", "wallet"
    opening_balance: float = 0


@router.post("/")
def create_account(account: AccountCreate):
    result = supabase.table("accounts").insert({
        "user_id": account.user_id,
        "account_name": account.account_name,
        "account_type": account.account_type,
        "opening_balance": account.opening_balance,
        "current_balance": account.opening_balance   # starts same as opening
    }).execute()

    return result.data[0]


@router.get("/{user_id}")
def get_accounts(user_id: str):
    result = supabase.table("accounts").select("*").eq("user_id", user_id).execute()
    return result.data