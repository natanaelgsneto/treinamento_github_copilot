# Kubernetes deployment with kind

The manifests deploy the API, MongoDB with persistent storage, and the Mongo Express development UI in namespace `github-copilot`. Apply the resources in dependency order: namespace, database, then API.

## Prerequisites and image

Run from the `ms-cadastro-funcionario` directory with Docker Desktop and the `github-copilot` kind cluster available:

```powershell
kubectl config use-context kind-github-copilot
docker build -t ms-cadastro-funcionario:latest .
kind load docker-image ms-cadastro-funcionario:latest --name github-copilot
```

## Deploy in stages

### 1. Create the namespace

```powershell
kubectl apply -f k8s/namespace.yaml
kubectl get namespace github-copilot
```

### 2. Create MongoDB and wait until it is ready

```powershell
kubectl apply -f k8s/mongodb/service.yaml
kubectl apply -f k8s/mongodb/statefulset.yaml
kubectl rollout status statefulset/mongodb -n github-copilot --timeout=180s
kubectl get pods,svc,pvc -n github-copilot
```

The StatefulSet claims a 1 GiB persistent volume. The API is not applied until MongoDB reports ready.

### 3. Create the microservice

```powershell
kubectl apply -f k8s/app/configmap.yaml
kubectl apply -f k8s/app/deployment.yaml
kubectl apply -f k8s/app/service.yaml
kubectl rollout status deployment/ms-cadastro-funcionario -n github-copilot --timeout=180s
```

The API liveness and startup probes use `/api/v1/health/liveness`, which does not call external dependencies. Readiness uses `/api/v1/health/readiness` and removes the API from service endpoints if MongoDB is unavailable. MongoDB probes use a 10-second timeout to tolerate slower local kind storage.

### 4. Create the development UI

```powershell
kubectl apply -f k8s/mongo-express/deployment.yaml
kubectl apply -f k8s/mongo-express/service.yaml
kubectl rollout status deployment/mongo-express -n github-copilot --timeout=180s
```

### 5. Enable the scheduled start and shutdown

The root Kustomize configuration includes RBAC and two CronJobs. They scale **all** Deployments and StatefulSets in `github-copilot`, including the API and MongoDB:

- Shutdown daily at 19:00 UTC (`0 19 * * *`).
- Start on weekdays at 07:00 UTC (`0 7 * * 1-5`).

Apply and inspect the schedules:

```powershell
kubectl apply -k k8s
kubectl get cronjobs -n github-copilot
```

The CronJobs do not run immediately when applied. On shutdown, the MongoDB pod stops while its persistent volume remains attached to the StatefulSet claim.

To trigger the start CronJob immediately, create a one-off Job from its template:

```powershell
$job = "start-github-copilot-manual-$(Get-Date -Format 'yyyyMMddHHmmss')"
kubectl create job $job --from=cronjob/start-github-copilot-namespace -n github-copilot
kubectl wait --for=condition=complete "job/$job" -n github-copilot --timeout=180s
```

## Verify and access

```powershell
kubectl get pods,svc,pvc -n github-copilot
k9s --context kind-github-copilot -n github-copilot
```

The API and Mongo Express are `ClusterIP` services. Run each port-forward in a separate terminal:

```powershell
kubectl port-forward -n github-copilot svc/ms-cadastro-funcionario 8007:8007
kubectl port-forward -n github-copilot svc/mongo-express 8081:8081
```

Open `http://localhost:8007/docs` for the API documentation and `http://localhost:8081` for Mongo Express. If either local port is occupied, replace only the number on the left side (for example, `8008:8007` or `8082:8081`). Mongo Express has authentication disabled and is intended for local development only.

For a single-pass deployment, the root `k8s/kustomization.yaml` can still be applied with `kubectl apply -k k8s` after building and loading the image.
