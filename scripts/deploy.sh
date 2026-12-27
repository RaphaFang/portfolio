#!/usr/bin/env bash
# Runs on the server, after git pull. Started by .github/workflows/deploy.yml, and works by hand too.
set -euo pipefail
cd "$(dirname "$0")/.."

# --remove-orphans also stops containers of services that were renamed or taken out
docker compose --profile web up -d --build --remove-orphans --wait --wait-timeout 180

# Caddy keeps reading the old Caddyfile after git pull, until its container is made again
if ! docker compose --profile web exec -T web cat /etc/caddy/Caddyfile | cmp -s - Caddyfile; then
  docker compose --profile web up -d --no-deps --force-recreate web
fi

docker image prune -f
docker builder prune -af
echo "Online: $(git log -1 --format='%h %s')"
