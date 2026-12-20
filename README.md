# ✅ Task Manager — Full DevOps Project

**Student:** Miraye Aziz (SP23-BSE-059) · **University:** COMSATS University Islamabad, Wah Campus
**Lab Instructor:** Mr. Ikram-ul-Haq · **Theory Instructor:** Mr. Muhammad Ibrahim

A 3-tier web application (**Nginx frontend → Node.js/Express API → PostgreSQL**) wrapped in a complete,
automated DevOps setup: Git/GitHub, Docker, Kubernetes, Terraform, Ansible, GitHub Actions, Jenkins,
Playwright/Selenium/Pylenium, Prometheus/Grafana/Loki and SonarQube/Trivy (+ extra DevSecOps tools).

![CI/CD](https://github.com/mirayaziz/devops-task-manager/actions/workflows/ci-cd.yml/badge.svg)

---

## 1. Architecture

```mermaid
flowchart LR
  Dev[Developer] -->|git push / PR| GH[(GitHub)]
  GH --> GHA[GitHub Actions]
  GH --> JK[Jenkins]
  subgraph Pipeline["CI/CD pipeline (stops on failure)"]
    direction LR
    A[Checkout] --> B[Gitleaks + Unit tests + npm audit + Hadolint + Trivy config + Checkov]
    B --> C[SonarQube + Quality Gate] --> D[Build images] --> E[Trivy image scan]
    E --> F[Playwright + Selenium + Pylenium] --> G[Push to Docker Hub] --> H[Deploy]
  end
  GHA --> A
  JK --> A
  H --> K8s[Kubernetes: kind / Minikube]
  H --> STG[Docker staging]
  TF[Terraform] -->|VPC, subnets, SG, EC2| AWS[AWS EC2]
  TF -->|inventory| AN[Ansible] -->|Docker + app| AWS
  subgraph Monitoring["Monitoring stack (separate)"]
    PR[Prometheus] --> GF[Grafana]
    LK[Loki + Promtail] --> GF
    PR --> AM[Alertmanager]
  end
  PR -.scrape /metrics.-> APP
  subgraph APP["3-tier app"]
    FE[Nginx frontend] --> BE[Node.js API] --> DB[(PostgreSQL)]
  end
```

## 2. Tools used

| Area | Tool | Why |
|---|---|---|
| Version control | Git, GitHub | Branches (`main`, `dev`, `feature/*`), pull requests, code review |
| Frontend | HTML/CSS/JS + Nginx (unprivileged) | Simple, tiny image, also reverse-proxies `/api` |
| Backend | Node.js + Express | REST API, `/health`, `/metrics` (Prometheus), JSON logs (pino) |
| Database | PostgreSQL 16 | Reliable relational DB with persistent volume |
| Containers | Docker, Docker Compose, Docker Hub | Multi-stage builds, non-root users, one command to run all tiers |
| Orchestration | Kubernetes (Minikube locally, kind in CI) | Deployments, Services, ConfigMap, Secret, PV/PVC, probes, HPA |
| IaC | Terraform | VPC, 2 subnets, IGW, route table, security group, key pair, EC2, outputs |
| Config mgmt | Ansible (roles + Vault) | Installs packages, users, firewall, Docker, deploys app — nothing by hand |
| CI/CD | GitHub Actions + Jenkins (JCasC) | Same stages in both; triggered on every push / PR |
| Testing | Playwright, Selenium, Pylenium, node:test | UI tests for signup, login, add, view, delete; unit tests |
| Monitoring | Prometheus, Grafana, Alertmanager, node-exporter, cAdvisor | CPU, memory, requests, response time, container health, alerts |
| Logging | Loki + Promtail | Centralised logs inside Grafana (lighter than ELK) |
| DevSecOps | SonarQube, Trivy, Gitleaks, npm audit, Hadolint, Checkov, ansible-lint | Code, dependencies, secrets, images, Dockerfiles, IaC |

## 3. Repository structure

```
app/backend        Express API + Dockerfile + unit tests
app/frontend       Static site + nginx.conf + Dockerfile
docker-compose.yml             3-tier app
docker-compose.monitoring.yml  Prometheus, Grafana, Alertmanager, Loki, exporters
docker-compose.jenkins.yml     Jenkins + SonarQube
k8s/               Namespace, ConfigMap, Secret (example), Postgres + PV/PVC, backend, frontend, HPA
terraform/         AWS infrastructure (generates ansible/inventory/hosts.ini)
ansible/           Roles: common, docker, app, node_exporter + Vault secrets
.github/workflows/ GitHub Actions pipeline
Jenkinsfile        Jenkins pipeline
jenkins/           Jenkins image + plugins + Configuration as Code
tests/             playwright/, selenium/, pylenium/
monitoring/        Prometheus config + alert rules, Grafana dashboard, Loki/Promtail
scripts/           Helper scripts (k8s deploy, CI start, Ansible setup)
docs/              Architecture, viva cheat sheet, screenshots
```

## 4. Run it locally

```powershell
cp .env.example .env            # then put your own random values in .env
docker compose up -d --build    # frontend: http://localhost:8080
docker compose ps
```

### Monitoring (separate stack)
```powershell
docker compose -f docker-compose.monitoring.yml --env-file .env up -d
# Prometheus http://localhost:9090 · Grafana http://localhost:3001 (admin / GRAFANA_ADMIN_PASSWORD) · Alertmanager http://localhost:9093
```

### Kubernetes (Minikube)
```powershell
.\scripts\k8s-deploy.ps1
kubectl -n taskmanager get pods,svc,pv,pvc
kubectl -n taskmanager scale deploy/backend --replicas=4                 # scaling
kubectl -n taskmanager delete pod -l app=backend --wait=false; kubectl -n taskmanager get pods -w   # self-healing
minikube service frontend -n taskmanager
```

### Jenkins + SonarQube
```powershell
.\scripts\start-ci.ps1          # Jenkins http://localhost:8090 · SonarQube http://localhost:9000
```

### Terraform + Ansible (AWS)
```powershell
cd terraform
cp terraform.tfvars.example terraform.tfvars   # set my_ip_cidr
terraform init; terraform plan; terraform apply  # writes ../ansible/inventory/hosts.ini
# then in WSL:
bash scripts/ansible-setup.sh
cd ansible && ANSIBLE_CONFIG=./ansible.cfg ANSIBLE_VAULT_PASSWORD_FILE=~/.taskmanager_vault_pass ansible-playbook playbooks/site.yml
terraform destroy                                # always destroy after the demo
```

### Tests
```powershell
cd tests/playwright; npm ci; npx playwright test
pip install -r tests/selenium/requirements.txt; pytest tests/selenium -v
cd tests/pylenium; pytest -v
```

## 5. CI/CD pipeline stages

| # | Stage | Tool | Fails the build when |
|---|---|---|---|
| 1 | Checkout | actions/checkout, Jenkins SCM | — |
| 2 | Secret scan | Gitleaks | a secret is committed |
| 3 | Unit tests | node:test | any test fails |
| 4 | Dependency scan | npm audit | critical vulnerable package |
| 5 | Dockerfile lint | Hadolint | error-level issue |
| 6 | IaC scan | Trivy config, Checkov | CRITICAL misconfiguration (Trivy) |
| 7 | Code quality | SonarQube | Quality Gate fails |
| 8 | Build | Docker | build error |
| 9 | Image scan | Trivy | CRITICAL CVE (fixable) |
| 10 | UI tests | Playwright, Selenium, (Pylenium) | any UI test fails |
| 11 | Push | Docker Hub | — (only on `main` / `dev`) |
| 12 | Deploy | kind Kubernetes (Actions), Docker staging (Jenkins) | rollout or smoke test fails |

## 6. Security measures
- **Code:** SonarQube quality gate, Gitleaks secret scanning, npm audit, input validation, bcrypt password hashing, JWT, Helmet headers, parameterised SQL.
- **Containers:** multi-stage builds, non-root users (`node`, nginx `101`), read-only filesystem, `no-new-privileges`, resource limits, Trivy scan, Hadolint.
- **Kubernetes:** Secrets (created at deploy time, not in Git), `runAsNonRoot`, `readOnlyRootFilesystem`, `drop: ALL` capabilities, seccomp, resource limits, probes, Pod Security labels.
- **Cloud/IaC:** SSH only from my IP, IMDSv2 required, encrypted EBS, generated SSH key not committed, Checkov + Trivy config scans.
- **Ansible:** Vault-encrypted secrets, UFW firewall, SSH password login disabled, fail2ban, unattended upgrades.
- **Pipeline:** GitHub Secrets / Jenkins credentials, `.gitignore` for secrets, branch protection on `main`, least-privilege workflow permissions.

## 7. API

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/signup` | – | Create account, returns JWT |
| POST | `/api/auth/login` | – | Login, returns JWT |
| GET | `/api/tasks` | JWT | List my tasks |
| POST | `/api/tasks` | JWT | Add a task |
| DELETE | `/api/tasks/:id` | JWT | Delete a task |
| GET | `/health` | – | Liveness / readiness (checks DB) |
| GET | `/metrics` | – | Prometheus metrics |
