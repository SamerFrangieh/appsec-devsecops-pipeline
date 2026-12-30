<img src="assets/banner.svg" width="100%" alt="AppSec and DevSecOps Pipeline. Catch web app flaws before they ship.">

The goal is to take a small web app through the whole security lifecycle: model the threats, attack it, fix what I find, then make a pipeline catch the same kinds of flaws automatically.

> [!NOTE]
> This repo is at the planning stage. There's no app or pipeline here yet, and I'll check items off as they land.

## The plan

```mermaid
flowchart LR
    A["Flask app<br/>in a container"] --> B["Threat model<br/>STRIDE"]
    B --> C["Pentest<br/>Burp Suite"]
    C --> D["Fix and<br/>write it up"]
    D --> E["GitHub Actions<br/>scan every change"]
    E --> F["Kubernetes"]
```

- [ ] Build a containerized Flask app and run it on Kubernetes
- [ ] Threat-model it with STRIDE
- [ ] Pentest it with Burp Suite and document each finding
- [ ] Fix the findings
- [ ] Add a GitHub Actions pipeline that checks every change

## What the pipeline will check

| Check | Tool | Looks for |
|:--|:--|:--|
| Code | Semgrep | Risky patterns in the source |
| Running app | OWASP ZAP | Flaws you only see when the app responds |
| Container | Trivy | Known vulnerabilities in images and packages |
| Secrets | Secret scanning | Keys and passwords committed by mistake |
