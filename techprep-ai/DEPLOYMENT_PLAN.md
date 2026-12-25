# TechPrep AI — Production Deployment Plan

## Architecture Overview

- **Backend:** Python 3.12 · FastAPI · Uvicorn (bound to `127.0.0.1:8000`) · SQLAlchemy 2 · psycopg 3 · PyJWT · Argon2
- **Frontend:** React 18 · Vite 5 · TanStack Query · React Hook Form · Zod · Tailwind CSS (static SPA served by Nginx)
- **Database:** PostgreSQL (seeded via `python -m app.seed.seed_data`)
- **Edge & Security:** Nginx (HTTP/2, TLS 1.2/1.3, HSTS, auth rate limiting, gzip) · Let's Encrypt Certbot · UFW · Fail2Ban
- **Process Management & CI/CD:** `systemd` (`techprep-ai.service`) · GitHub Actions (`.github/workflows/deploy.yml`)

## Production Readiness Status

| Area | Status | Notes |
|------|--------|-------|
| Dependencies (`requirements.txt`) | Ready | Includes `PyJWT==2.8.0`, `uvicorn[standard]==0.27.0`, `psycopg[binary]==3.1.12` |
| Backend RBAC | Ready | `get_admin_user` enforced on write routes (`technologies`, `categories`, `topics`, `questions`); `get_current_active_user` on `bookmarks` and `practice` |
| Frontend RBAC | Ready | `<RequireAdmin>` route guard in `App.tsx`; Create/Edit/Delete buttons hidden for non-admin users |
| Production Cookies & Docs | Ready | `secure=settings.is_production` in `auth.py`; `/api/docs`, `/api/redoc`, `/api/openapi.json` disabled in production |
| Env Config (`config.py`) | Ready | Accepts `ENVIRONMENT` or `ENV`, ignores extra keys, supports `SEED_*` credentials |
| Seed Data (`seed_data.py`) | Ready | Idempotently seeds `admin`/`learner` users + 14 technologies/frameworks, 22 categories, 41 topics, 43 questions, 23 tags |
| Frontend API Base URL | Ready | Uses `import.meta.env.VITE_API_URL \|\| '/v1'` (works same-origin behind Nginx) |
| Deployment Files | Ready | `deploy/nginx/`, `deploy/systemd/`, `deploy/scripts/`, `.env.production.example`, `.github/workflows/deploy.yml` |

## Rollout Phases

1. **Provision VPS & Domain** — Select Oracle Cloud Free Tier (free) or Hetzner CX22 (~€4/mo) + custom domain (Cloudflare/Porkbun/Namecheap) or free DuckDNS subdomain; point `A` records (`@`, `www`) to VPS IP.
2. **Bootstrap Server** — Run `techprep-ai/deploy/scripts/setup_server.sh` (installs packages, PostgreSQL, `.env`, seeds DB, starts systemd, issues Certbot SSL, switches to hardened HTTPS Nginx, enables UFW/Fail2Ban/daily backups).
3. **Smoke-Test Live Site** — Check `GET /health`, learner login (read-only + bookmarks/practice, `403` on writes), admin login (full CRUD), and HTTPS certificate validity.
4. **Enable CI/CD** — Add `SSH_PRIVATE_KEY`, `SERVER_HOST`, and `SERVER_USER` GitHub secrets to automate verify + safe deploy on pushes to `main`.
5. **Ongoing Maintenance** — Monitor `journalctl -u techprep-ai`, Nginx logs, Certbot auto-renewal, `unattended-upgrades`, and daily `pg_dump` backups in `/home/deploy/backups`.

See [`DEPLOYMENT_GUIDE.md`](./DEPLOYMENT_GUIDE.md) for exact step-by-step commands.
