# Relatório de execução — `test_use_cases.py`

**Data:** 2026-12-13
**Resultado:** aprovado

## Execução

Comando executado na pasta `ms-cadastro-funcionario`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\application\test_use_cases.py -v
```

Arquivo executado: [tests/application/test_use_cases.py](tests/application/test_use_cases.py)

## Casos executados

- `test_criar_funcionario_sucesso`
- `test_validacao_nome_invalido`
- `test_email_duplicado`
- `test_buscar_funcionario_sucesso`
- `test_funcionario_nao_encontrado`
- `test_validacao_id_invalido`

## Resultado

- **6 passaram**
- **0 falharam**
- **Duração:** 0,74 s
- **Avisos:** 17, não impediram a execução
- **Cobertura total reportada pelo pytest-cov:** 14%

O percentual de cobertura é global para o pacote `app` durante a execução somente deste arquivo; não representa a cobertura isolada dos casos de uso.
