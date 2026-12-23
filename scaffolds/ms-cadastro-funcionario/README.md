# Scaffold — Microserviço de Cadastro de Funcionários

Estrutura inicial reutilizável baseada na `refinamento/tasks/task_1.md`. Inclui somente a organização dos pacotes, configurações por ambiente, dependências e o ponto de entrada FastAPI. Não contém regras de negócio nem operações CRUD.

## Estrutura

```text
app/
├── application/
├── domain/
├── infrastructure/
│   └── config/
├── presentation/
└── shared/
```

## Executar localmente

Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

A documentação OpenAPI fica em `http://127.0.0.1:8000/docs`. As configurações podem ser sobrescritas por variáveis de ambiente; `.env` é local e ignorado pelo Git.
