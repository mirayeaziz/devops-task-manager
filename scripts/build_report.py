"""Builds the formal project report (Word .docx) from docs/screenshots.
Run:  python scripts/build_report.py
Then open the file in Word and update fields (or run scripts/update_report_fields.ps1)
so the Table of Contents, List of Figures and List of Tables get their page numbers.
"""
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'docs', 'screenshots')
LOGO = os.path.join(ROOT, 'docs', 'assets', 'comsats-logo.jpg')
OUT = os.environ.get('REPORT_OUT') or os.path.join(ROOT, 'docs', 'DevOps_Project_Report_Miraye_Aziz_SP23-BSE-059.docx')

FONT = 'Times New Roman'
NAVY = '1F3864'
LIGHT = 'D9E2F3'
TEXT_W = 6.0      # usable text width in inches (A4, 1.25 + 1.0 margins)
MAX_H = 7.4       # tallest figure allowed, inches
C = WD_ALIGN_PARAGRAPH.CENTER
L = WD_ALIGN_PARAGRAPH.LEFT
J = WD_ALIGN_PARAGRAPH.JUSTIFY

doc = Document()


# ------------------------------------------------------------------ low-level helpers
def set_font(obj, name=FONT):
    obj.font.name = name
    rpr = obj.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), name)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


def add_field(run, instr, placeholder='1'):
    for kind in ('begin', 'instr', 'separate', 'text', 'end'):
        if kind == 'instr':
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = instr
        elif kind == 'text':
            el = OxmlElement('w:t')
            el.text = placeholder
        else:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), kind)
        run._r.append(el)


def shade_cell(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcPr.append(shd)


def para_border(p, side='left', color=NAVY, size=24, space=8):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    b = OxmlElement(f'w:{side}')
    b.set(qn('w:val'), 'single')
    b.set(qn('w:sz'), str(size))
    b.set(qn('w:space'), str(space))
    b.set(qn('w:color'), color)
    bdr.append(b)
    pPr.append(bdr)


def para_shade(p, color):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    pPr.append(shd)


def page_numbers(section, fmt, start=None):
    sectPr = section._sectPr
    pg = OxmlElement('w:pgNumType')
    pg.set(qn('w:fmt'), fmt)
    if start is not None:
        pg.set(qn('w:start'), str(start))
    sectPr.append(pg)


# ------------------------------------------------------------------ page setup and styles
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)   # A4
sec.left_margin, sec.right_margin = Inches(1.25), Inches(1.0)
sec.top_margin, sec.bottom_margin = Inches(1.0), Inches(1.0)
sec.different_first_page_header_footer = True                   # no number on the cover
page_numbers(sec, 'lowerRoman', 1)
fp = sec.footer.paragraphs[0]
fp.alignment = C
r = fp.add_run()
set_font(r)
r.font.size = Pt(11)
add_field(r, 'PAGE')

normal = doc.styles['Normal']
set_font(normal)
normal.font.size = Pt(12)
normal.paragraph_format.alignment = J
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)

for name, size, before, after in (('Heading 1', 16, 0, 18), ('Heading 2', 14, 12, 6), ('Heading 3', 12, 10, 4)):
    h = doc.styles[name]
    set_font(h)
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.italic = False
    h.font.color.rgb = RGBColor(0, 0, 0)
    pf = h.paragraph_format
    pf.alignment = L
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.15
    pf.keep_with_next = True
doc.styles['Heading 1'].paragraph_format.page_break_before = True

for name in ('List Bullet', 'List Number'):
    s = doc.styles[name]
    set_font(s)
    s.font.size = Pt(12)
    s.paragraph_format.space_after = Pt(3)
    s.paragraph_format.alignment = J

for name in ('Figure Caption', 'Table Caption'):
    s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    s.base_style = normal
    set_font(s)
    s.font.size = Pt(11)
    s.paragraph_format.alignment = C
    s.paragraph_format.line_spacing = 1.0
    s.paragraph_format.space_before = Pt(4)
    s.paragraph_format.space_after = Pt(12 if name == 'Figure Caption' else 4)
doc.styles['Table Caption'].paragraph_format.keep_with_next = True

for name in ('TOC 1', 'TOC 2', 'TOC 3', 'Table of Figures'):
    try:
        s = doc.styles[name]
    except KeyError:
        s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = normal
    set_font(s)
    s.font.size = Pt(12)
    s.paragraph_format.line_spacing = 1.15
    s.paragraph_format.space_after = Pt(2)
    s.paragraph_format.alignment = L
doc.styles['TOC 1'].font.bold = True

chap = [0]
fig_no = [0]
tab_no = [0]


# ------------------------------------------------------------------ content helpers
def para(text='', bold=False, italic=False, size=None, align=None, after=None, before=None, spacing=None):
    p = doc.add_paragraph()
    if text:
        r = p.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if spacing is not None:
        p.paragraph_format.line_spacing = spacing
    return p


def rich(parts, style=None, align=None):
    """parts: list of (text, 'b'|'i'|'bi'|'') tuples."""
    p = doc.add_paragraph(style=style)
    for text, fmt in parts:
        r = p.add_run(text)
        r.bold = 'b' in fmt
        r.italic = 'i' in fmt
    if align is not None:
        p.alignment = align
    return p


def front_title(text):
    p = para(text.upper(), bold=True, size=16, align=C, after=18, spacing=1.0)
    p.paragraph_format.page_break_before = True
    return p


def chapter(title):
    chap[0] += 1
    fig_no[0] = tab_no[0] = 0
    doc.add_heading(f'{chap[0]}. {title.upper()}', level=1)


def h2(title):
    doc.add_heading(title, level=2)


def h3(title):
    doc.add_heading(title, level=3)


def bullets(items):
    """Each item is a string, or (bold lead, rest) to get 'Lead: rest'."""
    for it in items:
        p = doc.add_paragraph(style='List Bullet')
        if isinstance(it, tuple):
            p.add_run(it[0] + ': ').bold = True
            p.add_run(it[1])
        else:
            p.add_run(it)


def numbered(items):
    for it in items:
        doc.add_paragraph(it, style='List Number')


