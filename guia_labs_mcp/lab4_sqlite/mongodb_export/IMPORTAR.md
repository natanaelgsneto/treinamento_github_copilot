# Importar os dados no MongoDB

Este diretório contém uma exportação das cinco tabelas de negócio do banco SQLite
do Lab 4, em JSONL (um documento JSON por linha), pronta para `mongoimport`.

| Coleção | Documentos |
|---|---:|
| `categorias` | 5 |
| `produtos` | 17 |
| `clientes` | 8 |
| `pedidos` | 15 |
| `itens_pedido` | 26 |

As chaves primárias SQLite foram preservadas como `_id` numérico. Os campos
`categoria_id`, `cliente_id`, `pedido_id` e `produto_id` mantêm os vínculos
originais como IDs numéricos. Datas estão em strings no formato ISO `YYYY-MM-DD`.
`sqlite_sequence` foi omitida por ser uma tabela interna de controle do SQLite.

Com o MongoDB Database Tools instalado, execute no PowerShell a partir desta
pasta (substitua a URI se o MongoDB não estiver local):

```powershell
$uri = "mongodb://localhost:27017/loja"

mongoimport --uri $uri --collection categorias --file categorias.jsonl --mode upsert --upsertFields _id
mongoimport --uri $uri --collection produtos --file produtos.jsonl --mode upsert --upsertFields _id
mongoimport --uri $uri --collection clientes --file clientes.jsonl --mode upsert --upsertFields _id
mongoimport --uri $uri --collection pedidos --file pedidos.jsonl --mode upsert --upsertFields _id
mongoimport --uri $uri --collection itens_pedido --file itens_pedido.jsonl --mode upsert --upsertFields _id
```

O modo `upsert` insere documentos novos e atualiza os que já tiverem o mesmo
`_id`, sem apagar os outros documentos da coleção.
