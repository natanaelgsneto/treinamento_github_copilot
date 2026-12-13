# Task 7 - Integração e Ciclo de Vida

## Objetivo
Compor a aplicação, gerenciar recursos no startup/shutdown e prover health check e logging operacional básico.

## Principais Entregas
- Factory ou composição central da aplicação FastAPI.
- Ciclo de vida assíncrono para abrir/fechar MongoDB e inicializar índices.
- Health check que informe corretamente a disponibilidade do banco.
- Tratamento centralizado de exceções e logging configurável.

## Critério de Pronto
- Inicialização e encerramento liberam recursos corretamente.
- A aplicação não indica estado saudável quando o MongoDB está indisponível.
- Routers e handlers estão registrados sem dependências circulares.
- Logs não expõem dados sensíveis.

## Prompt de Execução
Integre as camadas em uma aplicação FastAPI usando settings centralizados e uma factory que permita configurar dependências. Use lifespan para iniciar conexão MongoDB e índices e para fechar o cliente no shutdown; trate falhas de inicialização sem deixar recursos abertos. Registre os routers de funcionários e health check sob `/api/v1`, configure título, versão e documentação OpenAPI. O health check deve consultar a conectividade real com o banco e retornar estado/status coerentes. Configure logging no nível do serviço, sem registrar payloads sensíveis, e handlers para exceções de domínio conhecidas. Mantenha a composição fora das regras de negócio e evite singletons globais que impeçam substituição de dependências. Não implemente testes.