def code(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Inches(0.15)
    pf.line_spacing = 1.0
    pf.space_before = Pt(4)
    pf.space_after = Pt(10)
    p.alignment = L
    r = p.add_run(text)
    set_font(r, 'Consolas')
    r.font.size = Pt(9.5)
    para_shade(p, 'F2F2F2')
    para_border(p, 'left', '8EA9DB', 18, 6)
    return p


def callout(kind, number, caption, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.1)
    p.add_run(f'{kind} {number}').bold = True
    p.add_run(' "')
    p.add_run(caption).italic = True
    p.add_run('" ' + text)
    para_border(p, 'left', NAVY, 24, 8)


def caption(kind, label, title):
    p = doc.add_paragraph(style=f'{kind} Caption')
    p.add_run(f'{kind} {label}: ').bold = True
    r = p.add_run(title)
    r.bold = r.italic = True


def figure(filename, title, intro=None, width=None):
    path = filename if os.path.isabs(filename) else os.path.join(SHOTS, filename)
    if not os.path.exists(path):
        print('MISSING figure:', filename)
        return
    fig_no[0] += 1
    label = f'{chap[0]}.{fig_no[0]}'
    if intro:
        callout('Figure', label, title, intro)
    w, h = Image.open(path).size
    wid = width or min(TEXT_W, MAX_H * w / h)
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(6)
    p.add_run().add_picture(path, width=Inches(wid))
    caption('Figure', label, title)


def table(headers, rows, widths, title, intro, key_col=True):
    tab_no[0] += 1
    label = f'{chap[0]}.{tab_no[0]}'
    callout('Table', label, title, intro)
    caption('Table', label, title)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader')
    th.set(qn('w:val'), 'true')
    trPr.append(th)
    for i, htxt in enumerate(headers):
        cell = hdr.cells[i]
        shade_cell(cell, NAVY)
        cp = cell.paragraphs[0]
        cp.alignment = C
        cp.paragraph_format.line_spacing = 1.0
        cp.paragraph_format.space_after = Pt(2)
        run = cp.add_run(htxt)
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cp = cells[i].paragraphs[0]
            cp.alignment = L
            cp.paragraph_format.line_spacing = 1.0
            cp.paragraph_format.space_after = Pt(2)
            run = cp.add_run(str(v))
            run.font.size = Pt(10)
            if i == 0 and key_col:
                run.bold = True
                shade_cell(cells[i], LIGHT)
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    para(after=4, spacing=1.0)
    return t


def logo(width=1.45):
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(18)
    p.add_run().add_picture(LOGO, width=Inches(width))


def university_block():
    for text in ('Department of Computer Sciences', 'COMSATS University Islamabad, Wah Campus',
                 'WAH CANTT - PAKISTAN', 'Session 2023 - 2027'):
        para(text, bold=True, size=13 if text.startswith(('Dep', 'COM')) else 12, align=C, after=2, spacing=1.15)


TITLE = 'TASK MANAGER: A 3-TIER WEB APPLICATION WITH A COMPLETE DEVOPS PIPELINE'
SUBTITLE = 'CONTAINERIZATION, ORCHESTRATION, INFRASTRUCTURE AS CODE, CI/CD, MONITORING AND DEVSECOPS'

# ================================================================== FRONT MATTER
# ---- Cover
para(after=70)
para(TITLE, bold=True, size=18, align=C, after=14, spacing=1.15)
para(SUBTITLE, bold=True, size=11.5, align=C, after=4, spacing=1.15)
para('DevOps Semester Project Report', bold=True, italic=True, size=12, align=C, after=30, spacing=1.15)
para('Miraye Aziz', bold=True, size=13, align=C, after=0)
logo()
university_block()

# ---- Second title page
p = para(TITLE, bold=True, size=15, align=C, after=30, spacing=1.15)
p.paragraph_format.page_break_before = True
p.paragraph_format.space_before = Pt(36)
para('Submitted By:', bold=True, size=12, align=C, after=6)
para('Miraye Aziz          Reg. No. CIIT/SP23-BSE-059/WAH', align=C, after=0, spacing=1.15)
para(after=16)
para('Submitted To:', bold=True, size=12, align=C, after=6)
para('Mr. Ikram-ul-Haq', bold=True, align=C, after=0, spacing=1.15)
para('Lab Instructor', align=C, after=10, spacing=1.15)
para('Mr. Muhammad Ibrahim', bold=True, align=C, after=0, spacing=1.15)
para('Theory Instructor', align=C, after=36, spacing=1.15)
para('A project report submitted to the Department of Computer Sciences in partial fulfillment of the '
     'requirements of the course', align=C, after=4, spacing=1.15)
para('DEVOPS (THEORY AND LAB)', bold=True, size=13, align=C, after=2)
para('BACHELOR OF SCIENCE IN SOFTWARE ENGINEERING', bold=True, size=12, align=C, after=0)
logo(1.3)
university_block()

# ---- Project brief
front_title('Project Brief')
brief = [
    ('PROJECT NAME', 'Task Manager: a 3-tier web application with a complete DevOps pipeline'),
    ('COURSE', 'DevOps (Theory and Lab), BS Software Engineering'),
    ('OBJECTIVE', 'To build, containerize, orchestrate, provision, configure, test, deploy, monitor and secure a '
                  '3-tier web application using an automated DevOps toolchain, where every change passes through '
                  'quality and security gates before release.'),
    ('UNDERTAKEN BY', 'Miraye Aziz (CIIT/SP23-BSE-059/WAH)'),
    ('SUBMITTED TO', 'Mr. Ikram-ul-Haq (Lab Instructor)\nMr. Muhammad Ibrahim (Theory Instructor)'),
    ('SUBMITTED ON', '21 December 2026'),
    ('REPOSITORY', 'https://github.com/mirayeaziz/devops-task-manager'),
    ('COMPUTER USED', 'Lenovo ThinkPad, Intel Core i5-8365U, 16 GB RAM'),
    ('LANGUAGES', 'JavaScript (Node.js), HTML, CSS, Python, HCL (Terraform), YAML, Groovy (Jenkinsfile), SQL'),
    ('OPERATING SYSTEM', 'Windows 11 Pro with WSL 2 (Ubuntu); Ubuntu 24.04 on AWS EC2'),
    ('TOOLS USED', 'Git, GitHub, Docker, Docker Compose, Docker Hub, Kubernetes (Minikube, kind), Terraform, '
                   'Ansible, AWS EC2, GitHub Actions, Jenkins, SonarQube, Trivy, Gitleaks, Hadolint, Checkov, '
                   'Playwright, Selenium, Pylenium, Prometheus, Grafana, Alertmanager, Loki, Visual Studio Code'),
]
t = doc.add_table(rows=0, cols=2)
t.style = 'Table Grid'
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
for k, v in brief:
    cells = t.add_row().cells
    shade_cell(cells[0], LIGHT)
    for i, txt in enumerate((k, v)):
        cp = cells[i].paragraphs[0]
        cp.alignment = L
        cp.paragraph_format.line_spacing = 1.1
        cp.paragraph_format.space_before = Pt(3)
        cp.paragraph_format.space_after = Pt(3)
        run = cp.add_run(txt)
        run.font.size = Pt(10.5)
        run.bold = (i == 0)
    cells[0].width, cells[1].width = Inches(1.6), Inches(4.4)

# ---- Abstract
front_title('Abstract')
para('This project applies the DevOps practices studied during the semester to a 3-tier web application. The '
     'application is a Task Manager with an Nginx frontend, a Node.js (Express) REST API and a PostgreSQL '
     'database. Around it, a complete delivery and operations setup was built from zero. The source code is '
     'managed with Git and GitHub using branches and pull requests. Each tier is packaged as a Docker image and '
     'the images are published to Docker Hub. The application runs on Kubernetes (Minikube) with persistent '
     'storage, health probes, scaling and self-healing. Terraform creates the AWS network and EC2 server, and '
     'Ansible configures the server and deploys the application without any manual step.')
para('Two CI/CD pipelines, GitHub Actions and Jenkins, run on every change. They scan the code, the dependencies '
     'and the Git history for secrets, check code quality with SonarQube, build the images and scan them with '
     'Trivy, run browser tests with Playwright, Selenium and Pylenium, push the images and deploy them. The '
     'pipelines stop at the first failed test, failed quality gate or critical vulnerability. Prometheus, '
     'Grafana, Alertmanager and Loki run as a separate stack for metrics, dashboards, alerts and logs.')
para('During the project the security gates found real critical vulnerabilities in the base images, which were '
     'fixed before release. The result is a repeatable, secure and observable delivery process in which a single '
     'git push takes a change from code to a running, monitored deployment.')

# ---- Table of contents and lists
front_title('Table of Contents')
add_field(para(align=L, spacing=1.15).add_run(), r'TOC \o "1-3" \h \z \u', 'Right-click and choose Update Field.')
front_title('List of Figures')
add_field(para(align=L, spacing=1.15).add_run(), r'TOC \h \z \t "Figure Caption,1"', 'Right-click and choose Update Field.')
front_title('List of Tables')
add_field(para(align=L, spacing=1.15).add_run(), r'TOC \h \z \t "Table Caption,1"', 'Right-click and choose Update Field.')

# ================================================================== MAIN MATTER (arabic page numbers)
main = doc.add_section(WD_SECTION.NEW_PAGE)
main.different_first_page_header_footer = False
page_numbers(main, 'decimal', 1)

# ------------------------------------------------------------------ 1 Introduction
chapter('Introduction')
para('This chapter introduces the project. It explains the background of DevOps, gives an overview of the '
     'application that was built, and lists the objectives and the scope of the work.')
h2('1.1 Background')
para('DevOps brings development and operations together so that software can be delivered quickly, safely and '
     'repeatedly. Instead of building, testing and deploying by hand, every step is written as code and run '
     'automatically. This reduces human error, gives fast feedback to developers and makes every release '
     'traceable. Security checks are added to the same automated flow, which is called DevSecOps.')
h2('1.2 Project Overview')
para('The aim of this project was to take a 3-tier application and surround it with the full DevOps toolchain '
     'covered in the course: version control, containerization, orchestration, infrastructure as code, '
     'configuration management, continuous integration and delivery, automated testing, monitoring and '
     'DevSecOps. A small but realistic application was chosen so that the focus stays on the pipeline and the '
     'infrastructure, while still having real users, logins and data.')
para('The Task Manager lets a user sign up, log in, add tasks, view their task list and delete tasks. Passwords '
     'are hashed with bcrypt, sessions use JSON Web Tokens, and all data is stored in PostgreSQL. The backend also '
     'exposes a /health endpoint for probes and a /metrics endpoint for Prometheus, and it writes structured JSON '
     'logs.')
h2('1.3 Objectives')
para('The main objectives of the project are as follows:')
bullets([
    'Manage the source code with Git and GitHub using main, dev and feature branches and pull requests.',
    'Package each tier in its own Docker image using multi-stage builds and non-root users, run all tiers with Docker Compose, and publish the images to Docker Hub.',
    'Run the application on Kubernetes with Deployments, Services, a ConfigMap, a Secret and persistent storage, and demonstrate scaling and self-healing.',
    'Create the AWS infrastructure with Terraform and configure the server with Ansible, with no manual steps on the server.',
    'Build CI/CD pipelines in GitHub Actions and Jenkins that run on every push and pull request and stop on any failure.',
    'Write automated UI tests for the main user flows and run them inside the pipeline.',
    'Monitor CPU, memory, request count, response time and container health with Prometheus and Grafana, with alerts, running separately from the pipeline.',
    'Add security checks at every layer: code, dependencies, secrets, Dockerfiles, images, infrastructure code and the cloud network.',
])
h2('1.4 Scope')
para('The project covers the eight modules given in the project description, and adds extra tools and security '
     'controls beyond the minimum requirements. These extras are listed in Chapter 5.')
bullets([
    ('Module 1', 'Version control with Git and GitHub'),
    ('Module 2', 'Containerization with Docker, Docker Hub and AWS EC2'),
    ('Module 3', 'Orchestration with Kubernetes on Minikube'),
    ('Module 4', 'Infrastructure as code with Terraform and configuration management with Ansible'),
    ('Module 5', 'CI/CD pipelines with GitHub Actions and Jenkins'),
    ('Module 6', 'Automated testing with Playwright, Selenium and Pylenium'),
    ('Module 7', 'Monitoring, alerting and logging with Prometheus, Grafana, Alertmanager and Loki'),
    ('Module 8', 'DevSecOps with SonarQube, Trivy and supporting scanners'),
])

# ------------------------------------------------------------------ 2 Tools
chapter('Tools and Technologies')
para('This chapter describes the tools used in the project, the purpose of each tool and the reason it was '
     'chosen, followed by the development environment.')
h2('2.1 Toolchain')
table(['Area', 'Tool', 'Purpose', 'Why it was chosen'], [
    ['Version control', 'Git, GitHub', 'Source code, branches, pull requests', 'Industry standard; hosts GitHub Actions; free for public repositories'],
    ['Frontend', 'HTML, CSS, JavaScript, Nginx', 'User interface and reverse proxy', 'Small, fast image; Nginx also routes /api to the backend'],
    ['Backend', 'Node.js 22, Express', 'REST API, /health, /metrics', 'Lightweight, easy to containerize, good Prometheus client'],
    ['Database', 'PostgreSQL 16', 'Stores users and tasks', 'Reliable relational database with official images'],
    ['Containers', 'Docker, Docker Compose', 'Package and run the 3 tiers', 'Same environment on every machine; one command starts everything'],
    ['Registry', 'Docker Hub', 'Stores the images', 'Free, simple, works with every platform'],
    ['Orchestration', 'Kubernetes (Minikube, kind)', 'Run, scale and heal containers', 'Minikube for local work, kind for a throwaway cluster inside CI'],
    ['Infrastructure as Code', 'Terraform', 'VPC, subnets, gateway, security group, key pair, EC2', 'Declarative, keeps state, easy to plan and destroy'],
    ['Configuration management', 'Ansible (roles, Vault)', 'Packages, users, firewall, Docker, app deployment', 'Agentless over SSH, idempotent, secrets encrypted with Vault'],
    ['CI/CD', 'GitHub Actions, Jenkins', 'Automated pipelines', 'Actions is managed and free; Jenkins is self-hosted and configured as code'],
    ['Testing', 'Playwright, Selenium, Pylenium, node:test', 'UI and unit tests', 'Playwright is fast and stable; Selenium is the standard; Pylenium simplifies Selenium'],
    ['Monitoring', 'Prometheus, Grafana, Alertmanager, node-exporter, cAdvisor', 'Metrics, dashboards, alerts', 'Open-source standard; Prometheus pulls metrics and Grafana visualises them'],
    ['Logging', 'Loki, Promtail', 'Central logs in Grafana', 'Much lighter than ELK, which needs 4 GB or more of RAM'],
    ['Code quality', 'SonarQube', 'Bugs, code smells, security hotspots, quality gate', 'Required by the course; widely used static analysis'],
    ['Security scanning', 'Trivy, Gitleaks, npm audit, Hadolint, Checkov, ansible-lint', 'Images, secrets, dependencies, Dockerfiles, IaC', 'Free tools that together cover every layer of the project'],
], [1.15, 1.35, 1.6, 1.9], 'Tools, Purpose and Justification',
    'lists every tool used in the project, what it is used for and why it was selected.')
h2('2.2 Development Environment')
para('All work was done on a single laptop. Heavy services were started only when needed, and memory for WSL '
     'and Docker was capped so the machine stayed responsive.')
bullets([
    ('Hardware', 'Lenovo ThinkPad, Intel Core i5-8365U (8 threads), 16 GB RAM, 256 GB SSD.'),
    ('Operating system', 'Windows 11 Pro with WSL 2 (Ubuntu) for Ansible; Docker Desktop for containers.'),
    ('Cloud', 'AWS free-tier eligible t3.micro instance in us-east-1, created and destroyed with Terraform.'),
    ('Editor', 'Visual Studio Code.'),
])

# ------------------------------------------------------------------ 3 Architecture
chapter('System Architecture')
para('This chapter presents the overall architecture of the system, the three application tiers and the '
     'structure of the code repository.')
h2('3.1 Overall Architecture')
figure(os.path.join(ROOT, 'docs', 'architecture.png'), 'Overall System and Pipeline Architecture',
       'shows how a change flows from the developer through the pipelines to Kubernetes and AWS, and how the '
       'separate monitoring stack observes the running application.', width=2.9)
para('A developer pushes code or opens a pull request on GitHub. GitHub Actions and Jenkins both run the same '
     'pipeline. If every stage passes, the images are pushed to Docker Hub and deployed to Kubernetes, and to AWS '
     'EC2 where Terraform created the infrastructure and Ansible configured it. The monitoring stack runs '
     'separately and collects metrics and logs from the application.')
h2('3.2 Application Tiers')
table(['Tier', 'Technology', 'Container', 'Port'], [
    ['Presentation', 'Nginx (unprivileged) serving HTML, CSS and JavaScript', 'taskmanager-frontend', '8080'],
    ['Application', 'Node.js 22 and Express REST API', 'taskmanager-backend', '3000'],
    ['Data', 'PostgreSQL 16 with a persistent volume', 'postgres', '5432'],
], [1.2, 2.6, 1.5, 0.7], 'Application Tiers',
    'gives the technology, container name and port of each tier of the application.')
para('Nginx serves the static files and forwards every /api request to the backend. Only the backend can reach '
     'the database: in Docker Compose the database sits on a private network, and in Kubernetes it is a ClusterIP '
     'service with no external access.')
h2('3.3 Repository Structure')
para('The repository keeps the application, infrastructure, pipelines, tests and monitoring configuration '
     'together, so the whole system can be rebuilt from code:')
code('app/backend                     Express API, Dockerfile, unit tests\n'
     'app/frontend                    Static site, nginx.conf, Dockerfile\n'
     'docker-compose.yml              3-tier application\n'
     'docker-compose.monitoring.yml   Prometheus, Grafana, Alertmanager, Loki, exporters\n'
     'docker-compose.jenkins.yml      Jenkins and SonarQube\n'
     'k8s/                            Namespace, ConfigMap, Secret, PV/PVC, Deployments, HPA\n'
     'terraform/                      AWS infrastructure (writes the Ansible inventory)\n'
     'ansible/                        Roles: common, docker, app, node_exporter; Vault\n'
     '.github/workflows/              GitHub Actions pipeline\n'
     'Jenkinsfile, jenkins/           Jenkins pipeline, image and Configuration as Code\n'
     'tests/                          playwright/, selenium/, pylenium/\n'
     'monitoring/                     Prometheus rules, Grafana dashboard, Loki, Promtail\n'
     'scripts/, docs/                 Helper scripts, architecture, viva notes, screenshots')

# ------------------------------------------------------------------ 4 Implementation
chapter('Implementation')
para('This chapter describes how each of the eight modules was implemented, with the main commands used and '
     'screenshots of the working result.')

# 4.1
h2('4.1 Module 1: Version Control (Git and GitHub)')
para('A public GitHub repository was created for the project. Work follows a simple branching model: main holds '
     'released code, dev is the integration branch, and new work happens on feature branches. A feature branch is '
     'merged into dev through a pull request, and the pull request shows the result of the CI pipeline before '
     'merging. Registry credentials are stored as encrypted GitHub Actions secrets and never in the code. A README '
     'explains how to set up and run every part of the project.')
code('git checkout -b feature/architecture-docs dev\n'
     'git add docs/architecture.md\n'
     'git commit -m "docs: add architecture document and diagram"\n'
     'git push -u origin feature/architecture-docs     # then open a pull request into dev')
figure('fig22-github-repo.png', 'GitHub Repository with Project Files and README')
figure('fig07-branches.png', 'Branches Used in the Project: main, dev and a Feature Branch')
figure('fig06-pull-request.png', 'Pull Request from the Feature Branch into dev with Pipeline Checks')
figure('fig06-pull-request-5.png', 'Pull Request #1 Merged into dev after the Checks')
figure('fig05-github-secret.png', 'Docker Hub Credentials Stored as Encrypted GitHub Actions Secrets')

# 4.2
h2('4.2 Module 2: Containerization (Docker, Docker Hub and AWS EC2)')
para('Each tier runs in its own container. The backend Dockerfile uses a multi-stage build: the first stage '
     'installs only production dependencies, and the second stage copies them into a clean runtime image that runs '
     'as a non-root user. npm and other tools that are not needed at runtime are removed, and the operating system '
     'packages are upgraded. The frontend uses the unprivileged Nginx image, which runs as user 101 on port 8080. '
     'Both images have a HEALTHCHECK.')
para('docker-compose.yml starts all three tiers with one command. The database uses a named volume so data '
     'survives restarts, and it is placed on a private network that only the backend can reach. Secrets are read '
     'from a .env file that is listed in .gitignore. The containers also have resource limits, a read-only '
     'filesystem for the backend and the no-new-privileges option.')
code('docker compose up -d --build\n'
     'docker compose ps\n'
     'docker push mirayeaziz/taskmanager-backend:latest     # done automatically by the pipeline')
figure('fig23-docker-compose.png', 'All Three Tiers Running and Healthy with Docker Compose')
figure('fig01-app-live.png', 'Task Manager Running Locally with a Logged-in User and Tasks')
figure('fig16-dockerhub-images.png', 'Images Published to Docker Hub by the CI/CD Pipeline')
para('The same images were also run in the cloud on an AWS EC2 instance, pulled from Docker Hub by Ansible, as '
     'described in Section 4.4.')

# 4.3
h2('4.3 Module 3: Orchestration (Kubernetes and Minikube)')
para('The application was deployed to a local Minikube cluster in its own namespace. The manifests in the k8s '
     'folder define the following resources:')
bullets([
    ('Deployments', 'frontend (2 replicas), backend (2 replicas) and PostgreSQL (1 replica with the Recreate strategy).'),
    ('Services', 'ClusterIP for the backend and database, and a NodePort (30080) for the frontend.'),
    ('ConfigMap and Secret', 'normal settings in the ConfigMap; the database password and JWT key in a Secret that is created at deploy time from the local .env file, so no real password is stored in Git.'),
    ('Persistent storage', 'a PersistentVolume and PersistentVolumeClaim (1 Gi) so the database keeps its data when the pod is replaced.'),
    ('Health and security', 'readiness and liveness probes, CPU and memory requests and limits, and a securityContext that runs as non-root, drops all Linux capabilities and uses a read-only root filesystem.'),
    ('Autoscaling', 'a HorizontalPodAutoscaler that scales the backend from 2 to 5 pods when CPU goes above 70%.'),
])
code('.\\scripts\\k8s-deploy.ps1\n'
     'kubectl -n taskmanager get pods,svc,pv,pvc\n'
     'kubectl -n taskmanager scale deployment/backend --replicas=4      # scaling\n'
     'kubectl -n taskmanager delete pod <backend-pod>                    # self-healing\n'
     'minikube service frontend -n taskmanager')
figure('fig08-k8s-resources-png.png', 'Kubernetes Pods, Services, PV, PVC, ConfigMap, Secret and HPA')
figure('fig09-k8s-scaling.png', 'Scaling the Backend Deployment from 2 to 4 Replicas')
figure('fig10-k8s-self-healing.png', 'Self-Healing: a Deleted Backend Pod is Replaced Automatically')
figure('fig11-k8s-app.png', 'The Application Served from the Kubernetes Cluster')

# 4.4
h2('4.4 Module 4: Infrastructure as Code and Configuration Management')
h3('4.4.1 Terraform')
para('Terraform creates the whole AWS environment from code in the us-east-1 region: a VPC, two public subnets in '
     'different availability zones, an internet gateway, a route table, a security group, an SSH key pair and a '
     't3.micro EC2 instance running Ubuntu 24.04. The security group allows SSH only from the developer\'s IP '
     'address and HTTP from anywhere. The instance requires IMDSv2 and its disk is encrypted. The SSH key is '
     'generated by Terraform and saved locally, never committed. Terraform also writes the Ansible inventory file '
     'from a template, so the new server\'s IP address flows straight into Ansible.')
code('cd terraform\n'
     'terraform init\n'
     'terraform plan -out tfplan\n'
     'terraform apply tfplan          # 13 resources created\n'
     'terraform destroy               # after the demo, to avoid cost')
figure('fig12-terraform-apply.png', 'Terraform Apply: 13 AWS Resources Created, with Outputs')
figure('fig15-aws-ec2-console.png', 'EC2 Instance Created by Terraform, Running with Status Checks Passed')
h3('4.4.2 Ansible')
para('Ansible configures the server over SSH using four roles:')
bullets([
    ('common', 'installs base packages, creates a deploy user, enables the UFW firewall, disables SSH password login, and enables fail2ban and unattended upgrades.'),
    ('docker', 'installs Docker Engine and the Compose plugin and adds users to the docker group.'),
    ('app', 'writes the production compose file, writes the secrets file from Ansible Vault with 0600 permissions, pulls the images from Docker Hub, starts the app and checks that it is healthy.'),
    ('node_exporter', 'runs node-exporter so the server can be monitored.'),
])
para('The database password and JWT secret are stored in an Ansible Vault file encrypted with AES-256. The vault '
     'password is kept outside the repository.')
code('bash scripts/ansible-run.sh        # runs ansible-playbook playbooks/site.yml')
figure('fig13-ansible-run.png', 'Ansible Playbook Run: ok=18, changed=15, failed=0')
figure('fig14-aws-live-app.png', 'Application Live on AWS EC2, Deployed by Terraform and Ansible')
para('After the screenshots were taken, terraform destroy removed all 13 resources so that no cost continues.')

# 4.5
h2('4.5 Module 5: CI/CD Pipeline (GitHub Actions and Jenkins)')
para('The same pipeline was built twice: once in GitHub Actions (.github/workflows/ci-cd.yml) and once in Jenkins '
     '(Jenkinsfile). Each stage is handled by a dedicated tool, and the pipeline stops as soon as one stage fails.')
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
    ['10', 'UI tests', 'Playwright, Selenium, Pylenium', 'any UI test fails'],
    ['11', 'Push', 'Docker Hub', 'login or push fails (main and dev only)'],
    ['12', 'Deploy', 'kind Kubernetes (Actions), Docker staging (Jenkins)', 'the rollout or smoke test fails'],
], [0.35, 1.3, 2.05, 2.3], 'Pipeline Stages, Tools and Failure Conditions',
    'lists the stages of the pipeline in order, the tool that runs each stage and the condition that stops '
    'the pipeline.', key_col=False)
