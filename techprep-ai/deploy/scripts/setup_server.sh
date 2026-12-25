#!/usr/bin/env bash
set -euo pipefail

# Automated Ubuntu 22.04 / 24.04 VPS setup for TechPrep AI
# Usage (as root or sudo):
#   sudo bash setup_server.sh <DOMAIN> <CERTBOT_EMAIL> <GIT_REPO_URL> <DB_PASSWORD>
#
# Example:
#   sudo bash setup_server.sh techprep-ai.com admin@techprep-ai.com https://github.com/you/techprep-ai.git "StrongDbPass123!"

DOMAIN="${1:?Usage: $0 <DOMAIN> <CERTBOT_EMAIL> <GIT_REPO_URL> <DB_PASSWORD>}"
EMAIL="${2:?Usage: $0 <DOMAIN> <CERTBOT_EMAIL> <GIT_REPO_URL> <DB_PASSWORD>}"
REPO_URL="${3:?Usage: $0 <DOMAIN> <CERTBOT_EMAIL> <GIT_REPO_URL> <DB_PASSWORD>}"
DB_PASSWORD="${4:?Usage: $0 <DOMAIN> <CERTBOT_EMAIL> <GIT_REPO_URL> <DB_PASSWORD>}"

DEPLOY_USER="deploy"
APP_ROOT="/home/$DEPLOY_USER/techprep-ai"
APP_DIR="$APP_ROOT/techprep-ai"
WEB_ROOT="/var/www/techprep-ai/frontend"

echo "==> 1/9 Updating system packages and installing dependencies..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -y && apt-get upgrade -y
apt-get install -y \
  software-properties-common \
  postgresql postgresql-contrib \
  nginx certbot python3-certbot-nginx \
  git curl build-essential libpq-dev \
  ufw fail2ban

# Ensure Python 3.12 is available (Ubuntu 22.04 needs deadsnakes PPA; 24.04 ships it)
if ! command -v python3.12 >/dev/null 2>&1; then
  add-apt-repository -y ppa:deadsnakes/ppa
  apt-get update -y
  apt-get install -y python3.12 python3.12-venv python3.12-dev
else
  apt-get install -y python3.12-venv python3.12-dev
fi

# Node.js 20 LTS
if ! command -v node >/dev/null 2>&1 || [[ "$(node -v | sed 's/v//' | cut -d. -f1)" -lt 20 ]]; then
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
  apt-get install -y nodejs
fi

echo "==> 2/9 Creating deploy user..."
if ! id "$DEPLOY_USER" >/dev/null 2>&1; then
  adduser --disabled-password --gecos "" --home "/home/$DEPLOY_USER" "$DEPLOY_USER"
