from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import users, accounts, transactions, goals, analytics

app = FastAPI(title="FinSight API", version="1.0")

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route groups
app.include_router(users.router,        prefix="/users",        tags=["Users"])
app.include_router(accounts.router,     prefix="/accounts",     tags=["Accounts"])
app.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
app.include_router(goals.router,        prefix="/goals",        tags=["Goals"])
app.include_router(analytics.router,    prefix="/analytics",    tags=["Analytics"])


@app.get("/")
def root():
    return {"message": "FinSight API is running"}