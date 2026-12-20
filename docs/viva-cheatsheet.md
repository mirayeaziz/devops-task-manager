# Viva Cheat Sheet - Task Manager DevOps Project

Miraye Aziz, SP23-BSE-059

## 1. The whole project in 2 minutes

"My project is a 3-tier Task Manager: an Nginx frontend, a Node.js Express API and a PostgreSQL database.
Each tier runs in its own Docker container, and docker-compose runs all three together.

The code is on GitHub with main, dev and feature branches. Changes go through pull requests, and the pull request shows the pipeline result before merging.

Every push or pull request starts the CI/CD pipeline in GitHub Actions, and the same stages are in a Jenkinsfile.
First it scans the code: Gitleaks for leaked secrets, unit tests, npm audit for vulnerable packages, Hadolint for
Dockerfiles, Trivy and Checkov for Kubernetes and Terraform files, and SonarQube with a quality gate.
Then it builds the Docker images and scans them with Trivy. If there is a CRITICAL vulnerability, the pipeline stops.
Then it starts the app and runs UI tests with Playwright, Selenium and Pylenium for signup, login, add, view and delete.
If a test fails, the pipeline stops. If everything passes, the images are pushed to Docker Hub and deployed to Kubernetes.

For Kubernetes I used Minikube, with Deployments, Services, a ConfigMap, a Secret, a PersistentVolume for Postgres,
health probes and an autoscaler. I showed scaling and self-healing.

For the cloud, Terraform creates the VPC, subnets, internet gateway, security group, key pair and EC2 server, and it
writes the Ansible inventory automatically. Ansible then installs Docker and deploys the app, so nothing is done by hand.

Monitoring runs as a separate stack: Prometheus collects CPU, memory, request count and response time, Grafana shows
the dashboard, Alertmanager handles alerts such as App Down and High CPU, and Loki collects the logs."

## 2. Why each tool

| Tool | One-line reason |
|---|---|
| Git / GitHub | Version history, branches, pull requests and code review; hosts the pipeline |
| Docker | Same environment everywhere; each tier is isolated and portable |
| Docker Compose | Starts all 3 tiers with one command and wires up networks and volumes |
| Docker Hub | Registry that stores the built images so any server can pull them |
| Kubernetes / Minikube | Runs containers at scale: self-healing, scaling, rolling updates, service discovery |
| Terraform | Creates cloud infrastructure from code: repeatable, reviewable, easy to destroy |
| Ansible | Configures servers (packages, users, firewall, Docker, app) without manual steps; agentless over SSH |
| GitHub Actions | CI/CD built into GitHub, free for public repos, runs on every push and PR |
| Jenkins | Self-hosted CI/CD server; same pipeline as code (Jenkinsfile); configured with JCasC |
| Playwright | Modern, fast UI testing with auto-wait; main UI test tool |
| Selenium | Industry-standard browser automation; supports remote browsers (Selenium Grid) |
| Pylenium | Python wrapper over Selenium with simpler syntax |
| SonarQube | Static code analysis: bugs, code smells, security hotspots, quality gate |
| Trivy | Scans images and config files for known vulnerabilities (CVEs) and misconfigurations |
| Gitleaks | Stops passwords and keys from being committed |
| Hadolint | Lints Dockerfiles for bad practices |
| Checkov | Scans Terraform and Kubernetes files for security misconfigurations |
| Prometheus | Pulls (scrapes) metrics every 15 s and stores them as time series; evaluates alert rules |
| Grafana | Dashboards for the metrics and logs |
| Alertmanager | Groups alerts and sends notifications |
| Loki + Promtail | Lightweight central logging; logs viewed in Grafana next to the metrics |

## 3. Difference questions