h3('4.5.1 GitHub Actions')
para('GitHub Actions runs on every push to main, dev and feature branches and on every pull request. SonarQube '
     'runs as a temporary container inside the job, and the deploy stage creates a throwaway Kubernetes cluster '
     'with kind, deploys the manifests with the new image tag, waits for the rollout and runs a smoke test.')
figure('fig20-github-actions-runs.png', 'GitHub Actions Run History')
figure('fig21-github-actions-pipeline.png', 'Successful GitHub Actions Run: Checks, Build, Scan, Test, Push and Deploy')
h3('4.5.2 Jenkins')
para('Jenkins runs in Docker with its plugins, credentials and pipeline job all defined as code (Jenkins '
     'Configuration as Code), so no setup is done by clicking in the UI. It runs as a multibranch pipeline that '
     'checks GitHub every two minutes, because GitHub webhooks cannot reach a laptop without a public address. '
     'Jenkins uses its own SonarQube server and deploys a staging copy of the application.')
figure('fig18a-jenkins-branches.png', 'Jenkins Multibranch Pipeline Created Automatically from Code')
figure('fig18-jenkins-pipeline.png', 'Jenkins Stage View: Build #4 Passed Every Stage')
figure('fig18b-jenkins-graph.png', 'Jenkins Build #4 with Test Results and Trivy Report Saved as Artifacts')

