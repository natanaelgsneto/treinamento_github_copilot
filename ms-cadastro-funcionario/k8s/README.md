# Kubernetes deployment with kind

The manifests deploy the API, MongoDB with persistent storage, and the Mongo Express development UI in namespace `github-copilot`.

## Build and deploy

Run these commands from the `ms-cadastro-funcionario` directory with Docker Desktop running:

```powershell
docker build -t ms-cadastro-funcionario:latest .
kind load docker-image ms-cadastro-funcionario:latest --name github-copilot
kubectl config use-context kind-github-copilot
kubectl apply -k k8s
kubectl get pods -n github-copilot
```

Wait until the API and MongoDB pods show `1/1` in the `READY` column.

## Access the services

Run each port-forward command in its own terminal:

```powershell
kubectl port-forward -n github-copilot svc/ms-cadastro-funcionario 8007:8007
kubectl port-forward -n github-copilot svc/mongo-express 8081:8081
```

Open `http://localhost:8007/docs` for the API documentation and `http://localhost:8081` for Mongo Express. Mongo Express has authentication disabled in the Compose configuration and is intended for local development only.
