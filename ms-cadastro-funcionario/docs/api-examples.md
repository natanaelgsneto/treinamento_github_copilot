# Exemplos da API

Use `http://localhost:8007` quando a aplicação estiver no Docker Compose. Para uma execução local no host, use a porta configurada em `API_PORT` (no comando local do README, `8000`). A referência completa e interativa está em `/docs`.

## Health check

```http
GET /api/v1/health/
GET /api/v1/health/liveness
GET /api/v1/health/readiness
```

O health check completo pode retornar `503` se uma dependência estiver indisponível. `/health` na raiz é um health check simples usado pelo container.

## Criar funcionário

```http
POST /api/v1/funcionarios
Content-Type: application/json
```

```json
{
  "nome_completo": "João Silva Santos",
  "email": "joao.santos@example.com",
  "cargo": "Desenvolvedor Senior",
  "data_admissao": "2024-01-15",
  "telefone": "(11) 99999-9999",
  "departamento": "Tecnologia",
  "salario": 5000,
  "ativo": false
}
```

Campos obrigatórios: `nome_completo`, `email`, `cargo` e `data_admissao`. O e-mail deve ser único; duplicidade retorna `409`.

## Listar e filtrar

```http
GET /api/v1/funcionarios?skip=0&limit=10
GET /api/v1/funcionarios?departamento=Tecnologia&cargo=Desenvolvedor&skip=0&limit=10
```

`skip` começa em `0`; `limit` vai de `1` a `100` e o padrão é `10`. `page` e `size` são aceitos como parâmetros legados.

## Consultar, atualizar e excluir

```http
GET /api/v1/funcionarios/507f1f77bcf86cd799439011
PUT /api/v1/funcionarios/507f1f77bcf86cd799439011
DELETE /api/v1/funcionarios/507f1f77bcf86cd799439011
```

Exemplo de atualização parcial:

```json
{
  "cargo": "Tech Lead",
  "departamento": "Arquitetura",
  "ativo": true
}
```

`email` e `data_admissao` são imutáveis. A exclusão retorna `409` quando `ativo` é verdadeiro; em sucesso retorna `204` sem corpo.

## Códigos de erro

- `400`: ID inválido ou regra de negócio.
- `404`: funcionário não encontrado.
- `409`: e-mail duplicado ou exclusão impedida.
- `422`: corpo ou parâmetros inválidos.

As rotas de validação de e-mail e CPF e os endpoints de saúde também estão listados em `http://localhost:8007/docs`.
