# TechPrep AI — Open Source Live Deployment Guide

Deploy **TechPrep AI** (FastAPI + React/Vite + PostgreSQL) to production using **100% open-source tools**: Ubuntu Linux, Nginx, systemd, PostgreSQL, Let's Encrypt (Certbot), UFW, Fail2Ban, and GitHub Actions.

All ready-to-use deployment files live in [`techprep-ai/deploy/`](./deploy/) and [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml).

---

## Step 1: Pick a VPS & Domain (Free / Low-Cost Options)

### 1.1 VPS Options

| Provider | Tier / Plan | Specs | Cost | Notes |
|----------|-------------|-------|------|-------|
| **Oracle Cloud Free Tier** | Always Free Ampere A1 | Up to 4 OCPU, 24 GB RAM | **\$0/mo** | Best free option (card required for verification; arm64 Ubuntu 22.04/24.04) |
| **Hetzner Cloud** | CX22 | 2 vCPU, 4 GB RAM, 40 GB SSD | ~€4/mo | Very reliable & fast |
| **DigitalOcean** | Basic Droplet | 2 vCPU, 2–4 GB RAM | \$12–24/mo | Simple UI, great docs |
| **AWS EC2 / Lightsail** | Free Tier `t2.micro` / `t3.micro` | 1–2 vCPU, 1 GB RAM | \$0 (12 mo) | Small RAM; add 2 GB swap before `npm run build` |

### 1.2 Domain Options

| Option | Cost | Best For |
|--------|------|----------|
| **Cloudflare Registrar / Porkbun / Namecheap** | ~\$8–12/yr (`.com`, `.dev`, `.tech`, `.xyz`) | Professional custom domain (recommended) |
| **DuckDNS / FreeDNS** | **\$0** | Quick live subdomain (e.g., `techprep-ai.duckdns.org`) with free Let's Encrypt SSL |

### 1.3 Point DNS to Your VPS IP

| Type | Name | Value | TTL |
|------|------|-------|-----|
| `A` | `@` | `<YOUR_VPS_IP>` | 300 |
| `A` | `www` | `<YOUR_VPS_IP>` | 300 |

Verify propagation before running Certbot:

```bash
dig +short your-domain.com
```

---

## Step 2: Push Latest Code to GitHub

From your local machine:

```powershell
git add .
git commit -m "Prepare TechPrep AI for production deployment"
git push origin main
```

Your repository is: `https://github.com/aravind-ken/Tech_Prep.git`

---

## Step 3: One-Command Automated Server Setup (Recommended)

SSH into your fresh Ubuntu 22.04 / 24.04 VPS as `root` (or a `sudo` user):

```bash
ssh root@<YOUR_VPS_IP>
```

Download and run the automated setup script from your repo:

```bash
curl -fsSL https://raw.githubusercontent.com/aravind-ken/Tech_Prep/main/techprep-ai/deploy/scripts/setup_server.sh -o setup_server.sh
sudo bash setup_server.sh your-domain.com admin@your-domain.com https://github.com/aravind-ken/Tech_Prep.git "REPLACE_WITH_STRONG_DB_PASSWORD"
```

What `setup_server.sh` automatically configures:
1. Installs Python 3.12, Node.js 20 LTS, PostgreSQL, Nginx, Certbot, UFW, and Fail2Ban.
2. Creates a non-root `deploy` user with scoped passwordless sudo for safe CI/CD reloads.
3. Creates PostgreSQL role `techprep` and database `techprep_ai`.
4. Clones `https://github.com/aravind-ken/Tech_Prep.git` into `/home/deploy/techprep-ai`.
5. Installs backend deps from `requirements.txt` (includes `PyJWT`, `uvicorn[standard]`, `psycopg[binary]`, `argon2-cffi`).
6. Generates a production `.env` with random `JWT_SECRET_KEY`, `SEED_ADMIN_PASSWORD`, and `SEED_LEARNER_PASSWORD` (printed once and saved in `/home/deploy/techprep-ai/techprep-ai/backend/.env` with `chmod 600`).
7. Runs `python -m app.seed.seed_data` to create all tables, seed the 14 technologies/frameworks & 43 questions, and create the initial **admin** and **learner** users.
8. Installs and starts `techprep-ai.service` via `systemd` on `127.0.0.1:8000`.
9. Builds the React frontend (`npm ci && npm run build`), deploys to `/var/www/techprep-ai/frontend`, starts Nginx with **HTTP-only** config first (`techprep-ai.http.conf`), issues a free Let's Encrypt certificate via Certbot, and then swaps to the **full HTTPS** config (`techprep-ai.conf`) with HSTS, rate limiting on `/v1/auth/login` & `/v1/auth/register`, gzip, and SPA fallback.
10. Enables UFW (`22`, `80`, `443` only), Fail2Ban, Certbot auto-renewal timer, and daily PostgreSQL backups via cron (`0 2 * * *`).

