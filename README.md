<img src="assets/banner.svg" width="100%" alt="AppSec and DevSecOps Pipeline. Catch web app flaws before they ship.">
 
[![Security Pipeline](https://github.com/SamerFrangieh/appsec-devsecops-pipeline/actions/workflows/security.yml/badge.svg)](https://github.com/SamerFrangieh/appsec-devsecops-pipeline/actions/workflows/security.yml)
 
I built a small Flask app with 10 security flaws, exploited it, set up a pipeline to scan every push, then fixed the app and proved the attacks no longer work.
 
```mermaid
flowchart LR
    A["Build a<br/>vulnerable app"] --> B["Deploy to<br/>Kubernetes"]
    B --> C["Attack it<br/>Burp Suite"]
    C --> D["Scan every push<br/>GitHub Actions"]
    D --> E["Threat model<br/>and ZAP scan"]
    E --> F["Fix and<br/>retest"]
```
 
## Flaws and fixes
 
| # | Flaw | Where | Fix | Retest result |
|:--|:--|:--|:--|:--|
| 1 | SQL injection | `/search` | Parameterized query | Returns nothing |
| 2 | Stored XSS | `/comments` | Output escaping | Shown as plain text |
| 3 | IDOR | `/profile/<id>` | Ownership check | 403 |
| 4 | Hardcoded secret key | Session cookie | Random key, or `SECRET_KEY` from the environment | Old forged cookie rejected |
| 5 | CSRF | `/change-email` | Per-session token | 400 |
| 6 | Weak, plaintext passwords | Login | Hashing, random admin password | `admin`/`admin` rejected |
| 7 | Unrestricted file upload | `/upload` | Extension allowlist, safe filenames, 2 MB limit | HTML file rejected |
| 8 | Verbose errors | `/crash`, debug mode | Debug off, route removed | 404 |
| 9 | Outdated base image | `Dockerfile` | `python:3.11-slim` to `python:3.13-slim` | See [accepted risks](#accepted-risks) |
| 10 | Reflected XSS | `/greet` | Output escaping | Shown as plain text |
 
**Proof:** the numbered files in [`evidence/`](evidence/) show the original attacks. [`after-fixes.txt`](evidence/after-fixes.txt) shows the same kinds of attacks failing, and [`retest.sh`](retest.sh) reruns most of them.
 
## The pipeline
 
Every push runs three scanners in [GitHub Actions](.github/workflows/security.yml). Any finding that hasn't been reviewed fails the build.
 
| Scanner | Checks |
|:--|:--|
| Semgrep | Risky patterns in the source code |
| Gitleaks | Secrets in the current files |
| Trivy | Known HIGH and CRITICAL vulnerabilities in the container image |
 
I ran OWASP ZAP by hand against the live app. The first full scan flagged SQL injection, XSS and missing CSRF tokens. After the fixes, it reported 0 failures, 137 passes and 6 header and cookie warnings ([before](evidence/zap-full-report.html), [after](evidence/zap-after-report.html)).
 
## What I learned
 
**Scanners miss a lot.**
- Semgrep caught debug mode but not the SQL injection or the hardcoded key.
- Gitleaks missed the key too, because `dev123` doesn't look like a real secret.
- ZAP never found the login, profile or upload pages, because nothing links to them. I found those flaws by testing manually.
 
**Not every finding can be fixed.** Some need a documented decision instead.
 
## Accepted risks
 
- **Debian packages:** moving to a newer base image didn't lower the number of HIGH findings (53 before, 54 after). Debian had no patches available for them, so they're listed in [`.trivyignore`](.trivyignore) and need rechecking as patches come out.
- **setuptools:** Trivy reports an old version, but the installed one is patched. The old entry likely comes from a component list bundled with pip.
- **Semgrep:** I suppressed two findings about how Flask starts. The app has to listen on all interfaces to work in a container, and Flask's development server is fine for a local lab.
 
## Known limits
 
This is a local lab, not a production app. It uses Flask's development server, the container runs as root, login has no rate limiting, uploads are checked by extension only, and `sam` / `sam123` is a deliberate demo login.
 
## Run it
 
With Docker:
 
```bash
docker build -t appsec-lab:v2 .
docker run --rm -p 127.0.0.1:5000:5000 appsec-lab:v2
```
 
Or on Kubernetes with [kind](https://kind.sigs.k8s.io/):
 
```bash
docker build -t appsec-lab:v2 .
kind create cluster --name appsec-lab
kind load docker-image appsec-lab:v2 --name appsec-lab
kubectl apply -f deployment.yaml -f service.yaml
kubectl rollout status deployment/appsec-lab
kubectl port-forward svc/appsec-lab-service 5000:5000
```
 
Open `http://localhost:5000`, then run `bash retest.sh` in a second terminal.
 
## More
 
- [Threat model](THREAT_MODEL.md) of the original, vulnerable version
- **Next:** add an AI chatbot, attack it with prompt injection, then defend it
