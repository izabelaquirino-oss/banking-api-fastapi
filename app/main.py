from fastapi import FastAPI
from contextlib import asynccontextmanager

from .database import init_db
from .routers import accounts_router, transactions_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="🏦 Banking API",
    description=(
        "API bancária assíncrona construída com **FastAPI** + **aiosqlite**.\n\n"
        "Permite criar contas, realizar depósitos, saques e transferências, "
        "além de consultar extratos."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(accounts_router)
app.include_router(transactions_router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Bem-vinda à Banking API 🏦",
        "docs": "/docs",
        "redoc": "/redoc",
    }
