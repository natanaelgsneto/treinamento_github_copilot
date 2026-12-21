# Estado da análise SonarQube

Atualizado em 2026-12-21.

## Análise mais recente

- O scanner concluiu com sucesso no SonarQube local para `ms-cadastro-funcionario`.
- A exportação `sonar-issues.json` contém 112 achados, todos com status `CLOSED`: 22 críticos, 66 maiores, 10 menores e 14 informativos.
- `RELATORIO_SONAR.html` apresenta os achados exportados da análise.
- `coverage.xml` contém 3.074 statements, dos quais 2.146 cobertos (69,8%). `RELATORIO_COBERTURA.html` resume os dados por arquivo.
- A exportação Cobertura XML não inclui contagem de linhas excluídas; por isso, o relatório mostra `N/D` nessa coluna.

## Segurança

- Nenhum token ou senha está armazenado neste arquivo ou no projeto.
- Tokens do SonarQube devem ser informados por variável de ambiente e nunca enviados em mensagens ou gravados nos arquivos do repositório.
