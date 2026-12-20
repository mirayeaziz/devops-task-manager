"""Builds the formal project report (Word .docx) from docs/screenshots.
Run:  python scripts/build_report.py
"""
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'docs', 'screenshots')
OUT = os.environ.get('REPORT_OUT') or os.path.join(ROOT, 'docs', 'DevOps_Project_Report_Miraye_Aziz_SP23-BSE-059.docx')

doc = Document()


def add_field(run, instr):
    for tag, text in (('begin', None), (None, instr), ('separate', None), (None, '1'), ('end', None)):
        if tag:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), tag)
        elif text == instr:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = instr
        else:
            el = OxmlElement('w:t')
            el.text = text
        run._r.append(el)


for s in doc.sections:
    s.page_width, s.page_height = Inches(8.27), Inches(11.69)   # A4
    s.left_margin = Inches(1.25)
    s.right_margin = Inches(1)
    s.top_margin = s.bottom_margin = Inches(1)
    s.different_first_page_header_footer = True                # no page number on title page
    # visible page border around the margins
    sectPr = s._sectPr
    borders = OxmlElement('w:pgBorders')
    borders.set(qn('w:offsetFrom'), 'text')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '12')
        b.set(qn('w:space'), '12')
        b.set(qn('w:color'), '1E3A8A')
        borders.append(b)
    sectPr.append(borders)
    fp = s.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run('Page ')
    r.font.size = Pt(9)
    r2 = fp.add_run()
    r2.font.size = Pt(9)
    add_field(r2, 'PAGE')

st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for name, size in (('Heading 1', 16), ('Heading 2', 13), ('Heading 3', 11.5)):
    h = doc.styles[name]
    h.font.name = 'Calibri'
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h.paragraph_format.space_before = Pt(14 if name == 'Heading 1' else 10)

fig_no = [0]
tab_no = [0]


def para(text, bold=False, italic=False, size=None, align=None, after=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style='List Bullet')


def numbered(items):
    for it in items:
        doc.add_paragraph(it, style='List Number')


