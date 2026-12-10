# Resultado da execucao do Lab 4

## Ambiente preparado

- Python: 3.14.7
- Servidor MCP SQLite instalado e configurado
- Servidor MCP Fetch ajustado para compatibilidade com MCP 1.x
- Banco criado em `C:\Users\Natan\labs-mcp\lab4-workspace\loja.db`
- Dependencias Python validadas sem conflitos

## Estrutura encontrada

- categorias
- produtos
- clientes
- pedidos
- itens_pedido

## Resultados das consultas

- 5 produtos mais caros: Notebook Ultra Slim, Notebook Pro 15, Monitor Ultrawide 34, Notebook Básico 14 e Placa de Vídeo RTX 4060
- Mês com maior faturamento: novembro de 2024
- Faturamento do mês: R$ 7.897,70
- 3 maiores clientes: Diego Alves, Ana Costa e Elena Souza
- Produtos com estoque abaixo de 10: 6 produtos
- Total de pedidos: 15
- Faturamento total: R$ 32.452,50
- Ticket médio: R$ 2.163,50
- Produto mais vendido: Mouse Wireless Ergonômico
- Categoria com maior receita: Notebooks

## Insercao realizada

Foi adicionado uma unica vez o produto:

- Nome: Teclado Mecânico RGB
- Categoria: Periféricos
- Preço: R$ 349,90
- Estoque: 25

O produto foi confirmado no banco após a inserção.

## Validacao

O servidor `sqlite` foi iniciado com o arquivo correto e ambos os servidores MCP `fetch` e `sqlite` passaram na validação de linha de comando.
