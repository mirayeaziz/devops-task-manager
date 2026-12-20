# Architecture

## Application (3 tiers)

| Tier | Technology | Container | Port |
|---|---|---|---|
| Presentation | HTML/CSS/JS served by Nginx (unprivileged) | taskmanager-frontend | 8080 |
| Application | Node.js 22 + Express REST API | taskmanager-backend | 3000 |
| Data | PostgreSQL 16 with persistent volume | postgres | 5432 |

Nginx serves the static files and forwards every `/api/*` request to the backend.
The backend is the only tier that can talk to the database (separate Docker network in Compose,
ClusterIP service in Kubernetes).

## End-to-end flow

1. Developer works on a `feature/*` branch and opens a pull request into `dev`, then `dev` into `main`.
2. GitHub Actions (and Jenkins, which polls GitHub) start the pipeline.
3. Code checks: Gitleaks, unit tests, npm audit, Hadolint, Trivy config, Checkov, ansible-lint, SonarQube quality gate.
4. Docker images are built and scanned by Trivy. A CRITICAL vulnerability stops the pipeline.
5. The 3-tier app is started and Playwright, Selenium and Pylenium run UI tests. A failed test stops the pipeline.
6. Images are pushed to Docker Hub (tag = commit SHA and `latest`).
7. The app is deployed to Kubernetes (kind cluster in GitHub Actions, Minikube locally) and smoke tested.
8. For the cloud, Terraform creates the VPC, subnets, security group, key pair and EC2 server and writes the
   Ansible inventory. Ansible installs Docker and deploys the same images.
9. Prometheus, Grafana, Alertmanager and Loki run as a separate stack and keep monitoring even if the pipeline fails.

## Diagram

```mermaid
flowchart TB
  subgraph Dev["Developer"]
    F[feature/* branch] -->|PR + review| D[dev] -->|PR + review| M[main]
  end
  M --> GHA[GitHub Actions]
  M --> JK[Jenkins]
  GHA & JK --> S1[Secret, dependency, Dockerfile, IaC scans]
  S1 --> S2[SonarQube quality gate]
  S2 --> S3[Docker build]
  S3 --> S4[Trivy image scan]
  S4 --> S5[Playwright / Selenium / Pylenium]
  S5 --> S6[Push to Docker Hub]
  S6 --> K8S[Kubernetes deploy]
  S6 --> EC2[AWS EC2 via Terraform + Ansible]
  subgraph MON["Monitoring (separate)"]
    P[Prometheus] --> G[Grafana]
    L[Loki] --> G
    P --> A[Alertmanager]
  end
  K8S -.metrics/logs.-> MON
  EC2 -.metrics/logs.-> MON
```
