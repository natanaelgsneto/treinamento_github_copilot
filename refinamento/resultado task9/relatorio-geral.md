# Task 9 - Preparação para Testabilidade

**Data da revisão:** 2026-12-20
**Status:** concluída
**Especificação:** [task_9.md](../tasks/task_9.md)

## Revisão da arquitetura

### Injeção de repositório

Os casos de uso e o serviço de aplicação recebem `AbstractFuncionarioRepository` pelo construtor. A implementação concreta pode ser substituída sem alterar as regras de aplicação. O contrato está em `ms-cadastro-funcionario/app/domain/repositories/funcionario_repository.py`.

### Dependências dos endpoints

Os endpoints recebem controllers através das dependências FastAPI. A composição segue esta cadeia:

```text
router -> controller -> coordinator -> application service -> use case -> repository contract
```

O provider `get_funcionario_repository` usa `app.state.repository_factory` quando fornecida; caso contrário, cria o repositório MongoDB na camada de apresentação/infraestrutura.

### Factory da aplicação e recursos externos

`create_app` em `ms-cadastro-funcionario/app/main.py` aceita settings alternativos, `mongo_factory` e `repository_factory`. A infraestrutura padrão e a conexão MongoDB são configuradas fora das camadas de domínio e aplicação.

### Isolamento de domínio e aplicação

A busca no domínio e na aplicação não encontrou imports de FastAPI, Motor, MongoDB, BSON ou infraestrutura. Os casos de uso dependem do contrato do repositório; detalhes de persistência permanecem na implementação concreta.

## Ajuste realizado nesta execução

Foi removido o import não utilizado de `MongoDBConnection` em `app/presentation/api/dependencies/dependencies.py`. O provider já acessa a infraestrutura pelo estado da aplicação, então esse import não era necessário.

## Critérios e limites

- Os casos de uso aceitam repositório alternativo pelo contrato abstrato.
- A factory aceita settings e factories alternativas para infraestrutura e repositório.
- As dependências FastAPI compõem controllers e casos de uso sem exigir alterações neles.
- Nenhum teste, fixture, mock, dado de teste ou script de validação foi criado.

## Execução solicitada dos testes existentes

Foi tentado executar a suíte existente com:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

A execução foi bloqueada antes de iniciar o pytest. O launcher da virtualenv aponta para `C:\Users\Natan\AppData\Local\Python\pythoncore-3.14-64\python.exe`, e o ambiente retornou `Access is denied`. Não há `python`, `python3` ou `py` acessível no PATH deste ambiente. Portanto, nenhum teste chegou a ser coletado ou executado.

## Consulta MongoDB solicitada

Na captura do MongoDB Compass enviada pelo usuário, a coleção `loja.clientes` mostra o documento abaixo. Os quatro campos solicitados coincidem:

```javascript
{
  _id: NumberInt(1),
  nome: "Ana Costa",
  email: "ana.costa@email.com",
  cidade: "São Paulo"
}
```

Esta confirmação foi feita visualmente pela captura. A instância Mongo Express acessível durante esta execução lista `funcionarios_db`, mas não `loja`, portanto não foi possível repetir a consulta diretamente contra `loja.clientes` neste ambiente.
