#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python scripts/check_env.py
.venv/bin/python scripts/smoke_test.py