| Question | Short answer |
|---|---|
| Docker vs VM | A container shares the host kernel, starts in seconds and is MBs in size. A VM has a full OS, starts in minutes and is GBs. |
| Image vs container | An image is the read-only template; a container is a running instance of it. |
| Terraform vs Ansible | Terraform creates infrastructure (provisioning, declarative, keeps state). Ansible configures what is inside the servers (configuration management, agentless over SSH). |
| Jenkins vs GitHub Actions | Jenkins is self-hosted and fully customisable, with plugins. GitHub Actions is managed by GitHub, needs no server and is built into the repo. |
| Selenium vs Playwright | Selenium is older and works with many languages and browsers through WebDriver. Playwright is newer, faster, has auto-waiting and is less flaky. |
| Prometheus vs Grafana | Prometheus collects and stores metrics and fires alerts. Grafana only visualises data. |
| SonarQube vs Trivy | SonarQube checks our source code (bugs, smells, hotspots). Trivy checks images and dependencies for known CVEs and config mistakes. |
| ELK vs Loki | ELK indexes the full text of logs, which is powerful but heavy (needs 4 GB+ RAM). Loki only indexes labels, so it is light and cheap and fits into Grafana. |
| Deployment vs StatefulSet | A Deployment is for stateless pods that are interchangeable. A StatefulSet gives stable names and storage per pod, for databases. Here Postgres runs as a single-replica Deployment with a PVC and the Recreate strategy, which is fine for one replica. |
| ConfigMap vs Secret | A ConfigMap holds normal settings. A Secret holds passwords (base64-encoded, can be encrypted at rest, access controlled with RBAC). |
| Liveness vs readiness probe | Liveness: is the container alive? If not, restart it. Readiness: is it ready for traffic? If not, take it out of the Service. |
| PV vs PVC | A PV is the actual storage. A PVC is a pod's request for storage, and it binds to a PV. |
| NodePort vs ClusterIP vs Ingress | ClusterIP is internal only. NodePort opens a port on every node. Ingress is an HTTP router with host and path rules. |
| CI vs CD | CI: build and test every change automatically. CD: automatically release or deploy the tested change. |
| Push vs pull monitoring | Prometheus pulls metrics from /metrics endpoints; most other tools have agents that push. |

## 4. Likely questions per module

**Git:** Why branches? So unfinished work does not break main. Why PRs? Code review plus automatic checks before merge. What is branch protection? A rule that blocks direct pushes and merges if checks fail.

**Docker:** What is a multi-stage build? The first stage installs and builds; the final image copies only what is needed, so it is smaller and safer. Why non-root? If an attacker breaks in, they do not get root inside the container. What is .dockerignore? It keeps node_modules, tests and secrets out of the image.

**Kubernetes:** How did you show self-healing? I deleted a pod and the Deployment's ReplicaSet created a new one straight away. How did you scale? `kubectl scale deployment backend --replicas=4`, plus an HPA on CPU. Where is the password? In a Kubernetes Secret created at deploy time, not in Git.

**Terraform:** What is state? Terraform's record of what it created, used to plan changes. What does `plan` do? It shows what will change before `apply`. How does Ansible get the IPs? Terraform renders `inventory.tftpl` into `ansible/inventory/hosts.ini`.

**Ansible:** What is a role? A reusable group of tasks, templates and handlers (common, docker, app, node_exporter). What is idempotent? Running it twice gives the same result with no extra changes. What is Ansible Vault? AES-256 encryption for secret variables.

**CI/CD:** What happens if a test fails? That step exits non-zero, the job fails, and later stages (push, deploy) never run. Where are secrets? In GitHub Secrets and Jenkins credentials, never in code. Why does Jenkins poll? GitHub webhooks cannot reach a laptop without a public URL.

**Testing:** What do you test? Signup, login, wrong password, add task, view list, delete task. Why data-testid? Stable selectors that do not break when the design changes.

**Monitoring:** Which metrics? CPU, memory, request count (http_requests_total), response time (http_request_duration_seconds histogram), container health (cAdvisor, up). Which alerts? AppDown, HighCPU, HighErrorRate, SlowResponses. Why separate? So monitoring keeps working even if the pipeline or a deploy fails.

**Security:** What did Trivy find? CRITICAL CVEs in the base image's OS libraries and in the npm copy bundled inside the Node image. We fixed them by upgrading packages and removing npm from the runtime image, and the pipeline passed. What did Gitleaks find? The default login of the temporary SonarQube container used inside CI; it was reviewed, marked as a false positive and moved into environment variables.

## 5. "Show me X live"

| Examiner asks | What to do |
|---|---|
| Show the app | `docker compose ps` then open http://localhost:8080 |
| Show containers | `docker ps` |
| Show Kubernetes | `kubectl -n taskmanager get pods,svc,pvc` |
| Scale it | `kubectl -n taskmanager scale deploy/backend --replicas=4` then `kubectl -n taskmanager get pods` |
| Self-healing | `kubectl -n taskmanager delete pod <backend-pod>` then `kubectl -n taskmanager get pods` |
| Pipeline | GitHub, then the Actions tab, then the latest run; open a stage |
| Make the pipeline fail | Change a test's expected text, push to a feature branch, show the red run, revert |
| Monitoring | Grafana http://localhost:3001, Task Manager dashboard; Prometheus http://localhost:9090/targets |
| Fire an alert | `docker compose stop backend`, wait 30 s, show http://localhost:9090/alerts (AppDown firing), then `docker compose start backend` |
| Logs | Grafana, Explore, Loki, query `{project="taskmanager"}` |
| Terraform | `cd terraform; terraform validate; terraform plan` |
| Ansible | `wsl` then `bash scripts/ansible-setup.sh` (syntax check, inventory graph, encrypted vault) |
| Security scan | `trivy image mirayeaziz/taskmanager-backend:latest` |
