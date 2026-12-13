# Task 1 - Estrutura e Configuração Inicial

## Objetivo
Preparar a estrutura executável do microserviço, suas dependências de runtime e configurações por ambiente.

## Principais Entregas
- Pacotes para `domain`, `application`, `infrastructure`, `presentation` e `shared`.
- Dependências base para FastAPI, Pydantic, Motor e Uvicorn.
- Settings centralizados e `.env.example` sem credenciais reais.
- Ponto de entrada mínimo da aplicação FastAPI e `.gitignore` adequado a Python.

## Critério de Pronto
- A aplicação pode ser importada e iniciada com as instruções fornecidas.
- As configurações são obtidas por settings/ambiente, não espalhadas pelo código.
- As pastas representam responsabilidades claras e usam nomes consistentes.

## Prompt de Execução
Como especialista em arquitetura Python, crie a base do `ms-cadastro-funcionario` usando a estrutura DDD simplificada descrita em `refinamento.md`. Organize os módulos em `app/domain`, `app/application`, `app/infrastructure`, `app/presentation` e `app/shared`. Configure as dependências de runtime FastAPI, Pydantic, Motor e Uvicorn, um ponto de entrada mínimo, settings centralizados e `.env.example` com `MONGODB_URL`, `DATABASE_NAME`, `API_HOST`, `API_PORT`, `ENVIRONMENT` e `LOG_LEVEL`. Não inclua segredos no repositório nem implemente regras de negócio, endpoints CRUD ou testes nesta etapa. Use `snake_case` para módulos e funções, `PascalCase` para classes, type hints e imports explícitos. Mantenha a configuração substituível por ambiente e documente no README existente o setup inicial sem duplicar conteúdo.