# 4.6
h2('4.6 Module 6: Automated Testing')
para('UI tests cover the main user flows: sign up, log in, a wrong password showing an error, adding tasks, '
     'viewing the list and deleting a task. All selectors use data-testid attributes so that design changes do not '
     'break the tests.')
bullets([
    ('Playwright', 'the main UI test tool (JavaScript), with four tests. It waits for elements automatically, which makes the tests stable.'),
    ('Selenium', 'Python and pytest tests for signup, add, view, delete and wrong login. In Jenkins they use a remote Chrome container.'),
    ('Pylenium', 'a simpler Python wrapper around Selenium that adds one more flow.'),
    ('Unit tests', 'node:test checks of the backend input validation, including an SQL-injection style username.'),
])
para('All the tests run inside the pipeline against the freshly built images. When a test fails, the step returns '
     'a non-zero exit code, the job fails, and the push and deploy stages never run.')
figure('fig27-playwright-tests.png', 'Playwright UI Tests: 4 Passed')
figure('fig28-unit-tests.png', 'Backend Unit Tests: 6 Passed')

# 4.7
h2('4.7 Module 7: Monitoring, Alerting and Logging')
para('Monitoring runs as its own Docker Compose project (docker-compose.monitoring.yml), separate from the '
     'application and from the CI/CD servers, so it keeps working even if a pipeline or deployment fails.')