---

## Step 4: Verify Live Deployment

### 4.1 Health & Frontend
```bash
curl -I https://your-domain.com/health
# Expect: HTTP/2 200
```
Open `https://your-domain.com` in your browser.

### 4.2 Verify RBAC (Admin vs Learner)
```bash
# 1. Learner login (expect 200)
curl -X POST https://your-domain.com/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"learner@your-domain.com","password":"<LEARNER_PASSWORD>"}'

# 2. Learner tries to create a question (expect 403 Forbidden)
curl -X POST https://your-domain.com/v1/questions \
  -H "Authorization: Bearer <LEARNER_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"topic_id":"00000000-0000-0000-0000-000000000000","question":"test"}'

# 3. Admin login (expect 200)
curl -X POST https://your-domain.com/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@your-domain.com","password":"<ADMIN_PASSWORD>"}'

# 4. In browser:
#    - Learner account: NO Create/Edit/Archive buttons visible; CAN bookmark & practice.
#    - Admin account: Create/Edit/Archive controls visible and working.
```

---

## Step 5: Enable Automatic CI/CD (GitHub Actions)

Add these secrets in GitHub (**Repo → Settings → Secrets and variables → Actions**):

| Secret | Value |
|--------|-------|
| `SSH_PRIVATE_KEY` | Private SSH key matching `/home/deploy/.ssh/authorized_keys` on the VPS |
| `SERVER_HOST` | Your VPS IP or domain |
| `SERVER_USER` | `deploy` |

Every push to `main` runs `.github/workflows/deploy.yml`:
1. Verifies backend syntax & imports and runs frontend `type-check` + `build`.
2. Syncs code to the VPS using safe `rsync` excludes (`.env`, `.venv/`, `node_modules/`, `dist/`, `backups/` are never overwritten).
3. Installs updated deps, runs idempotent `python -m app.seed.seed_data`, restarts `techprep-ai`, builds frontend with rollback backup at `/var/www/techprep-ai/frontend-backup`, and reloads Nginx.

---

## Step 6: Logs, Backups & Rollback

### View logs
```bash
sudo journalctl -u techprep-ai -f
sudo tail -f /var/log/nginx/error.log
```

### Restore a database backup
```bash
gunzip -c /home/deploy/backups/techprep_YYYY-MM-DD_HH-MM.sql.gz | sudo -u postgres psql -d techprep_ai
```

### Roll back frontend
```bash
sudo rm -rf /var/www/techprep-ai/frontend/*
sudo cp -r /var/www/techprep-ai/frontend-backup/* /var/www/techprep-ai/frontend/
sudo systemctl reload nginx
```

### Roll back backend
```bash
sudo systemctl stop techprep-ai
cd /home/deploy/techprep-ai
git checkout <previous-commit>
cd techprep-ai/backend && source .venv/bin/activate && pip install -r requirements.txt
sudo systemctl start techprep-ai
```

---

## Deployment Files Reference

| File | Purpose |
|------|---------|
| [`deploy/scripts/setup_server.sh`](./deploy/scripts/setup_server.sh) | One-command Ubuntu VPS bootstrap |
| [`deploy/nginx/techprep-ai.http.conf`](./deploy/nginx/techprep-ai.http.conf) | Initial HTTP Nginx config (before Certbot) |
| [`deploy/nginx/techprep-ai.conf`](./deploy/nginx/techprep-ai.conf) | Full HTTPS Nginx config (after Certbot) with rate limiting & headers |
| [`deploy/systemd/techprep-ai.service`](./deploy/systemd/techprep-ai.service) | Hardened systemd unit for FastAPI/Uvicorn |
| [`deploy/scripts/backup_db.sh`](./deploy/scripts/backup_db.sh) | Daily compressed PostgreSQL backup (7-day retention) |
| [`backend/.env.production.example`](./backend/.env.production.example) | Backend production env template |
| [`frontend/.env.production.example`](./frontend/.env.production.example) | Frontend production env template (`VITE_API_URL=/v1`) |
| [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml) | GitHub Actions verify + safe VPS deploy |
