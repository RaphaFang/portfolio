#!/bin/bash
# Builds the site on this computer and sends it to the server over SSH. The server needs only Docker, no source code.
#
#   scripts/deploy.sh admin@SERVER        only the site, not open to the internet yet
#   scripts/deploy.sh admin@SERVER web    also Caddy with HTTPS. The domain must already point to the server.
#
# The version before stays on the server as portfolio-app:previous. To go back, run there, in ~/project:
#   docker tag portfolio-app:previous portfolio-app:latest && docker compose up -d --no-build app
set -euo pipefail
server=${1:?Usage: scripts/deploy.sh admin@SERVER [web]}
case ${2:-} in "") profile="" ;; web) profile="--profile web" ;; *) echo "The second word can only be: web"; exit 1 ;; esac
cd "$(dirname "$0")/.."

echo "1/4 Checking the server"
ssh "$server" 'docker info >/dev/null && docker compose version >/dev/null && mkdir -p ~/project' || {
  echo "Cannot log in, or this user may not use Docker. Nothing was changed."; exit 1; }

echo "2/4 Building for the server (x86)"
docker buildx build --quiet --platform linux/amd64 -t portfolio-app:amd64 --load .

echo "3/4 Sending about 115 MB"
ssh "$server" 'docker tag portfolio-app:latest portfolio-app:previous 2>/dev/null || true'
docker save portfolio-app:amd64 | ssh "$server" 'docker load && docker tag portfolio-app:amd64 portfolio-app:latest'
scp -q docker-compose.yml Caddyfile "$server:project/"

echo "4/4 Starting"
ssh "$server" "cd ~/project && docker compose $profile up -d --no-build --wait --wait-timeout 90 && docker image prune -f >/dev/null && docker compose $profile ps"
if [ -n "$profile" ]; then ssh "$server" 'cd ~/project && docker compose --profile web exec -T web caddy reload --config /etc/caddy/Caddyfile'; fi
echo "Done"
