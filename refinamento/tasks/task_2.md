# Task 2 - Domínio de Funcionários

## Objetivo
Definir a entidade central, suas regras de negócio, exceções e contrato abstrato de persistência.

## Principais Entregas
- Entidade `Funcionario` com os campos descritos na história.
- Validações de domínio e regras para atualização e exclusão.
- Exceções específicas para dados inválidos, duplicidade e recurso inexistente.
- Interface assíncrona de repositório sem dependência do MongoDB.

## Critério de Pronto
- Regras de negócio estão isoladas de HTTP, Pydantic e persistência.
- Email e data de admissão são imutáveis após o cadastro.
- Um funcionário marcado como ativo em projetos não pode ser excluído.
- O contrato do repositório cobre as operações necessárias à aplicação.

## Prompt de Execução
Implemente a camada de domínio do `ms-cadastro-funcionario`, seguindo `historia.md` e `refinamento.md`. Modele `Funcionario` com `nome_completo`, `email`, `cargo` e `data_admissao` obrigatórios, `telefone` e `departamento` opcionais, estado `ativo` e timestamps necessários. Centralize validações próprias do domínio e operações de atualização controlada; não coloque verificações que dependam de banco dentro da entidade. Defina exceções claras para funcionário não encontrado, email duplicado, dados inválidos e exclusão impedida por atividade em projetos. Defina uma interface assíncrona de repositório para salvar, buscar, listar com filtros, atualizar e excluir. Use type hints, nomes Python idiomáticos e dependências somente da biblioteca padrão. Não implemente testes nem importe FastAPI, Motor ou tipos MongoDB no domínio.
