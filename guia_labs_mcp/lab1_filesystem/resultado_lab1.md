# Resultado — Lab 1: Filesystem MCP

**Data:** 29/11/2026
**Workspace:** `C:\Users\Natan\labs-mcp\lab1-workspace`

## Preparação

- Verifiquei Node.js `v24.21.0`, npm `11.19.0` e npx `11.19.0`.
- Validei o JSON de `.vscode/mcp.json`; o servidor está configurado para acessar somente a pasta de trabalho do Lab 1.
- Com autorização, apaguei o conteúdo anterior da pasta de trabalho, mantendo a pasta e a configuração MCP.

## Exercícios executados

### 5.1 — Listar arquivos

Depois da limpeza, usei `list_directory` pelo MCP. A pasta estava vazia.

### 5.2 — Criar arquivo

Usei `write_file` para criar `produtos.txt` com:

- Café Aurora — R$ 18,90
- Fone Nebulosa — R$ 129,90
- Caneca Pixel — R$ 34,50
- Mochila Vento — R$ 189,00
- Luminária Lunar — R$ 76,90

### 5.3 — Ler o arquivo

Usei `read_text_file` para ler `produtos.txt` e conferir os valores. O produto mais caro é **Mochila Vento — R$ 189,00**.

### 5.4 — Criar estrutura

Usei `create_directory` para garantir estas pastas:

- `src/`
- `src/models/`
- `src/controllers/`
- `tests/`

Usei `write_file` para criar `README.md` com uma descrição do projeto e das pastas.

## Verificação final

A listagem confirmou `produtos.txt`, `README.md`, `src/` e `tests/` na raiz; `src/` contém `models/` e `controllers/`. Reli `produtos.txt` e `README.md` pelo MCP.

## Observação

O modo Agent foi visto selecionado no VS Code. Não consegui confirmar visualmente se `filesystem` aparece no seletor de ferramentas do Copilot Chat; as chamadas do servidor MCP, porém, responderam nesta conversa.
