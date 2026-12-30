# Threat Model — AppSec DevSecOps Lab

```mermaid
flowchart TB
    Attacker((Attacker))
    Browser[Victim's Browser]
    App[Flask App<br/>app.py]
    DB[(lab.db<br/>SQLite)]
    Uploads[uploads/ folder]

    subgraph Trust Boundary: Public Internet
        Attacker
        Browser
    end

    subgraph Trust Boundary: Kubernetes Pod
        App
        DB
        Uploads
    end

    Attacker -- "SQLi, IDOR, reflected XSS\n(direct requests)" --> App
    Attacker -- "CSRF payload, stored/upload XSS\n(via victim's browser)" --> Browser
    Browser -- "forged/XSS requests\n(carries session cookie)" --> App
    App -- "raw SQL queries" --> DB
    App -- "unvalidated writes" --> Uploads
    App -- "signs session cookie\nwith hardcoded secret" --> Browser
```

## Assets
- `lab.db` — user credentials (plaintext), emails
- Session cookies — signed with a hardcoded, guessable secret
- `uploads/` — arbitrary attacker-controlled files served back to users

## Trust boundaries
1. **Public internet → Flask app**: anything crossing this boundary is attacker-controlled input (query params, form fields, uploaded files, cookies)
2. **App → database**: queries built from unsanitized input cross into a boundary that should never trust the app layer blindly

## Entry points mapped to flaws
| Entry point | Flaw |
|---|---|
| `/search?q=` | SQL injection |
| `/comments` | Stored XSS |
| `/profile/<id>` | IDOR |
| Session cookie | Hardcoded secret key |
| `/change-email` | CSRF |
| `setup_db()` | Weak passwords |
| `/upload`, `/uploads/<file>` | Unrestricted file upload |
| `/crash`, debug mode | Verbose errors |
| `python:3.11-slim` | Old base image |
| `/greet?name=` | Reflected XSS |
