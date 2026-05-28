from fastapi import APIRouter, Query
from .schemas import (
    AccountCreate, AccountResponse,
    DepositRequest, WithdrawRequest, TransferRequest,
    TransactionResponse, MessageResponse,
)
from . import services

# ── Accounts router ────────────────────────────────────────

accounts_router = APIRouter(prefix="/accounts", tags=["Contas"])


@accounts_router.post("/", response_model=AccountResponse, status_code=201)
async def create_account(body: AccountCreate):
    """Cria uma nova conta bancária."""
    return await services.create_account(body.owner, body.cpf, body.initial_deposit)


@accounts_router.get("/", response_model=list[AccountResponse])
async def list_accounts():
    """Lista todas as contas."""
    return await services.list_accounts()


@accounts_router.get("/{account_id}", response_model=AccountResponse)
async def get_account(account_id: int):
    """Retorna os dados de uma conta específica."""
    return await services.get_account(account_id)


# ── Transactions router ────────────────────────────────────

transactions_router = APIRouter(prefix="/accounts", tags=["Transações"])


@transactions_router.post("/{account_id}/deposit", response_model=MessageResponse)
async def deposit(account_id: int, body: DepositRequest):
    """Realiza um depósito na conta."""
    return await services.deposit(account_id, body.amount, body.description)


@transactions_router.post("/{account_id}/withdraw", response_model=MessageResponse)
async def withdraw(account_id: int, body: WithdrawRequest):
    """Realiza um saque na conta."""
    return await services.withdraw(account_id, body.amount, body.description)


@transactions_router.post("/{account_id}/transfer", response_model=MessageResponse)
async def transfer(account_id: int, body: TransferRequest):
    """Transfere valor para outra conta."""
    return await services.transfer(account_id, body.target_account_id, body.amount, body.description)


@transactions_router.get("/{account_id}/statement", response_model=list[TransactionResponse])
async def statement(
    account_id: int,
    limit: int = Query(20, ge=1, le=100, description="Número máximo de transações"),
):
    """Retorna o extrato da conta (últimas N transações)."""
    return await services.get_statement(account_id, limit)
