# Task 6 - Endpoints REST

## Objetivo
Expor os casos de uso como endpoints REST FastAPI com contratos e respostas HTTP documentados.

## Principais Entregas
- Rotas para criar, listar, buscar, atualizar e excluir funcionários.
- Filtros por departamento/cargo e paginação na listagem.
- Dependências FastAPI para fornecer casos de uso e repositório.
- Códigos HTTP e modelos de resposta definidos por operação.

## Critério de Pronto
- Todos os endpoints CRUD descritos no refinamento estão expostos sob `/api/v1`.
- As rotas delegam a operação à camada de aplicação.
- Erros de validação, duplicidade, ausência e exclusão bloqueada têm respostas apropriadas.

## Prompt de Execução
Implemente os endpoints REST usando FastAPI, schemas da apresentação e casos de uso da aplicação. Disponibilize `POST` e `GET /api/v1/funcionarios`, `GET` e `PUT /api/v1/funcionarios/{id}`, e `DELETE /api/v1/funcionarios/{id}`. A listagem deve aceitar filtros opcionais por departamento e cargo, além de paginação. Use `Depends` ou mecanismo equivalente para injetar dependências; não acesse coleções MongoDB diretamente nas rotas. Defina `response_model`, status de sucesso e documentação dos erros esperados. Converta somente exceções conhecidas para respostas HTTP adequadas, deixando erros inesperados visíveis nos logs e retornando falha apropriada. Organize routers por recurso/versão e mantenha controladores enxutos. Não implemente testes.
