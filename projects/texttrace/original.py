"""Sends visitors to the full TextTrace app.

The app is made with Streamlit, which needs its own server, so it cannot run inside this one. On the server Caddy
passes /apps/texttrace/ straight to it. Visitors see it inside page/full.html, which adds the way back. This file answers on a computer without Caddy, and when the app is off.
"""
import os
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse

PATH = "/apps/texttrace"
CHECK = os.environ.get("TEXTTRACE_CHECK", "http://127.0.0.1:8501")
LOCAL = "http://localhost:8501/apps/texttrace/"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/{rest:path}")
def full_app(rest: str):
    try:
        urllib.request.urlopen(f"{CHECK}{PATH}/_stcore/health", timeout=2).close()
    except OSError:
        return HTMLResponse('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>TextTrace</title><link rel="stylesheet" href="/shared/fonts.css">'
                            '<body style="font:17px/1.6 Inter,system-ui;max-width:560px;margin:18vh auto;padding:0 20px"><h1>The full app is not running right now</h1>'
                            '<p>The short version on the project page works without it.</p><p><a href="/projects/texttrace/" target="_top">Back to TextTrace</a></p>', 503)
    return RedirectResponse(LOCAL)
