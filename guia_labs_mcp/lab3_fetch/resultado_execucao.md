# Resultado da execucao do Lab 3

Data da execucao: 2026-12-09

## Validacoes realizadas

- Python: 3.14.7
- Pacote `mcp-server-fetch`: instalado
- Configuracao em `.vscode/mcp.json`: valida
- Servidor `fetch`: iniciado e encerrado corretamente em modo stdio
- Versao do Pydantic validada: `2.14.2`
- Documentacoes consultadas:
  - React `useActionState`
  - Novidades do Python 3.13
  - Modelos Pydantic
  - Introducao ao MCP
  - Guia do TypeScript sobre declaracoes

## Exercicios com artefatos locais

- Componente React com `useActionState` e validacao de formulario:
  `FormWithActionState.jsx`
- Modelo Pydantic de pedido de e-commerce:
  `pedido.py`
- Resumo das novidades do Python 3.13:
  `python_3.13.md`
- Resumo executivo do MCP:
  `resumo_mcp.md`
- Guia consolidado de tratamento de erros em TypeScript:
  `typescript_erros.md`

## Validacao Pydantic

O arquivo `pedido.py` foi executado com sucesso e produziu um pedido valido:

```json
{
  "id": 1001,
  "cliente": {
    "id": 7,
    "nome": "Ana Silva",
    "email": "ana@example.com"
  },
  "itens": [
    {"produto": "Teclado", "quantidade": 1, "preco": 249.9},
    {"produto": "Mouse", "quantidade": 2, "preco": 89.9}
  ],
  "status": "recebido"
}
```

## Observacao

A referencia alternativa de tratamento de erros em TypeScript retornou HTTP 404.
Por isso, o artefato foi baseado na documentacao oficial disponivel.

## Estrutura do banco SQLite

### `categorias`

- `id` — INTEGER, chave primaria
- `nome` — TEXT, obrigatorio

### `produtos`

- `id` — INTEGER, chave primaria
- `nome` — TEXT, obrigatorio
- `categoria_id` — INTEGER, obrigatorio
- `preco` — REAL, obrigatorio
- `estoque` — INTEGER, obrigatorio, padrao `0`

### `clientes`

- `id` — INTEGER, chave primaria
- `nome` — TEXT, obrigatorio
- `email` — TEXT, obrigatorio
- `cidade` — TEXT, obrigatorio

### `pedidos`

- `id` — INTEGER, chave primaria
- `cliente_id` — INTEGER, obrigatorio
- `data_pedido` — TEXT, obrigatorio
- `status` — TEXT, padrao `'concluido'`

### `itens_pedido`

- `id` — INTEGER, chave primaria
- `pedido_id` — INTEGER, obrigatorio
- `produto_id` — INTEGER, obrigatorio
- `quantidade` — INTEGER, obrigatorio
- `preco_unit` — REAL, obrigatorio

### `sqlite_sequence`

Tabela interna do SQLite usada para controlar campos com `AUTOINCREMENT`.

## Resultados das consultas SQLite

### 5.1 — Cinco produtos mais caros

| Produto | Preço | Estoque |
|---|---:|---:|
| Notebook Ultra Slim | R$ 5.899,00 | 8 |
| Notebook Pro 15" | R$ 4.299,90 | 12 |
| Monitor Ultrawide 34" | R$ 2.799,00 | 4 |
| Notebook Básico 14" | R$ 2.199,90 | 20 |
| Placa de Vídeo RTX 4060 | R$ 2.199,00 | 6 |

### 5.2 — Mês com maior faturamento

| Mês | Faturamento |
|---|---:|
| Novembro/2024 | R$ 7.897,70 |

### 5.3 — Três clientes que mais gastaram

| Cliente | Pedidos | Total gasto |
|---|---:|---:|
| Diego Alves | 2 | R$ 8.478,70 |
| Ana Costa | 3 | R$ 8.288,60 |
| Elena Souza | 2 | R$ 5.429,60 |

### 5.4 — Produtos com estoque abaixo de 10

| Produto | Estoque |
|---|---:|
| Processador i7-13ª Gen | 3 |
| Monitor Ultrawide 34" | 4 |
| Placa de Vídeo RTX 4060 | 6 |
| Headset Gamer 7.1 | 7 |
| Notebook Ultra Slim | 8 |
| Monitor 27" QHD | 9 |

### 5.5 — Produto verificado

| Produto | Categoria | Preço | Estoque |
|---|---|---:|---:|
| Teclado Mecânico RGB | Periféricos | R$ 349,90 | 25 |

O produto já existia no banco; não foi inserido novamente.

### 5.6 — Relatório consolidado

| Métrica | Resultado |
|---|---:|
| Total de pedidos | 15 |
| Faturamento total | R$ 32.452,50 |
| Ticket médio por pedido | R$ 2.163,50 |
| Produto mais vendido | Mouse Wireless Ergonômico — 5 unidades |
| Categoria com maior receita | Notebooks — R$ 16.698,70 |
