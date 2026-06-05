# Deployment Guide

**Business Data Formatter & Report Generator** — deploy on Streamlit Cloud, Render, or Docker.

---

## 1. Deployment Architecture

```mermaid
flowchart TB
    subgraph clients [Users]
        Browser[Web Browser]
    end

    subgraph platforms [Deployment Targets]
        SC[Streamlit Cloud]
        R[Render Web Service]
        D[Docker / docker-compose]
    end

    subgraph app [Application Container]
        ST[Streamlit Server :8501]
        APP[streamlit_app.py]
        CORE[core + services]
        VOL[(output/ volume)]
    end

    Browser --> SC
    Browser --> R
    Browser --> D
    SC --> ST
    R --> ST
    D --> ST
    ST --> APP --> CORE
    CORE --> VOL
```

| Target | Best for | Persistent storage | Cost |
|--------|----------|-------------------|------|
| **Streamlit Cloud** | MVP, demos, quick share | Ephemeral (session) | Free tier |
| **Render** | Always-on URL, disk mount | 1GB disk (Blueprint) | Free / paid |
| **Docker** | On-prem, AWS ECS, Azure, GCP | Volume bind / cloud disk | Your infra |

**Entry point (all platforms):** `streamlit_app.py` (repo root)

---

## 2. Prerequisites

| Item | Version |
|------|---------|
| Python | 3.10+ (3.12 recommended) |
| Git | Latest |
| Docker | 24+ (optional) |
| Render account | For Render deploy |
| Streamlit Cloud account | GitHub linked |

---

## 3. Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | Business Data Formatter… | UI title |
| `MAX_FILE_SIZE_MB` | 10 | Upload size cap |
| `MAX_ROWS` | 100000 | Row limit |
| `MAX_COLUMNS` | 100 | Column limit |
| `PREVIEW_ROWS` | 100 | UI preview rows |
| `SESSION_TTL_HOURS` | 24 | Temp cleanup TTL |
| `OUTPUT_DIR` | output | Session file storage |
| `PORT` | 8501 | Set by Render (do not hardcode) |

Copy `.env.example` → `.env` for local/Docker Compose.

---

## 4. Docker Deployment

### 4.1 Build & run

```bash
docker build -t business-data-formatter:latest .
docker run -p 8501:8501 -v bdf-output:/app/output business-data-formatter:latest
```

Open: http://localhost:8501

### 4.2 Docker Compose (recommended local prod test)

```bash
cp .env.example .env
docker compose up --build
```

### 4.3 Image details

- Base: `python:3.12-slim-bookworm`
- Non-root user: `appuser` (UID 1000)
- Health check: `/_stcore/health`
- Writable: `/app/output`, `/tmp/matplotlib`

### 4.4 Push to registry (CI/CD)

```bash
docker tag business-data-formatter:latest ghcr.io/<org>/business-data-formatter:1.0.0
docker push ghcr.io/<org>/business-data-formatter:1.0.0
```

---

## 5. Render Deployment

### 5.1 Blueprint (automatic)

