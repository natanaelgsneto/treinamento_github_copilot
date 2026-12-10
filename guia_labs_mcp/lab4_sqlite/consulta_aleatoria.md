# Consulta aleatória — Lab 4 SQLite

Consulta executada em modo somente leitura no banco `loja.db`. Como usa `ORDER BY RANDOM()`, os resultados podem variar a cada execução.

```sql
SELECT
    p.id AS pedido_id,
    p.data_pedido,
    p.status,
    c.nome AS cliente,
    c.cidade,
    pr.nome AS produto,
    cat.nome AS categoria,
    ip.quantidade,
    ip.preco_unit,
    ip.quantidade * ip.preco_unit AS subtotal
FROM pedidos AS p
JOIN clientes AS c ON c.id = p.cliente_id
JOIN itens_pedido AS ip ON ip.pedido_id = p.id
JOIN produtos AS pr ON pr.id = ip.produto_id
JOIN categorias AS cat ON cat.id = pr.categoria_id
ORDER BY RANDOM()
LIMIT 10;
```

## Amostra retornada

| Pedido | Data | Status | Cliente | Cidade | Produto | Categoria | Qtd. | Preço unit. | Subtotal |
|---:|---|---|---|---|---|---|---:|---:|---:|
| 9 | 2025-01-08 | concluido | Carla Mendes | Belo Horizonte | Mouse Wireless Ergonômico | Periféricos | 2 | R$ 189,90 | R$ 379,80 |
| 11 | 2025-01-20 | concluido | Henrique Rocha | Recife | Teclado Compacto USB | Periféricos | 1 | R$ 99,90 | R$ 99,90 |
| 10 | 2025-01-14 | concluido | Gabriela Nunes | Salvador | Notebook Básico 14" | Notebooks | 1 | R$ 2.199,90 | R$ 2.199,90 |
| 5 | 2024-11-22 | concluido | Diego Alves | Curitiba | Notebook Ultra Slim | Notebooks | 1 | R$ 5.899,00 | R$ 5.899,00 |
| 7 | 2024-12-10 | concluido | Bruno Ferreira | Rio de Janeiro | Monitor 27" QHD | Monitores | 1 | R$ 1.599,00 | R$ 1.599,00 |
| 2 | 2024-10-12 | concluido | Bruno Ferreira | Rio de Janeiro | Memória RAM 16GB DDR5 | Componentes | 2 | R$ 389,90 | R$ 779,80 |
| 13 | 2025-02-17 | concluido | Diego Alves | Curitiba | Memória RAM 16GB DDR5 | Componentes | 2 | R$ 389,90 | R$ 779,80 |
| 1 | 2024-10-05 | concluido | Ana Costa | São Paulo | Mouse Wireless Ergonômico | Periféricos | 1 | R$ 189,90 | R$ 189,90 |
| 13 | 2025-02-17 | concluido | Diego Alves | Curitiba | Processador i7-13ª Gen | Componentes | 1 | R$ 1.799,90 | R$ 1.799,90 |
| 3 | 2024-11-03 | concluido | Carla Mendes | Belo Horizonte | Monitor 24" FHD | Monitores | 1 | R$ 899,00 | R$ 899,00 |
