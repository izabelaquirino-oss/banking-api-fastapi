from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


# ── Accounts ──────────────────────────────────────────────

class AccountCreate(BaseModel):
    owner: str = Field(..., min_length=3, examples=["Maria Silva"])
    cpf: str   = Field(..., pattern=r"^\d{11}$", examples=["12345678901"])
    initial_deposit: float = Field(0.0, ge=0)

    @field_validator("cpf")
    @classmethod
    def cpf_must_be_digits(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("CPF deve conter apenas dígitos")
        return v


class AccountResponse(BaseModel):
    id: int
    owner: str
    cpf: str
    balance: float
    created_at: str


# ── Transactions ───────────────────────────────────────────

class DepositRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Valor a depositar (> 0)")
    description: Optional[str] = None


class WithdrawRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Valor a sacar (> 0)")
    description: Optional[str] = None


class TransferRequest(BaseModel):
    target_account_id: int = Field(..., description="ID da conta destino")
    amount: float = Field(..., gt=0, description="Valor a transferir (> 0)")
    description: Optional[str] = None


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    type: str
    amount: float
    related_account: Optional[int]
    description: Optional[str]
    created_at: str


# ── Generic ────────────────────────────────────────────────

class MessageResponse(BaseModel):
    message: str
    balance: Optional[float] = None
