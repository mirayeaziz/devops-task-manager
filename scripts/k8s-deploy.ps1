# Deploys the app to Minikube. Run from the repo root:  .\scripts\k8s-deploy.ps1
$ErrorActionPreference = 'Stop'

# 1. Start Minikube (small footprint for a 16 GB laptop)
minikube status *> $null
if ($LASTEXITCODE -ne 0) { minikube start --driver=docker --cpus=2 --memory=3072 }
minikube addons enable metrics-server | Out-Null

# 2. Load the locally built images into Minikube (no registry needed for local testing)
minikube image load mirayeaziz/taskmanager-backend:latest
minikube image load mirayeaziz/taskmanager-frontend:latest

# 3. Namespace + config
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml

# 4. Secret created from the local .env (never stored in Git)
$envs = @{}; Get-Content .env | Where-Object { $_ -match '^\s*([^#=]+)=(.*)$' } | ForEach-Object { $envs[$Matches[1].Trim()] = $Matches[2].Trim() }
kubectl -n taskmanager create secret generic taskmanager-secret `
  --from-literal=DB_PASSWORD=$($envs.DB_PASSWORD) --from-literal=JWT_SECRET=$($envs.JWT_SECRET) `
  --dry-run=client -o yaml | kubectl apply -f -

# 5. Database, backend, frontend, autoscaler
kubectl apply -f k8s/02-postgres.yaml -f k8s/03-backend.yaml -f k8s/04-frontend.yaml -f k8s/05-hpa.yaml
kubectl -n taskmanager rollout status deploy/postgres --timeout=180s
kubectl -n taskmanager rollout status deploy/backend --timeout=180s
kubectl -n taskmanager rollout status deploy/frontend --timeout=180s

kubectl -n taskmanager get pods,svc,pvc -o wide
Write-Host "`nOpen the app with:  minikube service frontend -n taskmanager" -ForegroundColor Green
