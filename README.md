# Secure Items API (Lab 7)

FastAPI CRUD service for `items`, based on the Lab 4 requirements. The project includes a typed httpx client, isolated pytest storage, three security gates, and Kubernetes manifests.

## Requirements

- Python 3.12+
- Git
- Docker (for the Gitleaks Make target)
- Minikube or kind and kubectl (for the Kubernetes part)

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Windows activation: `.venv\\Scripts\\activate`.

## Run and test

```bash
uvicorn app.main:app --reload
pytest -q
```

OpenAPI: `http://127.0.0.1:8000/openapi.json`; Swagger UI: `http://127.0.0.1:8000/docs`; health: `http://127.0.0.1:8000/health`.

## API examples

Create:

```bash
curl -X POST http://127.0.0.1:8000/items \\
  -H 'Content-Type: application/json' \\
  -d '{"name":"Keyboard","description":"Mechanical keyboard","price":79.9}'
```

List: `curl 'http://127.0.0.1:8000/items?limit=10&offset=0'`

Get: `curl http://127.0.0.1:8000/items/1`

Search: `curl 'http://127.0.0.1:8000/items/search?q=key'`

Update and delete are available at `/items/{item_id}`. If `APP_API_TOKEN` is configured, POST/PUT/DELETE require the `X-API-Token` header. Set it through the environment; never commit a real token.

## Security gates

```bash
make sast
make sca
make secrets
make security
```

The GitHub Actions workflow runs Bandit, pip-audit, and Gitleaks as independent jobs. A non-zero result fails its job and therefore the workflow. Gitleaks scans the checked-out working tree in CI; this avoids treating the intentionally invalid demonstration token in the historical teaching commit as a still-active credential. Rotate any real credential immediately if it was ever committed.

## Docker and Kubernetes

Build the image:

```bash
docker build -t items-api:1.0.0 .
```

For Minikube, build into its image environment and apply the manifests:

```bash
minikube start
 eval "$(minikube docker-env)"
docker build -t items-api:1.0.0 .
kubectl apply -f k8s/
kubectl rollout status deployment/items-api
kubectl get pods,svc
kubectl port-forward service/items-api 8080:80
```

In another terminal:

```bash
curl http://127.0.0.1:8080/health
curl -X POST http://127.0.0.1:8080/items \\
  -H 'Content-Type: application/json' \\
  -H 'X-API-Token: replace-this-before-deploy' \\
  -d '{"name":"Keyboard","description":"Mechanical keyboard","price":79.9}'
```

Before a real deployment, replace the demonstration value in `k8s/secret.yaml` with a locally generated secret (do not commit the real value). For example, use `kubectl create secret generic items-api-secret --from-literal=APP_API_TOKEN="$APP_API_TOKEN" -o yaml --dry-run=client | kubectl apply -f -`, then omit `k8s/secret.yaml` from the apply command. The sample Deployment uses `emptyDir` for a simple local lab; use a PersistentVolumeClaim when database data must survive pod replacement.

## GitFlic

Create an empty GitFlic repository, then set its URL and push:

```bash
git remote add origin <GITFLIC_REPOSITORY_URL>
git push -u origin main
```

The local commit history documents the intentionally vulnerable state and its remediation. GitHub Actions is provided in `.github/workflows/security.yml` as requested; if GitFlic CI does not execute GitHub Actions workflows, run the equivalent `make security` gates locally or translate the commands into a GitFlic CI pipeline.
