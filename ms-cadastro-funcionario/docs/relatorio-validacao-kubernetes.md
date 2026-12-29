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

Na reconciliação posterior dos manifests, os eventos do cluster mostraram timeouts nas probes que estavam usando `/health` e no `mongosh`. A liveness e startup da API foram separadas da readiness, e os timeouts das probes do MongoDB foram ampliados para 10 segundos. Após o rollout, MongoDB e API ficaram `1/1 Running`, com contagem de reinícios zerada; os endpoints de liveness e readiness responderam `healthy`, com `database_ready: true`.

## Evidência

![Mongo Express mostrando o documento cadastrado na coleção funcionarios](../../print/validacao_kubernetes_mongo.png)

Arquivo da captura: [`print/validacao_kubernetes_mongo.png`](../../print/validacao_kubernetes_mongo.png).

## Observação

Esta configuração segue a documentação do projeto: FastAPI com MongoDB. PostgreSQL não faz parte dos serviços implantados neste exercício.
