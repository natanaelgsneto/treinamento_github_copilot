# Task 4 - Casos de Uso da Aplicação

## Objetivo
Orquestrar as operações de cadastro por casos de uso independentes do protocolo HTTP e do MongoDB.

## Principais Entregas
- DTOs de entrada e saída para as operações da aplicação.
- Casos de uso para criar, buscar, listar, atualizar e excluir funcionários.
- Verificação de email duplicado usando o contrato do repositório.
- Coordenação das regras de domínio sem duplicar validações.

## Critério de Pronto
- Cada caso de uso tem responsabilidade única e dependências injetadas no construtor.
- Nenhum caso de uso importa FastAPI, Pydantic ou Motor.
- Campos não informados são preservados na atualização.
- Erros de negócio são propagados de forma explícita.

## Prompt de Execução
Implemente a camada de aplicação com DTOs e casos de uso para criar, buscar por id, listar, atualizar e excluir funcionários. Use apenas as abstrações do domínio; receba o repositório por injeção no construtor. Na criação, consulte a existência do email antes de salvar e trate a duplicidade; na atualização, preserve campos omitidos e rejeite alterações de email ou data de admissão; na exclusão, aplique a regra de funcionário ativo em projetos. Suporte filtros por departamento/cargo e parâmetros de paginação, mantendo os DTOs independentes do formato HTTP. Evite uma classe coordenadora genérica se não houver necessidade, não replique validações já cobertas pelo domínio e não capture exceções de forma ampla ou silenciosa. Use type hints e nomes em `snake_case`. Não crie scripts de validação nem testes.