bullets([
    ('Prometheus', 'scrapes the backend /metrics endpoint, node-exporter (host CPU, memory, disk), cAdvisor (per-container CPU, memory and health), Alertmanager and itself every 15 seconds.'),
    ('Application metrics', 'http_requests_total (request count by route and status), http_request_duration_seconds (response time), tasks_created_total and Node.js process metrics.'),
    ('Grafana', 'the data sources and the "Task Manager - App and Infrastructure" dashboard are provisioned from files and created automatically on start.'),
    ('Alerts', 'AppDown (backend unreachable for 30 s), HighCPU (above 80% for 2 min), HighErrorRate (more than 5% server errors) and SlowResponses (95th percentile above 1 s), routed by Alertmanager.'),
    ('Logging', 'Loki with Promtail collects the JSON logs of every container, viewable in Grafana next to the metrics. Loki was chosen instead of ELK because ELK needs far more memory.'),
])
figure('fig02-prometheus-targets.png', 'Prometheus Targets: All Services UP')
figure('fig03-grafana-dashboard.png', 'Grafana Dashboard with Container and Host Panels')
figure('fig03b-grafana-dashboard.png', 'Grafana Dashboard: Backend Status, Request Rate, Response Time, CPU and Memory')
figure('fig29-alert-firing-prometheus.png', 'Alert Test: the Backend was Stopped and the AppDown Alert Fired')
figure('fig30-alertmanager.png', 'The Firing AppDown Alert Received by Alertmanager')
figure('fig19-grafana-loki-logs.png', 'Centralised Application Logs in Grafana using Loki')

