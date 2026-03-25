from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from database.client import supabase
from services.parser import parse_csv
from typing import Optional

router = APIRouter()


class TransactionCreate(BaseModel):
    user_id: str
    account_id: str
    transaction_date: str     # "YYYY-MM-DD"
    description: str
    amount: float
    transaction_type: str     # "credit" or "debit"


# --- Manual single transaction ---
@router.post("/")
def create_transaction(txn: TransactionCreate):
    result = supabase.table("transactions").insert({
        "user_id": txn.user_id,
        "account_id": txn.account_id,
        "transaction_date": txn.transaction_date,
        "description": txn.description,
        "amount": txn.amount,
        "transaction_type": txn.transaction_type,
        "predicted_category": "Uncategorized",   # ML will fill this later
        "is_anomaly": False
    }).execute()

    return result.data[0]


# --- Get all transactions for a user ---
@router.get("/{user_id}")
def get_transactions(user_id: str):
    result = (
        supabase.table("transactions")
        .select("*")
        .eq("user_id", user_id)
        .order("transaction_date", desc=True)
        .execute()
    )
    return result.data


# --- CSV bulk upload ---
@router.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    account_id: str = Form(...)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    contents = await file.read()
    rows = parse_csv(contents)

    if not rows:
        raise HTTPException(status_code=400, detail="CSV is empty or invalid")

    # Attach user_id and account_id to every row
    for row in rows:
        row["user_id"] = user_id
        row["account_id"] = account_id
        row["predicted_category"] = "Uncategorized"
        row["is_anomaly"] = False

    result = supabase.table("transactions").insert(rows).execute()

    return {
        "message": f"{len(rows)} transactions uploaded successfully",
        "count": len(rows)
    }