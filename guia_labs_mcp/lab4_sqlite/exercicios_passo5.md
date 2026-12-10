# Exercícios guiados — Passo 5

Resultados consultados no banco `C:\Users\Natan\labs-mcp\lab4-workspace\loja.db`.

## 5.1 — Cinco produtos mais caros

```sql
SELECT nome, preco, estoque
FROM produtos
ORDER BY preco DESC, nome
LIMIT 5;
```

| Produto | Preço | Estoque |
|---|---:|---:|
| Notebook Ultra Slim | R$ 5.899,00 | 8 |
| Notebook Pro 15" | R$ 4.299,90 | 12 |
| Monitor Ultrawide 34" | R$ 2.799,00 | 4 |
| Notebook Básico 14" | R$ 2.199,90 | 20 |
| Placa de Vídeo RTX 4060 | R$ 2.199,00 | 6 |

## 5.2 — Mês com maior faturamento

```sql
SELECT strftime('%Y-%m', p.data_pedido) AS mes,
       SUM(ip.quantidade * ip.preco_unit) AS faturamento
FROM pedidos AS p
JOIN itens_pedido AS ip ON ip.pedido_id = p.id
GROUP BY mes
ORDER BY faturamento DESC
LIMIT 1;
```

**Maior faturamento:** novembro de 2024 — **R$ 7.897,70**.

## 5.3 — Três clientes que mais gastaram

```sql
SELECT c.nome,
       COUNT(DISTINCT p.id) AS numero_pedidos,
       SUM(ip.quantidade * ip.preco_unit) AS total_gasto
FROM clientes AS c
JOIN pedidos AS p ON p.cliente_id = c.id
JOIN itens_pedido AS ip ON ip.pedido_id = p.id
GROUP BY c.id, c.nome
ORDER BY total_gasto DESC
LIMIT 3;
```

| Cliente | Pedidos | Total gasto |
|---|---:|---:|
| Diego Alves | 2 | R$ 8.478,70 |
| Ana Costa | 3 | R$ 8.288,60 |
| Elena Souza | 2 | R$ 5.429,60 |

## 5.4 — Produtos com estoque abaixo de 10

```sql
SELECT nome, estoque
FROM produtos
WHERE estoque < 10
ORDER BY estoque, nome;
```

| Produto | Estoque |
|---|---:|
| Processador i7-13ª Gen | 3 |
| Monitor Ultrawide 34" | 4 |
| Placa de Vídeo RTX 4060 | 6 |
| Headset Gamer 7.1 | 7 |
| Notebook Ultra Slim | 8 |
| Monitor 27" QHD | 9 |

## 5.5 — Inserção de produto

O produto **Teclado Mecânico RGB** já estava cadastrado com os valores solicitados. Foi verificado no banco e não foi inserido novamente, para evitar duplicação.

```sql
SELECT pr.nome, cat.nome AS categoria, pr.preco, pr.estoque
FROM produtos AS pr
JOIN categorias AS cat ON cat.id = pr.categoria_id
WHERE pr.nome = 'Teclado Mecânico RGB';
```

**Resultado verificado:** Teclado Mecânico RGB — Periféricos — R$ 349,90 — estoque 25.

## 5.6 — Relatório consolidado

### Total de pedidos, faturamento e ticket médio

```sql
SELECT
    (SELECT COUNT(*) FROM pedidos) AS total_pedidos,
    (SELECT SUM(quantidade * preco_unit) FROM itens_pedido) AS faturamento_total,
    (SELECT SUM(quantidade * preco_unit) FROM itens_pedido)
        / (SELECT COUNT(*) FROM pedidos) AS ticket_medio;
```

- **Pedidos realizados:** 15
- **Faturamento total:** R$ 32.452,50
- **Ticket médio por pedido:** R$ 2.163,50

### Produto mais vendido em quantidade

```sql
SELECT pr.nome, SUM(ip.quantidade) AS quantidade_vendida
FROM itens_pedido AS ip
JOIN produtos AS pr ON pr.id = ip.produto_id
GROUP BY pr.id, pr.nome
ORDER BY quantidade_vendida DESC
LIMIT 1;
```

**Resultado:** Mouse Wireless Ergonômico — **5 unidades**.

### Categoria com maior receita

```sql
SELECT cat.nome,
       SUM(ip.quantidade * ip.preco_unit) AS receita
FROM itens_pedido AS ip
JOIN produtos AS pr ON pr.id = ip.produto_id
JOIN categorias AS cat ON cat.id = pr.categoria_id
GROUP BY cat.id, cat.nome
ORDER BY receita DESC
LIMIT 1;
```

**Resultado:** Notebooks — **R$ 16.698,70**.