fi
cat > /etc/sudoers.d/techprep-deploy <<EOF
${DEPLOY_USER} ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart techprep-ai, /usr/bin/systemctl reload nginx, /bin/rm -rf /var/www/techprep-ai/*, /bin/cp -r *, /bin/mkdir -p /var/www/techprep-ai/*, /bin/chown -R www-data:www-data /var/www/techprep-ai
EOF
chmod 440 /etc/sudoers.d/techprep-deploy

echo "==> 3/9 Configuring PostgreSQL..."
systemctl enable --now postgresql
sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname = 'techprep'" | grep -q 1 || \
  sudo -u postgres psql -c "CREATE USER techprep WITH PASSWORD '${DB_PASSWORD}';"
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname = 'techprep_ai'" | grep -q 1 || \
  sudo -u postgres psql -c "CREATE DATABASE techprep_ai OWNER techprep;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE techprep_ai TO techprep;"

echo "==> 4/9 Cloning/updating repository..."
if [[ ! -d "$APP_ROOT/.git" ]]; then
  sudo -u "$DEPLOY_USER" git clone "$REPO_URL" "$APP_ROOT"
else
  sudo -u "$DEPLOY_USER" git -C "$APP_ROOT" pull --ff-only
fi

echo "==> 5/9 Setting up backend virtualenv and .env..."
sudo -u "$DEPLOY_USER" python3.12 -m venv "$APP_DIR/backend/.venv"
sudo -u "$DEPLOY_USER" "$APP_DIR/backend/.venv/bin/pip" install --upgrade pip
sudo -u "$DEPLOY_USER" "$APP_DIR/backend/.venv/bin/pip" install -r "$APP_DIR/backend/requirements.txt"

if [[ ! -f "$APP_DIR/backend/.env" ]]; then
  JWT_SECRET="$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  ADMIN_PASS="$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(16))')"
  LEARNER_PASS="$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(16))')"
  cat > "$APP_DIR/backend/.env" <<EOF
APP_NAME=TechPrep AI
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=production
HOST=127.0.0.1
PORT=8000
RELOAD=False
JWT_SECRET_KEY=${JWT_SECRET}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ARGON2_MEMORY_COST=65536
ARGON2_TIME_COST=3
ARGON2_PARALLELISM=2
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=techprep
POSTGRES_PASSWORD=${DB_PASSWORD}
POSTGRES_DB=techprep_ai
DATABASE_URL=postgresql+psycopg://techprep:${DB_PASSWORD}@localhost:5432/techprep_ai
BACKEND_CORS_ORIGINS=https://${DOMAIN},https://www.${DOMAIN}
ALLOWED_HOSTS=${DOMAIN},www.${DOMAIN}
SEED_ADMIN_EMAIL=admin@${DOMAIN}
SEED_ADMIN_PASSWORD=${ADMIN_PASS}
SEED_LEARNER_EMAIL=learner@${DOMAIN}
SEED_LEARNER_PASSWORD=${LEARNER_PASS}
EOF
  chown "$DEPLOY_USER:$DEPLOY_USER" "$APP_DIR/backend/.env"
  chmod 600 "$APP_DIR/backend/.env"
  echo "Generated initial credentials saved in $APP_DIR/backend/.env"
  echo "  Admin:   admin@${DOMAIN} / ${ADMIN_PASS}"
  echo "  Learner: learner@${DOMAIN} / ${LEARNER_PASS}"
fi

echo "==> 6/9 Creating tables and seeding initial data..."
sudo -u "$DEPLOY_USER" bash -c "cd '$APP_DIR/backend' && .venv/bin/python -m app.seed.seed_data"

echo "==> 7/9 Installing systemd service..."
cp "$APP_DIR/deploy/systemd/techprep-ai.service" /etc/systemd/system/techprep-ai.service
systemctl daemon-reload
systemctl enable --now techprep-ai

echo "==> 8/9 Building frontend and configuring Nginx + SSL..."
sudo -u "$DEPLOY_USER" bash -c "cd '$APP_DIR/frontend' && npm ci && npm run build"
mkdir -p "$WEB_ROOT"
rm -rf "${WEB_ROOT:?}"/*
cp -r "$APP_DIR/frontend/dist/"* "$WEB_ROOT/"
chown -R www-data:www-data /var/www/techprep-ai

# Start with HTTP-only config so nginx -t passes before certificates exist
sed "s/YOUR_DOMAIN/${DOMAIN}/g" "$APP_DIR/deploy/nginx/techprep-ai.http.conf" > /etc/nginx/sites-available/techprep-ai
ln -sf /etc/nginx/sites-available/techprep-ai /etc/nginx/sites-enabled/techprep-ai
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl enable --now nginx
systemctl reload nginx

# Obtain Let's Encrypt certificate
certbot certonly --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos -m "$EMAIL"

# Switch to full HTTPS config with security headers + rate limiting
sed "s/YOUR_DOMAIN/${DOMAIN}/g" "$APP_DIR/deploy/nginx/techprep-ai.conf" > /etc/nginx/sites-available/techprep-ai
nginx -t
systemctl reload nginx
systemctl enable --now certbot.timer

echo "==> 9/9 Enabling UFW firewall, Fail2Ban, and daily DB backups..."
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
systemctl enable --now fail2ban

install -m 755 -o "$DEPLOY_USER" -g "$DEPLOY_USER" "$APP_DIR/deploy/scripts/backup_db.sh" "/home/$DEPLOY_USER/backup_db.sh"
sudo -u "$DEPLOY_USER" bash -c '(crontab -l 2>/dev/null | grep -v backup_db.sh; echo "0 2 * * * /home/deploy/backup_db.sh >> /home/deploy/backup.log 2>&1") | crontab -'

echo "============================================================"
echo "Deployment complete!"
echo "  Site:   https://${DOMAIN}"
echo "  API:    https://${DOMAIN}/v1"
echo "  Health: https://${DOMAIN}/health"
echo "  Env:    $APP_DIR/backend/.env"
echo "============================================================"
