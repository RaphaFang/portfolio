#!/bin/sh
# Starts only this site, at http://localhost:8000. The first run also installs what it needs.
# On the server both sites run in one program: app/main.py of the repository.
set -e
cd "$(dirname "$0")/.."
[ -d yyw/.venv ] || { python3 -m venv yyw/.venv; yyw/.venv/bin/pip install -q -r requirements.txt pytest httpx; }
exec yyw/.venv/bin/uvicorn yyw.app.main:app --port "${PORT:-8000}" --reload --reload-dir yyw/app
