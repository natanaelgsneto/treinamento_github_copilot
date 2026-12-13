# Task 5 - Schemas Pydantic

## Objetivo
Definir os modelos de entrada, consulta e resposta usados pela API, com validação e documentação OpenAPI.

## Principais Entregas
- Schemas separados para criação, atualização, listagem e resposta.
- Validações de formato e limites para campos e paginação.
- Mapeamento explícito entre schemas HTTP e DTOs da aplicação.
- Exemplos e descrições dos campos relevantes na documentação da API.

## Critério de Pronto
- Payloads inválidos são rejeitados com mensagens de validação claras.
- A atualização permite somente campos editáveis conforme a história.
- Schemas não realizam operações de negócio ou acesso a dados.

## Prompt de Execução
Crie os schemas Pydantic da camada de apresentação, compatíveis com a versão já definida nas dependências do projeto. Separe modelos de criação, atualização, filtros de listagem e resposta. Valide nome completo, formato de email, cargo não vazio, data de admissão, telefone quando informado e limites de `skip`/`limit`. Na atualização aceite os campos mutáveis definidos na história e impeça mudança de email e data de admissão. Inclua descrições e exemplos úteis para OpenAPI. Faça conversões explícitas entre schemas e DTOs da aplicação, sem adicionar acesso ao MongoDB nem duplicar regras que pertencem ao domínio. Use os validadores recomendados pela versão do Pydantic em uso, nomes consistentes e type hints. Não implemente testes.
