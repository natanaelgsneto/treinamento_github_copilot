# Task 8 - Containerização

## Objetivo
Preparar imagem e ambiente Docker Compose para executar a API e o MongoDB de forma reproduzível.

## Principais Entregas
- Dockerfile enxuto para a aplicação Python.
- Docker Compose com aplicação, MongoDB, rede e volume persistente.
- Health check e ordem de inicialização coerentes.
- Configuração por variáveis de ambiente sem credenciais versionadas.

## Critério de Pronto
- API e banco podem ser iniciados pelo Docker Compose.
- Dados do MongoDB persistem em volume nomeado.
- A imagem não executa como root quando tecnicamente viável.
- Configurações de ambiente não contêm segredos fixos.

## Prompt de Execução
Containerize o `ms-cadastro-funcionario` com Docker e Docker Compose. Construa uma imagem Python pequena, instale somente dependências necessárias em runtime e execute Uvicorn com host/porta configuráveis. Use usuário não privilegiado quando viável. Defina serviços separados para aplicação e MongoDB, comunicação por rede interna, volume nomeado para dados e health checks; configure a dependência da aplicação com o estado saudável do banco, sem depender de pausas fixas. Passe configurações por ambiente e mantenha `.env.example` sem segredos reais. Separe ajustes de desenvolvimento dos de execução padrão apenas se necessário, sem duplicação. Não inclua scripts ou infraestrutura de testes.
