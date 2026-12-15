#attachment:ms-cadastro-funcionario #attachment:historia.md Analise e corrija o projeto ms-cadastro-funcionario conforme os requisitos de `historia.md`.

**Problema identificado:** a API está persistindo os campos no MongoDB como strings, inclusive campos numéricos, como salário. Além disso, o salário informado no formulário de cadastro não está sendo persistido corretamente.

Tarefas:

1. Analise o `historia.md` e identifique todos os campos e seus tipos esperados.
2. Inspecione models, schemas, DTOs, endpoints, services e repositories.
3. Corrija a validação e conversão dos tipos de dados.
4. Garanta que salário seja persistido como Decimal128 no MongoDB, preservando casas decimais.
5. Garanta que datas sejam armazenadas como BSON Date, números como tipos numéricos e campos booleanos como Boolean.
6. Corrija o recebimento e a persistência de todos os campos informados no formulário.
7. Verifique os registros já existentes e prepare uma migração segura, sem perda de dados.
8. Atualize os testes automatizados para validar os tipos BSON e os valores persistidos.
9. Execute os testes e apresente os resultados.
**Restrições:**

- Não remova funcionalidades existentes.
- Não apague registros do MongoDB.
- Não faça commit nem push.
- Não considere a tarefa concluída sem testar a persistência real.
- Apresente os arquivos alterados e explique cada correção.
Primeiro faça o diagnóstico e apresente o plano. Depois implemente as correções.