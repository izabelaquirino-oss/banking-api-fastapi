# 🏦 Banking API — FastAPI Assíncrona

API bancária assíncrona desenvolvida com **FastAPI** e **aiosqlite** como projeto prático da trilha Python da DIO.

## ✨ Funcionalidades

| Endpoint | Método | Descrição |
|---|---|---|
| `/accounts` | POST | Criar conta (com depósito inicial opcional) |
| `/accounts` | GET | Listar todas as contas |
| `/accounts/{id}` | GET | Buscar conta por ID |
| `/accounts/{id}/deposit` | POST | Depositar valor |
| `/accounts/{id}/withdraw` | POST | Sacar valor |
| `/accounts/{id}/transfer` | POST | Transferir para outra conta |
| `/accounts/{id}/statement` | GET | Ver extrato (últimas N transações) |

## 🚀 Como rodar

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Iniciar o servidor
uvicorn app.main:app --reload

# 3. Acessar a documentação interativa
# http://localhost:8000/docs
```

## 🏗️ Estrutura do projeto

```
banking-api/
├── app/
│   ├── __init__.py
│   ├── main.py        # Aplicação FastAPI + lifespan
│   ├── database.py    # Conexão assíncrona com SQLite
│   ├── schemas.py     # Modelos Pydantic (validação)
│   ├── routers.py     # Endpoints (accounts + transactions)
│   └── services.py    # Lógica de negócio
├── requirements.txt
└── README.md
```

## 🛠️ Stack

- **FastAPI** — framework web moderno e rápido
- **aiosqlite** — SQLite assíncrono (sem bloquear o event loop)
- **Pydantic v2** — validação e serialização de dados
- **Uvicorn** — servidor ASGI de alta performance

## 📚 Conceitos aplicados

- **Async/await** em toda a camada de acesso a dados
- **Context managers assíncronos** (`async with`) para gerenciar conexões
- **Lifespan events** do FastAPI para inicializar o banco na subida
- **Separação de responsabilidades**: routers → services → database
- **Tratamento de erros** com `HTTPException` semântica (404, 400, 422)
- **Validação** com Pydantic (CPF só dígitos, valores positivos, etc.)

## 💡 Exemplo de uso

```bash
# Criar conta
curl -X POST http://localhost:8000/accounts \
  -H "Content-Type: application/json" \
  -d '{"owner": "Maria Silva", "cpf": "12345678901", "initial_deposit": 1000}'

# Depositar
curl -X POST http://localhost:8000/accounts/1/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": 500, "description": "Salário"}'

# Transferir
curl -X POST http://localhost:8000/accounts/1/transfer \
  -H "Content-Type: application/json" \
  -d '{"target_account_id": 2, "amount": 200, "description": "Pagamento"}'
```
