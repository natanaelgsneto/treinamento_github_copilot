# Relatório de Execução dos Testes Unitários

## Identificação da execução

- **Data:** 13/12/2026
- **Projeto:** `ms-cadastro-funcionario`
- **Comando:** `python -m pytest tests/unit/`
- **Ambiente:** Windows, Python 3.14.7
- **Escopo:** diretório `tests/unit/`

## Resultado

- **187 testes aprovados**
- **0 falhas**
- **0 erros de coleta**
- **270 avisos** — os detalhes foram suprimidos pela configuração `--disable-warnings` do pytest.
- **Cobertura total:** 49% (3.128 statements; 1.603 não cobertos)

## Destaques da cobertura

### Áreas com cobertura mais alta

- `app/presentation/schemas/funcionario_schemas.py`: 98%
- `app/presentation/schemas/health_schemas.py`: 98%
- `app/domain/entities/value_objects.py`: 94%
- `app/application/use_cases/criar_funcionario.py`: 93%
- `app/domain/entities/funcionario.py`: 85%
- `app/infrastructure/config/settings.py`: 83%
- `app/infrastructure/database/models.py`: 81%

### Principais lacunas observadas

- Os routers `app/presentation/api/v1/funcionarios.py` e `health.py` estão em 0%.
- As dependências da API e os middlewares de exceção e logging estão em 0%.
- `app/application/validators.py` e `app/config.py` estão em 0%.
- Conexão e inicialização de banco têm cobertura baixa: `connection.py` em 31% e `database_manager.py` em 34%.
- Entre os casos de uso, listagem está em 39%, busca em 48%, exclusão em 68% e atualização em 78%.

## Observações sobre o ambiente

A primeira tentativa não iniciou os testes porque faltavam dependências previstas nos manifestos do microserviço. Instalei `requirements/dev.txt` no interpretador Python global e então a execução foi concluída.

Durante a instalação, o pip reportou um conflito no ambiente global: `mcp-server-fetch` requer `httpx<0.28`, enquanto o microserviço declara `httpx==0.28.1`. Isso não impediu a execução da suíte. Para execuções futuras, recomenda-se usar um ambiente virtual próprio do microserviço.

Não iniciei Docker, Uvicorn nem uma conexão real com MongoDB.

## Conclusão

A suíte unitária executada passou integralmente. A cobertura total de 49% indica que há espaço para ampliar testes, especialmente nos routers, dependências e inicialização de infraestrutura. Esses percentuais são um diagnóstico da execução, não uma meta de cobertura definida.