def code(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.font.name = 'Consolas'
    r.font.size = Pt(9)
    shade(p)
    return p


def shade(p, color='F2F4F7'):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    pPr.append(shd)


def table(headers, rows, widths=None, caption=None):
    if caption:
        tab_no[0] += 1
        c = para(f'Table {tab_no[0]}: {caption}', bold=True, size=10, after=2)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def figure(filename, caption, width=6.3):
    path = os.path.join(SHOTS, filename) if not os.path.isabs(filename) else filename
    if not os.path.exists(path):
        print('MISSING figure:', filename)
        return
    fig_no[0] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    c = para(f'Figure {fig_no[0]}: {caption}', italic=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------------ Title page
C = WD_ALIGN_PARAGRAPH.CENTER
para('', after=30)
para('COMSATS UNIVERSITY ISLAMABAD', bold=True, size=20, align=C, after=2)
para('Wah Campus', bold=True, size=15, align=C, after=2)
para('Department of Computer Science', size=12, align=C, after=60)
para('DevOps Semester Project Report', bold=True, size=26, align=C, after=10)
para('Task Manager: A 3-Tier Web Application', size=15, align=C, after=2)
para('with a Complete, Automated DevOps Pipeline', size=15, align=C, after=70)


def title_block(label, lines, after=24):
    para(label, bold=True, size=13, align=C, after=4)
    for i, ln in enumerate(lines):
        para(ln, size=12, align=C, after=after if i == len(lines) - 1 else 2)


title_block('Submitted by', ['Miraye Aziz', 'SP23-BSE-059'])
title_block('Submitted to', ['Mr. Ikram-ul-Haq (Lab Instructor)', 'Mr. Muhammad Ibrahim (Theory Instructor)'])
title_block('Project Repository', ['github.com/mirayeaziz/devops-task-manager'], after=50)
para('21 December 2026', bold=True, size=12, align=C)
page_break()

# ------------------------------------------------------------------ Contents
h = para('Table of Contents', bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)
h.runs[0].font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
toc_p = doc.add_paragraph()
toc_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_field(toc_p.add_run(), r'TOC \o "1-2" \h \z \u')
page_break()

# ------------------------------------------------------------------ 1 Abstract
doc.add_heading('1. Abstract', level=1)
para('This project applies the DevOps practices studied this semester to a 3-tier web application. '
     'The application is a Task Manager with an Nginx frontend, a Node.js (Express) REST API and a PostgreSQL '
     'database. Around it, a complete delivery and operations setup was built from zero. The code is managed '
     'with Git and GitHub using branches and pull requests. Each tier is packaged as a Docker image and the '
     'images are published to Docker Hub. The application runs on Kubernetes (Minikube) with persistent storage, '
     'health probes, scaling and self-healing. Terraform creates the AWS network and EC2 server, and Ansible '
     'configures the server and deploys the application without any manual step. Two CI/CD pipelines, GitHub '
     'Actions and Jenkins, run on every change. They scan the code and dependencies, check quality with SonarQube, '
     'build and scan images with Trivy, run UI tests with Playwright, Selenium and Pylenium, push the images and '
     'deploy. The pipelines stop on any failed test, failed quality gate or critical vulnerability. Prometheus, '
     'Grafana, Alertmanager and Loki run as a separate stack for metrics, dashboards, alerts and logs. During the '
     'project the security gates found real critical vulnerabilities in the base images, which were fixed before '
     'release.')

# ------------------------------------------------------------------ 2 Introduction
doc.add_heading('2. Introduction', level=1)
para('DevOps brings development and operations together so that software can be delivered quickly, safely and '
     'repeatedly. Instead of building, testing and deploying by hand, every step is written as code and run '
     'automatically. This reduces human error, gives fast feedback to developers and makes every release '
     'traceable.')
para('The aim of this project was to take a 3-tier application and surround it with the full DevOps toolchain '
     'covered in the course: version control, containerization, orchestration, infrastructure as code, '
     'configuration management, continuous integration and delivery, automated testing, monitoring and '
     'DevSecOps. A small but realistic application was chosen so that the focus stays on the pipeline and the '
     'infrastructure, while still having real users, logins and data.')
para('The Task Manager lets a user sign up, log in, add tasks, view their task list and delete tasks. '
     'Passwords are hashed with bcrypt, sessions use JSON Web Tokens, and all data is stored in PostgreSQL. '
     'The backend also exposes a /health endpoint for probes and a /metrics endpoint for Prometheus, and it '
     'writes structured JSON logs.')

# ------------------------------------------------------------------ 3 Objectives
doc.add_heading('3. Objectives', level=1)
numbered([
    'Manage the source code with Git and GitHub using main, dev and feature branches, pull requests and branch protection.',
    'Package each tier in its own Docker image using multi-stage builds and non-root users, run all tiers with Docker Compose, and publish the images to Docker Hub.',
    'Run the application on Kubernetes with Deployments, Services, a ConfigMap, a Secret and persistent storage, and demonstrate scaling and self-healing.',
    'Create the AWS infrastructure with Terraform and configure the server with Ansible, with no manual steps on the server.',
    'Build CI/CD pipelines in GitHub Actions and Jenkins that run on every push and pull request and stop on any failure.',
    'Write automated UI tests for the main user flows and run them inside the pipeline.',
    'Monitor CPU, memory, request count, response time and container health with Prometheus and Grafana, with alerts, running separately from the pipeline.',
    'Add security checks at every layer: code, dependencies, secrets, Dockerfiles, images, infrastructure code and the cloud network.',
])

# ------------------------------------------------------------------ 4 Tools
doc.add_heading('4. Tools and Technologies', level=1)
table(['Area', 'Tool', 'Purpose', 'Why it was chosen'], [
    ['Version control', 'Git, GitHub', 'Source code, branches, pull requests', 'Industry standard; hosts GitHub Actions; free for public repositories'],
    ['Frontend', 'HTML, CSS, JavaScript, Nginx', 'User interface and reverse proxy', 'Small, fast image; Nginx also routes /api to the backend'],
    ['Backend', 'Node.js 22, Express', 'REST API, /health, /metrics', 'Lightweight, easy to containerize, good Prometheus client'],
    ['Database', 'PostgreSQL 16', 'Stores users and tasks', 'Reliable relational database with official images'],
    ['Containers', 'Docker, Docker Compose', 'Package and run the 3 tiers', 'Same environment on every machine; one command to start everything'],
    ['Registry', 'Docker Hub', 'Stores the images', 'Free, simple, works with every platform'],
    ['Orchestration', 'Kubernetes (Minikube, kind)', 'Run, scale and heal containers', 'Minikube for local work, kind for a throwaway cluster inside CI'],
    ['Infrastructure as Code', 'Terraform', 'VPC, subnets, gateway, security group, key pair, EC2', 'Declarative, keeps state, easy to plan and destroy'],
    ['Configuration management', 'Ansible (roles, Vault)', 'Install packages, users, firewall, Docker; deploy app', 'Agentless over SSH, idempotent, secrets encrypted with Vault'],
    ['CI/CD', 'GitHub Actions, Jenkins', 'Automated pipelines', 'Actions is managed and free; Jenkins is self-hosted and configured as code'],
    ['Testing', 'Playwright, Selenium, Pylenium, node:test', 'UI and unit tests', 'Playwright is fast and stable; Selenium is the standard; Pylenium simplifies Selenium'],
    ['Monitoring', 'Prometheus, Grafana, Alertmanager, node-exporter, cAdvisor', 'Metrics, dashboards, alerts', 'Open-source standard; Prometheus pulls metrics; Grafana visualises'],
    ['Logging', 'Loki, Promtail', 'Central logs in Grafana', 'Much lighter than ELK (ELK needs 4 GB+ RAM)'],
    ['Code quality', 'SonarQube', 'Bugs, code smells, security hotspots, quality gate', 'Required by the course; widely used static analysis'],
    ['Security scanning', 'Trivy, Gitleaks, npm audit, Hadolint, Checkov, ansible-lint', 'Images, secrets, dependencies, Dockerfiles, IaC', 'Free tools that cover every layer of the project'],
], widths=[1.1, 1.4, 1.9, 2.1], caption='Tools used, their purpose and justification')

# ------------------------------------------------------------------ 5 Architecture
doc.add_heading('5. System Architecture', level=1)
para('Figure 1 shows the complete architecture. A developer pushes code or opens a pull request on GitHub. '
     'GitHub Actions and Jenkins both run the same pipeline. If every stage passes, the images are pushed to '
     'Docker Hub and deployed to Kubernetes, and to AWS EC2 where Terraform created the infrastructure and '
     'Ansible configured it. The monitoring stack runs separately and collects metrics and logs from the '
     'application.')
figure(os.path.join(ROOT, 'docs', 'architecture.png'), 'Overall system and pipeline architecture', width=3.6)
table(['Tier', 'Technology', 'Container', 'Port'], [
    ['Presentation', 'Nginx (unprivileged) serving HTML/CSS/JS', 'taskmanager-frontend', '8080'],
    ['Application', 'Node.js 22 + Express REST API', 'taskmanager-backend', '3000'],
    ['Data', 'PostgreSQL 16 with persistent volume', 'postgres', '5432'],
], caption='Application tiers')
para('Nginx serves the static files and forwards every /api request to the backend. Only the backend can reach '
     'the database: in Docker Compose the database sits on a private network, and in Kubernetes it is a '
     'ClusterIP service with no external access.')
doc.add_heading('Repository structure', level=3)
code('app/backend            Express API, Dockerfile, unit tests\n'
     'app/frontend           Static site, nginx.conf, Dockerfile\n'
     'docker-compose.yml     3-tier application\n'
     'docker-compose.monitoring.yml   Prometheus, Grafana, Alertmanager, Loki, exporters\n'
     'docker-compose.jenkins.yml      Jenkins and SonarQube\n'
     'k8s/                   Namespace, ConfigMap, Secret example, Postgres PV/PVC, backend, frontend, HPA\n'
     'terraform/             AWS infrastructure (writes the Ansible inventory)\n'
     'ansible/               Roles: common, docker, app, node_exporter; Vault secrets\n'
     '.github/workflows/     GitHub Actions pipeline\n'
     'Jenkinsfile, jenkins/  Jenkins pipeline, image and Configuration as Code\n'
     'tests/                 playwright/, selenium/, pylenium/\n'
     'monitoring/            Prometheus rules, Grafana dashboard, Loki and Promtail\n'
     'scripts/, docs/        Helper scripts, architecture, viva notes, screenshots')
page_break()

# ------------------------------------------------------------------ 6 Implementation
doc.add_heading('6. Implementation', level=1)

# 6.1
doc.add_heading('6.1 Module 1: Version Control (Git and GitHub)', level=2)
para('A public GitHub repository was created for the project. Work follows a simple branching model: main holds '
     'released code, dev is the integration branch, and new work happens on feature/* branches. A feature '
     'branch is merged into dev through a pull request, and the pull request shows the result of the CI '
     'pipeline before merging. The main branch is protected so that changes must come through a pull request. '
     'Registry credentials are stored as encrypted GitHub Actions secrets and never in the code. A README explains '
     'how to set up and run every part of the project.')
code('git checkout -b feature/architecture-docs dev\n'
     'git add docs/architecture.md\n'
     'git commit -m "docs: add architecture document and diagram"\n'
     'git push -u origin feature/architecture-docs     # then open a pull request into dev')
figure('fig22-github-repo.png', 'GitHub repository with the project files and README')
figure('fig07-branches.png', 'Branches used in the project: main, dev and a feature branch')
figure('fig06-pull-request.png', 'Pull request from the feature branch into dev with pipeline checks')
figure('fig06-pull-request-5.png', 'Pull request #1 merged into dev after the checks')
figure('fig05-github-secret.png', 'Docker Hub credentials stored as encrypted GitHub Actions secrets')

# 6.2
doc.add_heading('6.2 Module 2: Containerization (Docker, Docker Hub, AWS EC2)', level=2)
para('Each tier runs in its own container. The backend Dockerfile uses a multi-stage build: the first stage '
     'installs only production dependencies, and the second stage copies them into a clean runtime image that '
     'runs as a non-root user. npm and other tools that are not needed at runtime are removed, and the operating '
     'system packages are upgraded. The frontend uses the unprivileged Nginx image, which runs as user 101 on '
     'port 8080. Both images have a HEALTHCHECK.')
para('docker-compose.yml starts all three tiers with one command. The database uses a named volume so data '
     'survives restarts, and it is placed on a private network that only the backend can reach. Secrets are '
     'read from a .env file that is listed in .gitignore. The containers also have resource limits, a read-only '
     'filesystem for the backend and the no-new-privileges option.')
code('docker compose up -d --build\n'
     'docker compose ps\n'
     'docker push mirayeaziz/taskmanager-backend:latest     # done automatically by the pipeline')
figure('fig23-docker-compose.png', 'All three tiers running and healthy with Docker Compose, and the built images')
figure('fig01-app-live.png', 'Task Manager running locally: a logged-in user with tasks')
figure('fig16-dockerhub-images.png', 'Images published to Docker Hub by the CI/CD pipeline')
para('The same images were run in the cloud on an AWS EC2 instance (Section 6.4), pulled from Docker Hub by '
     'Ansible.')

# 6.3
doc.add_heading('6.3 Module 3: Orchestration (Kubernetes and Minikube)', level=2)
para('The application was deployed to a local Minikube cluster in its own namespace. The manifests in the k8s '
     'folder define:')
bullets([
    'Deployments for the frontend (2 replicas), backend (2 replicas) and PostgreSQL (1 replica with the Recreate strategy).',
    'Services: ClusterIP for the backend and database, and a NodePort (30080) for the frontend.',
    'A ConfigMap for normal settings and a Secret for the database password and JWT key. The Secret is created at deploy time from the local .env file, so no real password is stored in Git.',
    'A PersistentVolume and PersistentVolumeClaim (1 Gi) so the database keeps its data when the pod is replaced.',
    'Readiness and liveness probes on every container, CPU and memory requests and limits, and a securityContext that runs as non-root, drops all Linux capabilities and uses a read-only root filesystem.',
    'A HorizontalPodAutoscaler that scales the backend from 2 to 5 pods when CPU goes above 70%.',
])
code('.\\scripts\\k8s-deploy.ps1\n'
     'kubectl -n taskmanager get pods,svc,pv,pvc\n'
     'kubectl -n taskmanager scale deployment/backend --replicas=4          # scaling\n'
     'kubectl -n taskmanager delete pod <backend-pod>                        # self-healing\n'
     'minikube service frontend -n taskmanager')
figure('fig08-k8s-resources-png.png', 'Kubernetes pods, services, PersistentVolume, PVC, ConfigMap, Secret and HPA')
figure('fig09-k8s-scaling.png', 'Scaling: the backend deployment scaled from 2 to 4 replicas')
figure('fig10-k8s-self-healing.png', 'Self-healing: a deleted backend pod is replaced automatically')
figure('fig11-k8s-app.png', 'The application served from the Kubernetes cluster')

# 6.4
doc.add_heading('6.4 Module 4: Infrastructure as Code (Terraform) and Configuration Management (Ansible)', level=2)
para('Terraform creates the whole AWS environment from code in the us-east-1 region: a VPC, two public subnets '
     'in different availability zones, an internet gateway, a route table, a security group, an SSH key pair and '
     'a t3.micro EC2 instance running Ubuntu 24.04. The security group allows SSH only from the developer\'s IP '
     'address and HTTP from anywhere. The instance requires IMDSv2 and its disk is encrypted. The SSH key is '
     'generated by Terraform and saved locally, never committed.')
para('Terraform also writes the Ansible inventory file from a template, so the new server\'s IP address flows '
     'straight into Ansible without being copied by hand.')
code('cd terraform\n'
     'terraform init\n'
     'terraform plan -out tfplan\n'
     'terraform apply tfplan              # 13 resources created\n'
     'terraform destroy                   # after the demo, to avoid cost')
figure('fig12-terraform-apply.png', 'terraform validate and apply: 13 AWS resources created, with outputs')
figure('fig15-aws-ec2-console.png', 'The EC2 instance created by Terraform, running with 3/3 status checks passed')
para('Ansible then configures the server over SSH using four roles:')
bullets([
    'common: installs base packages, creates a deploy user, enables the UFW firewall, disables SSH password login, and enables fail2ban and unattended upgrades.',
    'docker: installs Docker Engine and the Compose plugin and adds users to the docker group.',
    'app: writes the production compose file, writes the secrets file from Ansible Vault with 0600 permissions, pulls the images from Docker Hub, starts the app and checks that it is healthy.',
    'node_exporter: runs node-exporter so the server can be monitored.',
])
para('The database password and JWT secret are stored in an Ansible Vault file encrypted with AES-256. '
     'The vault password is kept outside the repository.')
code('bash scripts/ansible-run.sh        # ansible-playbook playbooks/site.yml')
figure('fig13-ansible-run.png', 'Ansible playbook run: ok=18, changed=15, failed=0')
figure('fig14-aws-live-app.png', 'The application live on AWS EC2, deployed fully by Terraform and Ansible')
para('After the screenshots were taken, terraform destroy removed all 13 resources so no cost continues.')

# 6.5
doc.add_heading('6.5 Module 5: CI/CD Pipeline (GitHub Actions and Jenkins)', level=2)
para('The same pipeline was built twice: once in GitHub Actions (.github/workflows/ci-cd.yml) and once in '
     'Jenkins (Jenkinsfile). GitHub Actions runs on every push to main, dev and feature branches and on every '
     'pull request. Jenkins runs as a multibranch pipeline that checks GitHub every two minutes, because GitHub '
     'webhooks cannot reach a laptop without a public address. Each stage is handled by a dedicated tool, and '
     'the pipeline stops as soon as one stage fails.')
table(['#', 'Stage', 'Tool', 'Stops the pipeline when'], [
    ['1', 'Checkout', 'actions/checkout, Jenkins SCM', '-'],
    ['2', 'Secret scan', 'Gitleaks', 'a secret is found in the code or history'],
    ['3', 'Unit tests', 'node:test', 'any unit test fails'],
    ['4', 'Dependency scan', 'npm audit', 'a critical vulnerable package is found'],
    ['5', 'Dockerfile lint', 'Hadolint', 'an error-level problem is found'],
    ['6', 'IaC scan', 'Trivy config, Checkov', 'a CRITICAL misconfiguration is found'],
    ['7', 'Code quality', 'SonarQube', 'the quality gate fails'],
    ['8', 'Build', 'Docker', 'the build fails'],
    ['9', 'Image scan', 'Trivy', 'a fixable CRITICAL vulnerability is found'],
    ['10', 'UI tests', 'Playwright, Selenium (Pylenium as bonus)', 'any UI test fails'],
    ['11', 'Push', 'Docker Hub', 'login or push fails (main and dev only)'],
    ['12', 'Deploy', 'kind Kubernetes (Actions), Docker staging (Jenkins)', 'the rollout or smoke test fails'],
], widths=[0.3, 1.3, 2.3, 2.6], caption='Pipeline stages, tools and failure conditions')
para('In GitHub Actions, SonarQube runs as a temporary container inside the job, and the deploy stage creates '
     'a throwaway Kubernetes cluster with kind, deploys the manifests with the new image tag, waits for the '
     'rollout and runs a smoke test. Jenkins runs in Docker with its plugins, credentials and pipeline job all '
     'defined as code (Jenkins Configuration as Code), so no setup is done by clicking in the UI. Jenkins uses '
     'a separate SonarQube server.')
figure('fig20-github-actions-runs.png', 'GitHub Actions run history for the branches')
figure('fig21-github-actions-pipeline.png', 'Successful GitHub Actions run: code checks, build/scan/test/push and Kubernetes deploy')
if os.path.exists(os.path.join(SHOTS, 'fig18a-jenkins-branches.png')):
    figure('fig18a-jenkins-branches.png', 'Jenkins multibranch pipeline created automatically from code')
figure('fig18-jenkins-pipeline.png', 'Jenkins stage view: build #4 passed every stage; build #1 shows the pipeline stopping at a failed stage')
figure('fig18b-jenkins-graph.png', 'Jenkins build #4: successful, with test results and Trivy report saved as artifacts')

# 6.6
doc.add_heading('6.6 Module 6: Automated Testing', level=2)
para('UI tests cover the main user flows: sign up, log in, a wrong password showing an error, adding tasks, '
     'viewing the list and deleting a task. All selectors use data-testid attributes so that design changes do '
     'not break the tests.')
bullets([
    'Playwright (JavaScript) is the main UI test tool, with four tests. It waits for elements automatically, which makes tests stable.',
    'Selenium (Python, pytest) covers signup, add, view, delete and wrong login. In Jenkins it uses a remote Chrome container (Selenium Grid standalone).',
    'Pylenium, a simpler Python wrapper around Selenium, adds one more flow as a bonus.',
    'Backend unit tests (node:test) check input validation, including an SQL-injection style username.',
])
para('All the tests run inside the pipeline against the freshly built images. When a test fails, the step '
     'returns a non-zero exit code, the job fails, and the push and deploy stages never run. During development '
     'one Playwright test failed now and then because it added two tasks very quickly; it was fixed by waiting '
     'for each task to appear before adding the next.')
figure('fig27-playwright-tests.png', 'Playwright UI tests: 4 passed')
figure('fig28-unit-tests.png', 'Backend unit tests: 6 passed')

# 6.7
doc.add_heading('7.7 Module 7: Monitoring, Alerting and Logging'.replace('7.7', '6.7'), level=2)
para('Monitoring runs as its own Docker Compose project (docker-compose.monitoring.yml), separate from the '
     'application and from the CI/CD servers, so it keeps working even if a pipeline or deployment fails.')
bullets([
    'Prometheus scrapes the backend /metrics endpoint, node-exporter (host CPU, memory, disk), cAdvisor (per-container CPU, memory and health), Alertmanager and itself every 15 seconds.',
    'The backend exports http_requests_total (request count by route and status), http_request_duration_seconds (response time histogram), tasks_created_total and Node.js process metrics.',
    'Grafana is provisioned from files: the Prometheus, Loki and Alertmanager data sources and a "Task Manager - App & Infrastructure" dashboard are created automatically on start.',
    'Alert rules: AppDown (backend unreachable for 30 s), HighCPU (above 80% for 2 min), HighErrorRate (more than 5% 5xx) and SlowResponses (p95 above 1 s). Alertmanager groups and routes them.',
    'Loki with Promtail collects the JSON logs of every container, viewable in Grafana next to the metrics. Loki was chosen instead of ELK because ELK needs far more memory than a 16 GB laptop can spare alongside the rest of the stack.',
])
figure('fig02-prometheus-targets.png', 'Prometheus targets: backend, node-exporter, cAdvisor, Alertmanager and Prometheus all UP')
figure('fig03-grafana-dashboard.png', 'Grafana dashboard: status, requests, response time, CPU, memory and containers')
if os.path.exists(os.path.join(SHOTS, 'fig03b-grafana-dashboard.png')):
    figure('fig03b-grafana-dashboard.png', 'Full Grafana dashboard including container metrics and application logs')
figure('fig29-alert-firing-prometheus.png', 'Alert test: the backend was stopped and the AppDown alert fired')
figure('fig30-alertmanager.png', 'The firing AppDown alert received by Alertmanager')
figure('fig19-grafana-loki-logs.png', 'Centralised application logs in Grafana using Loki')

# 6.8
doc.add_heading('6.8 Module 8: DevSecOps (SonarQube, Trivy and more)', level=2)
para('Security checks are built into both pipelines and cover every layer of the project. SonarQube analyses '
     'the source code for bugs, code smells and security hotspots, and the pipeline waits for its quality gate. '
     'Trivy scans the built images for known vulnerabilities and the Dockerfiles, Kubernetes manifests and '
     'Terraform code for misconfigurations. These are supported by Gitleaks, npm audit, Hadolint, Checkov and '
     'ansible-lint.')
figure('fig17-sonarqube-report.png', 'SonarQube report: quality gate passed, 0 security issues')
figure('fig24-trivy-scan.png', 'Trivy image scan of the backend and frontend images after fixes')
figure('fig25-trivy-config.png', 'Trivy configuration scan of Dockerfiles, Kubernetes and Terraform files')
figure('fig26-security-scans.png', 'Gitleaks secret scan, Hadolint and npm audit results')

# ------------------------------------------------------------------ 7 Results
doc.add_heading('7. Results', level=1)
table(['Requirement', 'Result'], [
    ['Version control', 'GitHub repository with main, dev and feature branches, pull request #1 merged, branch protection on main'],
    ['Containerization', 'Multi-stage, non-root images for frontend and backend; 3 tiers run with Docker Compose; images on Docker Hub'],
    ['Cloud', 'App deployed on AWS EC2 (t3.micro) and reachable over HTTP; resources destroyed afterwards'],
    ['Orchestration', '5 pods running on Minikube; PV/PVC bound; scaled 2 to 4 replicas; deleted pod replaced automatically'],
    ['IaC / configuration', 'terraform apply created 13 resources; Ansible run ok=18, changed=15, failed=0'],
    ['CI/CD', 'GitHub Actions pipeline green end to end (3 jobs); Jenkins build #4 passed all 10 stages'],
    ['Testing', 'Playwright 4/4, Selenium 2/2, unit tests 6/6 passing in both pipelines'],
    ['Monitoring', 'All Prometheus targets UP; Grafana dashboard provisioned; AppDown alert fired when the backend stopped'],
    ['DevSecOps', 'SonarQube quality gate passed; Trivy found CRITICAL CVEs that were fixed; no secrets leaked'],
], widths=[1.6, 4.9], caption='Summary of results')

# ------------------------------------------------------------------ 8 Security
doc.add_heading('8. Security Analysis', level=1)
table(['Layer', 'Measures'], [
    ['Application code', 'bcrypt password hashing, JWT with 2-hour expiry, input validation, parameterised SQL queries, Helmet security headers, 10 kB request limit, Nginx security headers and Content-Security-Policy, textContent to avoid XSS'],
    ['Source code and secrets', 'SonarQube quality gate, Gitleaks on full history, .gitignore for .env, keys, state and vault password, GitHub Secrets and Jenkins credentials'],
    ['Dependencies', 'npm audit fails on critical issues; Trivy also scans the libraries inside the images'],
    ['Containers', 'Multi-stage builds, non-root users, npm removed from the runtime image, OS packages upgraded, read-only filesystem, no-new-privileges, resource limits, Hadolint'],
    ['Kubernetes', 'Secret created at deploy time, runAsNonRoot, drop ALL capabilities, readOnlyRootFilesystem, seccomp RuntimeDefault, no service-account token, Pod Security labels, resource limits'],
    ['Infrastructure code', 'Trivy config and Checkov scans; SSH only from one IP; IMDSv2 required; encrypted EBS volume; key pair generated, not committed'],
    ['Server', 'Ansible Vault (AES-256), UFW firewall with default deny, SSH password login disabled, fail2ban, unattended security upgrades'],
    ['Pipeline', 'Least-privilege workflow permissions, branch protection, failing gates on tests, quality and CRITICAL vulnerabilities'],
], widths=[1.5, 5.0], caption='Security controls by layer')
para('Findings during the project:')
bullets([
    'Trivy found CRITICAL vulnerabilities in the first images: one in the copy of npm bundled with the Node.js base image (cross-spawn) and some in OS libraries of the older Nginx base image (brotli, OpenSSL). The pipeline blocked these images. The fix was to remove npm from the runtime image, upgrade OS packages and use the current Nginx base image. After the fix the scan reported no CRITICAL issues.',
    'Trivy config flagged the open outbound rule of the security group. Outbound internet access is required to download packages and images, so it was documented as an accepted risk in the code, while inbound access stays restricted.',
    'Gitleaks flagged the default login of the temporary SonarQube container used only inside the CI job. It was reviewed and recorded as a false positive, and the workflow was changed to pass it through environment variables instead of the command line.',
])

# ------------------------------------------------------------------ 9 Challenges
doc.add_heading('9. Challenges and Solutions', level=1)
table(['Challenge', 'Solution'], [
    ['Limited laptop memory (16 GB) for Jenkins, SonarQube, Minikube and monitoring at once', 'Capped WSL/Docker at 6 GB, ran heavy services one at a time, used GitHub-hosted runners for the main pipeline, and chose Loki instead of ELK'],
    ['Pipeline blocked by CRITICAL CVEs in base images', 'Upgraded OS packages, removed npm from the runtime image, moved to the current Nginx image'],
    ['Gitleaks false positive on the CI-only SonarQube login', 'Moved the values to environment variables and recorded the reviewed finding in .gitleaksignore'],
    ['Docker Hub login failed in CI', 'Re-created the access token and updated the GitHub secret'],
    ['Ansible on Windows', 'Ran Ansible inside WSL Ubuntu; copied the SSH key to the Linux home folder because Windows drives give every file open permissions'],
    ['Ansible could not find group variables; old output callback removed in newer Ansible', 'Moved group_vars next to the inventory and switched to the built-in result_format=yaml option'],
    ['node-exporter mount option not supported on Docker Desktop', 'Used a read-only mount without rslave'],
    ['Occasionally failing Playwright test', 'Waited for each new task to appear before adding the next one'],
    ['GitHub webhooks cannot reach a local Jenkins', 'Configured Jenkins to poll GitHub every 2 minutes'],
], widths=[2.6, 3.9], caption='Challenges and how they were solved')

# ------------------------------------------------------------------ 10 Conclusion
doc.add_heading('10. Conclusion', level=1)
para('The project met all eight required modules. A single git push now starts a pipeline that scans the code, '
     'builds and scans the images, tests the application in a real browser, publishes the images and deploys '
     'them, and it stops at the first problem. The same application runs locally with Docker Compose, on '
     'Kubernetes, and on AWS infrastructure that is created and configured entirely from code. Monitoring, '
     'alerts and logs run independently of the pipeline. The most valuable lesson was seeing the security gates '
     'catch real critical vulnerabilities before release, which showed why DevSecOps checks belong inside the '
     'pipeline and not after it.')

# ------------------------------------------------------------------ 11 Future work
doc.add_heading('11. Future Work', level=1)
bullets([
    'Host a self-managed GitLab CE server on EC2 as an offline mirror of the repository, with a .gitlab-ci.yml pipeline.',
    'Deploy to a managed Kubernetes service (Amazon EKS) or AWS ECS with Fargate, using Helm charts.',
    'Store Terraform state remotely in S3 with DynamoDB locking for team use.',
    'Send alerts to email or Slack from Alertmanager.',
    'Add an Ingress controller with TLS certificates (cert-manager) and a custom domain.',
    'Add code coverage reporting to SonarQube and load testing with k6.',
    'Use ArgoCD for GitOps-style continuous deployment.',
])

# ------------------------------------------------------------------ 12 References
doc.add_heading('12. References', level=1)
numbered([
    'Docker Documentation. https://docs.docker.com',
    'Kubernetes Documentation. https://kubernetes.io/docs',
    'Minikube Documentation. https://minikube.sigs.k8s.io/docs',
    'HashiCorp Terraform AWS Provider. https://registry.terraform.io/providers/hashicorp/aws',
    'Ansible Documentation. https://docs.ansible.com',
    'GitHub Actions Documentation. https://docs.github.com/actions',
    'Jenkins User Handbook and Configuration as Code plugin. https://www.jenkins.io/doc',
    'Playwright Documentation. https://playwright.dev',
    'Selenium Documentation. https://www.selenium.dev/documentation',
    'Pylenium Documentation. https://docs.pylenium.io',
    'Prometheus Documentation. https://prometheus.io/docs',
    'Grafana and Loki Documentation. https://grafana.com/docs',
    'SonarQube Documentation. https://docs.sonarsource.com/sonarqube',
    'Trivy Documentation. https://aquasecurity.github.io/trivy',
    'Gitleaks. https://github.com/gitleaks/gitleaks',
    'OWASP Top Ten. https://owasp.org/www-project-top-ten',
])

doc.save(OUT)
print('Report saved:', OUT)
print('Figures:', fig_no[0], ' Tables:', tab_no[0])
