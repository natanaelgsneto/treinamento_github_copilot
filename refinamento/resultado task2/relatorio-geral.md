# Relatório geral — Task 2

**Etapa:** Domínio de funcionários
**Status:** Implementada
**Especificação:** [task_2.md](../tasks/task_2.md)

## Entregas identificadas

- Entidade `Funcionario` com identidade, dados do funcionário, timestamps e operações de atualização controlada em [funcionario.py](../../ms-cadastro-funcionario/app/domain/entities/funcionario.py).
- Objetos de valor para email, cargo e telefone em [value_objects.py](../../ms-cadastro-funcionario/app/domain/entities/value_objects.py).
- Validações de domínio e exceções explícitas para dados inválidos, duplicidade, ausência e exclusão impedida.
- Contrato assíncrono de persistência sem dependência do MongoDB em [funcionario_repository.py](../../ms-cadastro-funcionario/app/domain/repositories/funcionario_repository.py).
- Regras de negócio: email e data de admissão são imutáveis; funcionário ativo em projetos não pode ser excluído.

## Validação

- O histórico da etapa registra aprovação dos testes de domínio e verificações diretas das regras de imutabilidade e exclusão.
- A suíte geral atual passou: **187 testes**, cobertura total reportada de **50%**. O resultado é agregado, não uma cobertura isolada do domínio.

## Observação

Campos adicionais, como salário, também aparecem no modelo atual. A regra de exclusão usa o campo booleano `ativo`, conforme a história do projeto.