1. Push repo to GitHub
2. [Render Dashboard](https://dashboard.render.com) → **New** → **Blueprint**
3. Connect repository — Render reads `render.yaml`
4. Deploy **business-data-formatter** web service

### 5.2 Manual web service

| Setting | Value |
|---------|-------|
| Environment | Docker |
| Dockerfile path | `./Dockerfile` |
| Health check path | `/_stcore/health` |
| Disk mount | `/app/output` (1 GB) |

### 5.3 Environment variables (Render UI)

Set the same keys as `.env.example`. **Do not** set `PORT` — Render injects it.

### 5.4 Notes

- Free tier: cold starts after idle
- Persistent uploads: enable disk in `render.yaml` (included)
- Custom domain: Render → Settings → Custom Domains

---

## 6. Streamlit Cloud Deployment

### 6.1 Steps

1. Push code to **GitHub** (public or private repo)
2. [share.streamlit.io](https://share.streamlit.io) → **Create app**
3. Repository + branch select karein
4. **Main file path:** `streamlit_app.py`
5. **App URL** choose karein → Deploy

### 6.2 Advanced settings

| Setting | Value |
|---------|-------|
| Python version | 3.12 |
| Requirements file | `requirements.txt` |

### 6.3 Secrets (optional)

App → **Settings** → **Secrets** — TOML format (see `.streamlit/secrets.toml.example`).

Prefer **Environment variables** in Cloud for:

```toml
MAX_FILE_SIZE_MB = "10"
MAX_ROWS = "100000"
OUTPUT_DIR = "output"
```

### 6.4 Limitations

- Filesystem **ephemeral** — restart par `output/` clear ho sakta hai
- `maxUploadSize` → `.streamlit/config.toml` (10 MB)
- Heavy PDF/chart workloads: Render Docker ya dedicated VM prefer karein

---

## 7. CI/CD Recommendations

### 7.1 Existing pipeline

| Workflow | Trigger | Action |
|----------|---------|--------|
| `tests.yml` (fast) | PR / push | pytest fast suite |
| `tests.yml` (nightly) | cron | performance tests |

### 7.2 Recommended additions

| Workflow | When | Action |
|----------|------|--------|
| **docker-build.yml** | PR + tag `v*` | Build image, smoke test health |
| **deploy-render.yml** | tag `v*` (manual) | Render deploy hook |
| **streamlit-cloud** | Git push `main` | Auto-deploy (built-in) |

### 7.3 Branch strategy

```text
main     → production (Streamlit Cloud / Render)
develop  → staging Render preview (optional second service)
feature/* → PR → CI tests only
```

### 7.4 Release checklist

- [ ] `pytest -m "not performance and not slow"` green
- [ ] `docker build` succeeds
- [ ] `docker compose up` health check passes
- [ ] Env vars set on target platform
- [ ] UAT checklist (`docs/uat_checklist.md`) signed

---

## 8. Security Best Practices

### 8.1 Application

| Practice | Implementation |
|----------|----------------|
| File type allowlist | `.csv`, `.xlsx` only |
| Size limits | `MAX_FILE_SIZE_MB` + Streamlit `maxUploadSize` |
| Path traversal | UUID sessions + `resolve_safe_path` |
| Filename sanitization | `sanitize_filename()` |
| No secrets in git | `.env` gitignored, use platform secrets |
| XSRF | `enableXsrfProtection=true` |

### 8.2 Docker

| Practice | Implementation |
|----------|----------------|
| Non-root container | `USER appuser` |
| Minimal base image | `python:3.12-slim` |
| No dev deps in image | production `requirements.txt` only |
| `.dockerignore` | excludes tests, `.env`, `.git` |
| Health checks | Dockerfile + compose |

### 8.3 Platform

| Practice | Action |
|----------|--------|
| HTTPS | Enabled by default on Streamlit Cloud / Render |
| Secrets rotation | Rotate API keys quarterly |
| Access control | Private repo + Streamlit auth (Teams) |
| Resource limits | Cap rows/columns to prevent DoS |
| Logging | No PII in logs; review `output/` retention |

### 8.4 Data privacy

- Uploaded files stay in `output/{session_uuid}/`
- Enable `SESSION_TTL_HOURS` cleanup on startup
- For GDPR: document data deletion on session end
- Production: consider encrypted volume + DPA with host

---

## 9. Troubleshooting

| Issue | Fix |
|-------|-----|
| Module not found | Ensure `streamlit_app.py` is main file; PYTHONPATH includes `src` |
| Matplotlib permission error | `MPLCONFIGDIR=/tmp/matplotlib` (set in Dockerfile) |
| Upload too large | Align `maxUploadSize` and `MAX_FILE_SIZE_MB` |
| Render health check fail | Wait 40s start period; verify `/_stcore/health` |
| Empty output after restart | Expected on Streamlit Cloud — use Render disk or S3 (future) |

---

## 10. Quick Reference

```bash
# Local Streamlit
pip install -r requirements.txt
streamlit run streamlit_app.py

# Docker Compose
docker compose up --build

# Tests before deploy
pytest -m "not performance and not slow" -q
```

---

## 11. Production Hardening (Phase 2)

- Object storage (S3) for `output/`
- Redis session store for multi-instance
- OAuth / SSO (Streamlit Teams, Auth0)
- WAF + rate limiting at reverse proxy
- Centralized logging (Datadog, CloudWatch)
