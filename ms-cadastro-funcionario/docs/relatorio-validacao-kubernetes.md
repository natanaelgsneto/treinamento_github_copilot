# Relatório de validação — Kubernetes

## Objetivo

Registrar a execução local do microserviço de cadastro de funcionários no Kubernetes e verificar a gravação de um funcionário no MongoDB.

## Ambiente

- Cluster local: `kind-github-copilot`
- Namespace: `github-copilot`
- Aplicação: FastAPI
- Banco de dados: MongoDB
- Interface de administração: Mongo Express
- Visualização do cluster: k9s

## Procedimento realizado

1. Os pods da API, MongoDB e Mongo Express foram acompanhados no k9s. Os três estavam com status `Running` e prontos (`1/1`).
2. Como as portas locais padrão já estavam ocupadas, foram usados encaminhamentos alternativos:

   ```powershell
   kubectl port-forward -n github-copilot svc/ms-cadastro-funcionario 8008:8007
   kubectl port-forward -n github-copilot svc/mongo-express 8082:8081
   ```

3. A documentação interativa da API foi acessada em `http://localhost:8008/docs`.
4. Um funcionário foi cadastrado pela API.
5. A coleção `funcionarios` no banco `funcionarios_db` foi conferida pelo Mongo Express em `http://localhost:8082/db/funcionarios_db/funcionarios`.

## Resultado

O documento cadastrado apareceu na coleção `funcionarios`, confirmando o fluxo entre a API e o MongoDB no cluster Kubernetes.

Na execução final, os rollouts do MongoDB, da API e do Mongo Express concluíram com sucesso. Os três pods ficaram `1/1 Running`; o PVC `data-mongodb-0` permaneceu `Bound` com 1 GiB. A probe `/api/v1/health/readiness` retornou `healthy`, com `database_ready: true`, e o Mongo Express confirmou um documento na coleção.

## Resultado observado no k9s

Captura conferida no contexto `kind-github-copilot`, namespace `github-copilot`:

![Tela do k9s mostrando os pods do namespace github-copilot](../../print/k9s-pods.png)

| Pod | Ready | Status | Reinícios |
| --- | ---: | --- | ---: |
| `mongo-express-f9449569c-zqklp` | `1/1` | `Running` | 5 |
| `mongodb-0` | `1/1` | `Running` | 0 |
| `ms-cadastro-funcionario-6857bcbc99-2fcfj` | `1/1` | `Running` | 0 |

O k9s confirmou os três pods prontos. O Mongo Express mostra cinco reinícios anteriores, mas está `Running` no momento da captura.

## Resultado observado no Headlamp

![Visão geral do cluster kind-github-copilot no Headlamp](../../print/Headlamp.png)

A captura do Headlamp mostra o cluster `kind-github-copilot` selecionado, com `13 / 13` pods solicitados e o nó em estado `1 / 1 Ready`. A aba inferior identifica o namespace `github-copilot` e o pod selecionado da API `ms-cadastro-funcionario`.

Esses indicadores confirmam que o cluster está acessível pelo Headlamp e que o nó está pronto. O cartão `12 / 12 Requested` indica alocação das solicitações de pods; a condição de execução da API foi confirmada separadamente no k9s e pela probe de readiness.

## CronJobs

Foram aplicados o RBAC e os CronJobs de escala do namespace. Eles estão configurados para desligar todos os Deployments e StatefulSets diariamente às 19:00 UTC e ligá-los de segunda a sexta às 07:00 UTC. Na verificação após a aplicação, ambos estavam ativos (`SUSPEND=False`, `ACTIVE=0`) e ainda sem execução (`LAST SCHEDULE=<none>`); a aplicação apenas registra os horários, e a primeira execução ocorre no próximo horário agendado. Os pods da API, MongoDB e Mongo Express continuaram `1/1 Running` após o registro dos CronJobs.

Depois, foi criado e executado manualmente um Job a partir do template `start-github-copilot-namespace`. O Job concluiu com sucesso e escalou os Deployments e StatefulSets para uma réplica. Na verificação final, Mongo Express, MongoDB e API estavam `1/1 Running`. O CronJob de desligamento não foi disparado.

Na reconciliação posterior dos manifests, os eventos do cluster mostraram timeouts nas probes que estavam usando `/health` e no `mongosh`. A liveness e startup da API foram separadas da readiness, e os timeouts das probes do MongoDB foram ampliados para 10 segundos. Após o rollout, MongoDB e API ficaram `1/1 Running`, com contagem de reinícios zerada; os endpoints de liveness e readiness responderam `healthy`, com `database_ready: true`.

## Evidência

![Mongo Express mostrando o documento cadastrado na coleção funcionarios](../../print/validacao_kubernetes_mongo.png)

Arquivo da captura: [`print/validacao_kubernetes_mongo.png`](../../print/validacao_kubernetes_mongo.png).

## Observação

Esta configuração segue a documentação do projeto: FastAPI com MongoDB. PostgreSQL não faz parte dos serviços implantados neste exercício.