# 4.8
h2('4.8 Module 8: DevSecOps (SonarQube and Trivy)')
para('Security checks are built into both pipelines and cover every layer of the project. SonarQube analyses the '
     'source code for bugs, code smells and security hotspots, and the pipeline waits for its quality gate. Trivy '
     'scans the built images for known vulnerabilities, and the Dockerfiles, Kubernetes manifests and Terraform '
     'code for misconfigurations. These are supported by Gitleaks, npm audit, Hadolint, Checkov and ansible-lint.')
figure('fig17-sonarqube-report.png', 'SonarQube Report: Quality Gate Passed')
figure('fig24-trivy-scan.png', 'Trivy Image Scan of the Backend and Frontend Images after Fixes')
figure('fig25-trivy-config.png', 'Trivy Configuration Scan of Dockerfiles, Kubernetes and Terraform Files')
figure('fig26-security-scans.png', 'Gitleaks Secret Scan, Hadolint and npm audit Results')

# ------------------------------------------------------------------ 5 Results
chapter('Results')
para('This chapter summarises the outcome of each module and lists the additional work done beyond the minimum '
     'requirements.')
h2('5.1 Results by Module')
table(['Module', 'Result'], [
    ['Version control', 'GitHub repository with main, dev and feature branches; pull request #1 merged into dev after the checks passed'],
    ['Containerization', 'Multi-stage, non-root images for frontend and backend; 3 tiers run with Docker Compose; images on Docker Hub'],
    ['Cloud', 'Application deployed on AWS EC2 (t3.micro) and reachable over HTTP; resources destroyed afterwards'],
    ['Orchestration', '5 pods running on Minikube; PV and PVC bound; scaled from 2 to 4 replicas; deleted pod replaced automatically'],
    ['IaC and configuration', 'terraform apply created 13 resources; Ansible run ok=18, changed=15, failed=0'],
    ['CI/CD', 'GitHub Actions pipeline green end to end (3 jobs); Jenkins build #4 passed all 10 stages'],
    ['Testing', 'Playwright 4/4, Selenium 2/2 and unit tests 6/6 passing in both pipelines'],
    ['Monitoring', 'All Prometheus targets UP; Grafana dashboard provisioned; AppDown alert fired when the backend stopped'],
    ['DevSecOps', 'SonarQube quality gate passed; Trivy found CRITICAL vulnerabilities that were fixed; no secrets leaked'],
], [1.6, 4.4], 'Summary of Results',
    'gives the measured result of each module of the project.')
