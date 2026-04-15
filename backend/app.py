#!/usr/bin/env python3
"""
Customer Profiler — Standalone Dev Server

Runs independently for local development. Mirrors the GTM Hub plugin contract
so this app can also be dropped directly into gtm-hub/backend/apps/.

Usage:
    cd backend
    python app.py           # starts on :5001

The SvelteKit dev server (npm run dev) proxies /api/* to this server.
"""

from __future__ import annotations

import os
import sys
import json
import importlib
import inspect
import logging
from pathlib import Path

from flask import Flask, Blueprint, jsonify, session, request
from flask_cors import CORS
from dotenv import load_dotenv

# ── Load .env from project root ───────────────────────────────────────────────
load_dotenv(Path(__file__).parent.parent / ".env")

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
log = logging.getLogger(__name__)

# ── Flask app ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-insecure-key")

# Allow Vite dev server to call the API
CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"], supports_credentials=True)

# ── Mock /api/me (no Google OAuth in standalone mode) ────────────────────────
@app.route("/api/me")
def me():
    return jsonify({
        "email": os.environ.get("DEV_EMAIL", "dev@twilio.com"),
        "name":  os.environ.get("DEV_NAME",  "Dev User"),
    })

# ── /api/apps — return manifests for all discovered apps ─────────────────────
@app.route("/api/apps")
def apps_list():
    apps_dir = Path(__file__).parent / "apps"
    manifests = []
    for d in sorted(apps_dir.iterdir()):
        mf = d / "manifest.json"
        if mf.exists():
            try:
                manifests.append(json.loads(mf.read_text()))
            except Exception:
                pass
    return jsonify(manifests)

# ── Auto-discover and register blueprints ─────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))
apps_dir = Path(__file__).parent / "apps"
for app_dir in sorted(apps_dir.iterdir()):
    if not app_dir.is_dir() or app_dir.name.startswith("_"):
        continue
    routes_path = app_dir / "routes.py"
    if not routes_path.exists():
        continue
    try:
        mod = importlib.import_module(f"apps.{app_dir.name}.routes")
        blueprints = [obj for _, obj in inspect.getmembers(mod)
                      if isinstance(obj, Blueprint)]
        for bp in blueprints:
            app.register_blueprint(bp)
            log.info("Registered blueprint: %s", bp.name)
    except Exception as exc:
        log.error("Failed to load %s: %s", app_dir.name, exc)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    log.info("Customer Profiler dev server starting on http://localhost:%d", port)
    log.info("ANTHROPIC_API_KEY: %s", "set ✓" if os.environ.get("ANTHROPIC_API_KEY") else "NOT SET ✗")
    app.run(debug=True, port=port, threaded=True)
