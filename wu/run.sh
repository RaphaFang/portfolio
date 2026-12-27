#!/bin/sh
# Starts this site at http://localhost:8000. The first run also installs what it needs.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || { python3 -m venv .venv; .venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt; }
exec .venv/bin/python -m uvicorn app.main:app --port "${PORT:-8000}" --reload --reload-dir app