h2('5.2 Additional Work')
para('Beyond the required modules, the following tools and controls were added. Each one is automated and runs '
     'as code.')
table(['Category', 'Additional work'], [
    ['Extra pipeline stages', 'Gitleaks secret scan; npm audit dependency scan; Hadolint Dockerfile lint; Trivy config and Checkov IaC scans; ansible-lint; backend unit tests; Pylenium as a third UI test tool'],
    ['Deployment', 'Automatic deployment to a temporary kind Kubernetes cluster with a smoke test in GitHub Actions; staging deployment with health wait in Jenkins'],
    ['Reports', 'Trivy results uploaded to the GitHub Security tab (SARIF); test results and scan reports saved as pipeline artifacts'],
    ['Container security', 'Non-root users, npm removed from runtime, OS packages upgraded, read-only filesystem, no-new-privileges, resource limits'],
    ['Kubernetes security', 'runAsNonRoot, all capabilities dropped, seccomp RuntimeDefault, no service-account token, Pod Security labels, HPA autoscaling'],
    ['Cloud and server security', 'SSH only from one IP, IMDSv2, encrypted disk, Ansible Vault, UFW firewall, fail2ban, SSH keys only, automatic security updates'],
    ['Observability', 'Alertmanager with 4 alert rules, cAdvisor container metrics, Loki and Promtail logging, node-exporter on the EC2 server'],
    ['Automation', 'Jenkins Configuration as Code, Grafana provisioning as code, Terraform-generated Ansible inventory'],
], [1.6, 4.4], 'Additional Work beyond the Requirements',
    'groups the extra tools and security controls added to the project.')

# ------------------------------------------------------------------ 6 Security
chapter('Security Analysis')
para('This chapter lists the security controls applied at each layer of the system and the security findings '
     'that were discovered and fixed during the project.')
h2('6.1 Security Controls')
table(['Layer', 'Measures'], [
    ['Application code', 'bcrypt password hashing, JWT with 2-hour expiry, input validation, parameterised SQL queries, Helmet security headers, 10 kB request limit, Nginx security headers and Content-Security-Policy, textContent to avoid XSS'],
    ['Source code and secrets', 'SonarQube quality gate, Gitleaks on the full history, .gitignore for .env, keys, state and vault password, GitHub Secrets and Jenkins credentials'],
    ['Dependencies', 'npm audit fails on critical issues; Trivy also scans the libraries inside the images'],
    ['Containers', 'Multi-stage builds, non-root users, npm removed from the runtime image, OS packages upgraded, read-only filesystem, no-new-privileges, resource limits, Hadolint'],
    ['Kubernetes', 'Secret created at deploy time, runAsNonRoot, drop ALL capabilities, readOnlyRootFilesystem, seccomp RuntimeDefault, no service-account token, Pod Security labels, resource limits'],
    ['Infrastructure code', 'Trivy config and Checkov scans; SSH only from one IP; IMDSv2 required; encrypted EBS volume; key pair generated, not committed'],
    ['Server', 'Ansible Vault (AES-256), UFW firewall with default deny, SSH password login disabled, fail2ban, unattended security upgrades'],
    ['Pipeline', 'Least-privilege workflow permissions and failing gates on tests, quality and CRITICAL vulnerabilities'],
], [1.6, 4.4], 'Security Controls by Layer',
    'lists the security measures applied at each layer, from the application code to the pipeline.')
