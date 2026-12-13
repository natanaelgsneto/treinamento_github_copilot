# Task 3 - Persistência MongoDB

## Objetivo
Implementar conexão e repositório MongoDB assíncronos, respeitando o contrato definido no domínio.

## Principais Entregas
- Gerenciamento do ciclo de vida do cliente Motor.
- Mapeamento entre entidade `Funcionario` e documento MongoDB.
- Implementação das operações de persistência e consultas com filtros/paginação.
- Índice único para email e índices necessários às consultas previstas.

## Critério de Pronto
- O repositório concreto implementa integralmente a interface do domínio.
- Colisões de email e falhas conhecidas são traduzidas para exceções apropriadas.
- A conexão pode ser inicializada e encerrada explicitamente.
- Tipos e detalhes do MongoDB permanecem restritos à infraestrutura.

## Prompt de Execução
Implemente a camada de infraestrutura de dados com Motor e MongoDB. Crie componentes pequenos para conexão, conversão entidade-documento e repositório concreto que implemente o contrato de `Funcionario`. Implemente salvar, buscar por id e email, listar com filtros opcionais por `departamento` e `cargo` e paginação, atualizar sem alterar email/data de admissão e excluir respeitando o fluxo de domínio. Garanta unicidade de email com índice único no banco e crie apenas índices que apoiem consultas definidas no refinamento. Converta erros conhecidos, como chave duplicada e falha de conexão, em erros explícitos sem ocultar a causa original. Configure timeouts por settings, injete a coleção no repositório e use operações assíncronas. Não instancie clientes globais rígidos e não implemente testes.
