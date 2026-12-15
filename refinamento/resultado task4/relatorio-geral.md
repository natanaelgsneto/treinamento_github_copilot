# Relatório geral — Task 4

**Etapa:** Casos de uso da aplicação
**Status:** Implementada
**Especificação:** [task_4.md](../tasks/task_4.md)

## Entregas identificadas

- DTOs de entrada e saída independentes do protocolo HTTP em [requests.py](../../ms-cadastro-funcionario/app/application/dto/requests.py) e [responses.py](../../ms-cadastro-funcionario/app/application/dto/responses.py).
- Casos de uso para criar, buscar, listar, atualizar e excluir funcionários em [use_cases/](../../ms-cadastro-funcionario/app/application/use_cases/).
- Injeção do contrato abstrato de repositório nos casos de uso.
- Criação verifica email duplicado antes de persistir; atualização preserva campos omitidos e rejeita alteração de email/data de admissão.
- Exclusão consulta o funcionário e aplica a regra de bloqueio quando está ativo em projetos.
- Serviço de aplicação para coordenar operações em [funcionario_service.py](../../ms-cadastro-funcionario/app/application/services/funcionario_service.py).

## Validação

- A suíte unitária geral passou: **187 testes**, cobertura total reportada de **50%**.
- O resultado é agregado; não representa uma medição isolada da camada de aplicação.

## Observação

Os erros de negócio são traduzidos para exceções da aplicação e propagados, sem transformar falhas inesperadas em respostas de sucesso.