h2('6.2 Findings and Fixes')
bullets([
    ('Critical image vulnerabilities', 'Trivy found CRITICAL vulnerabilities in the first images: one in the copy of npm bundled with the Node.js base image (cross-spawn) and some in OS libraries of the older Nginx base image (brotli, OpenSSL). The pipeline blocked these images. The fix was to remove npm from the runtime image, upgrade OS packages and use the current Nginx base image. After the fix the scan reported no CRITICAL issues.'),
    ('Open outbound rule', 'Trivy config flagged the open outbound rule of the security group. Outbound internet access is needed to download packages and images, so it was documented in the code as an accepted risk, while inbound access stays restricted.'),
    ('Secret scan finding', 'Gitleaks flagged the default login of the temporary SonarQube container used only inside the CI job. It was reviewed and recorded as a false positive, and the workflow was changed to pass it through environment variables instead of the command line.'),
])

# ------------------------------------------------------------------ 7 Challenges
chapter('Challenges and Solutions')
para('This chapter describes the main problems faced during the project and how each one was solved.')
table(['Challenge', 'Solution'], [
    ['Limited laptop memory (16 GB) for Jenkins, SonarQube, Minikube and monitoring at once', 'Capped WSL and Docker at 6 GB, ran heavy services one at a time, used GitHub-hosted runners for the main pipeline, and chose Loki instead of ELK'],
    ['Pipeline blocked by CRITICAL vulnerabilities in base images', 'Upgraded OS packages, removed npm from the runtime image and moved to the current Nginx image'],
    ['Gitleaks false positive on the CI-only SonarQube login', 'Moved the values to environment variables and recorded the reviewed finding in .gitleaksignore'],
    ['Docker Hub login failed in CI', 'Re-created the access token and updated the GitHub secret'],
    ['Running Ansible on Windows', 'Ran Ansible inside WSL Ubuntu and copied the SSH key to the Linux home folder, because Windows drives give every file open permissions'],
    ['Ansible could not find group variables; old output plugin removed in newer Ansible', 'Moved group_vars next to the inventory and switched to the built-in YAML result format'],
    ['node-exporter mount option not supported on Docker Desktop', 'Used a read-only mount without the rslave option'],
    ['Occasionally failing Playwright test', 'Waited for each new task to appear before adding the next one'],
    ['GitHub webhooks cannot reach a local Jenkins', 'Configured Jenkins to poll GitHub every 2 minutes'],
], [2.5, 3.5], 'Challenges and Solutions',
    'pairs each problem met during the project with the solution that was applied.')

# ------------------------------------------------------------------ 8 Conclusion
chapter('Conclusion and Future Work')
h2('8.1 Conclusion')
para('The project met all eight required modules. A single git push now starts a pipeline that scans the code, '
     'builds and scans the images, tests the application in a real browser, publishes the images and deploys them, '
     'and it stops at the first problem. The same application runs locally with Docker Compose, on Kubernetes, and '
     'on AWS infrastructure that is created and configured entirely from code. Monitoring, alerts and logs run '
     'independently of the pipeline.')
para('The most valuable lesson was seeing the security gates catch real critical vulnerabilities before release. '
     'This showed why DevSecOps checks belong inside the pipeline and not after it.')
h2('8.2 Future Work')
bullets([
    'Deploy to a managed Kubernetes service (Amazon EKS) or AWS ECS with Fargate, using Helm charts.',
    'Store Terraform state remotely in S3 with DynamoDB locking for team use.',
    'Send alerts to email or Slack from Alertmanager.',
    'Add an Ingress controller with TLS certificates (cert-manager) and a custom domain.',
    'Add code coverage reporting to SonarQube and load testing with k6.',
    'Use ArgoCD for GitOps-style continuous deployment.',
    'Host a self-managed GitLab server as a mirror of the repository with its own pipeline.',
])

# ------------------------------------------------------------------ References
doc.add_heading('REFERENCES', level=1)
refs = [
    'Docker Inc., "Docker Documentation." [Online]. Available: https://docs.docker.com',
    'The Kubernetes Authors, "Kubernetes Documentation." [Online]. Available: https://kubernetes.io/docs',
    'The Kubernetes Authors, "Minikube Documentation." [Online]. Available: https://minikube.sigs.k8s.io/docs',
    'HashiCorp, "Terraform AWS Provider." [Online]. Available: https://registry.terraform.io/providers/hashicorp/aws',
    'Red Hat, "Ansible Documentation." [Online]. Available: https://docs.ansible.com',
    'GitHub, "GitHub Actions Documentation." [Online]. Available: https://docs.github.com/actions',
    'Jenkins Project, "Jenkins User Handbook." [Online]. Available: https://www.jenkins.io/doc',
    'Microsoft, "Playwright Documentation." [Online]. Available: https://playwright.dev',
    'Selenium Project, "Selenium Documentation." [Online]. Available: https://www.selenium.dev/documentation',
    'Pylenium, "Pylenium Documentation." [Online]. Available: https://docs.pylenium.io',
    'Prometheus Authors, "Prometheus Documentation." [Online]. Available: https://prometheus.io/docs',
    'Grafana Labs, "Grafana and Loki Documentation." [Online]. Available: https://grafana.com/docs',
    'SonarSource, "SonarQube Documentation." [Online]. Available: https://docs.sonarsource.com/sonarqube',
    'Aqua Security, "Trivy Documentation." [Online]. Available: https://trivy.dev',
    'Gitleaks, "Gitleaks." [Online]. Available: https://github.com/gitleaks/gitleaks',
    'OWASP Foundation, "OWASP Top Ten." [Online]. Available: https://owasp.org/www-project-top-ten',
]
for i, ref in enumerate(refs, 1):
    p = para(f'[{i}]  {ref}', align=L, after=4, spacing=1.15)
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.first_line_indent = Inches(-0.4)

doc.save(OUT)
print('Report saved:', OUT)
