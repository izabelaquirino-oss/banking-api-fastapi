from fastapi import HTTPException
from .database import get_db


# ── Helpers ────────────────────────────────────────────────

async def _get_account_or_404(db, account_id: int):
    async with db.execute(
        "SELECT * FROM accounts WHERE id = ?", (account_id,)
    ) as cur:
        row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail=f"Conta {account_id} não encontrada")
    return row


# ── Account services ───────────────────────────────────────

async def create_account(owner: str, cpf: str, initial_deposit: float) -> dict:
    async with get_db() as db:
        # checar CPF duplicado
        async with db.execute("SELECT id FROM accounts WHERE cpf = ?", (cpf,)) as cur:
            if await cur.fetchone():
                raise HTTPException(status_code=400, detail="CPF já cadastrado")

        cur = await db.execute(
            "INSERT INTO accounts (owner, cpf, balance) VALUES (?, ?, ?) RETURNING *",
            (owner, cpf, initial_deposit),
        )
        account = await cur.fetchone()

        if initial_deposit > 0:
            await db.execute(
                "INSERT INTO transactions (account_id, type, amount, description) VALUES (?, ?, ?, ?)",
                (account["id"], "deposit", initial_deposit, "Depósito inicial"),
            )

        await db.commit()
        return dict(account)


async def list_accounts() -> list[dict]:
    async with get_db() as db:
        async with db.execute("SELECT * FROM accounts ORDER BY id") as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]


async def get_account(account_id: int) -> dict:
    async with get_db() as db:
        return dict(await _get_account_or_404(db, account_id))


# ── Transaction services ───────────────────────────────────

async def deposit(account_id: int, amount: float, description: str | None) -> dict:
    async with get_db() as db:
        account = await _get_account_or_404(db, account_id)
        new_balance = account["balance"] + amount

        await db.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_balance, account_id))
        await db.execute(
            "INSERT INTO transactions (account_id, type, amount, description) VALUES (?, ?, ?, ?)",
            (account_id, "deposit", amount, description),
        )
        await db.commit()
        return {"message": "Depósito realizado com sucesso", "balance": new_balance}


async def withdraw(account_id: int, amount: float, description: str | None) -> dict:
    async with get_db() as db:
        account = await _get_account_or_404(db, account_id)

        if account["balance"] < amount:
            raise HTTPException(status_code=422, detail="Saldo insuficiente")

        new_balance = account["balance"] - amount
        await db.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_balance, account_id))
        await db.execute(
            "INSERT INTO transactions (account_id, type, amount, description) VALUES (?, ?, ?, ?)",
            (account_id, "withdraw", amount, description),
        )
        await db.commit()
        return {"message": "Saque realizado com sucesso", "balance": new_balance}


async def transfer(origin_id: int, target_id: int, amount: float, description: str | None) -> dict:
    if origin_id == target_id:
        raise HTTPException(status_code=400, detail="Conta de origem e destino são iguais")

    async with get_db() as db:
        origin = await _get_account_or_404(db, origin_id)
        target = await _get_account_or_404(db, target_id)

        if origin["balance"] < amount:
            raise HTTPException(status_code=422, detail="Saldo insuficiente para transferência")

        new_origin_balance = origin["balance"] - amount
        new_target_balance = target["balance"] + amount

        await db.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_origin_balance, origin_id))
        await db.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_target_balance, target_id))
        await db.execute(
            "INSERT INTO transactions (account_id, type, amount, related_account, description) VALUES (?, ?, ?, ?, ?)",
            (origin_id, "transfer_out", amount, target_id, description),
        )
        await db.execute(
            "INSERT INTO transactions (account_id, type, amount, related_account, description) VALUES (?, ?, ?, ?, ?)",
            (target_id, "transfer_in", amount, origin_id, description),
        )
        await db.commit()
        return {"message": f"Transferência de R$ {amount:.2f} realizada com sucesso", "balance": new_origin_balance}


async def get_statement(account_id: int, limit: int = 20) -> list[dict]:
    async with get_db() as db:
        await _get_account_or_404(db, account_id)
        async with db.execute(
            "SELECT * FROM transactions WHERE account_id = ? ORDER BY id DESC LIMIT ?",
            (account_id, limit),
        ) as cur:
            rows = await cur.fetchall()
        return [dict(r) for r in rows]
