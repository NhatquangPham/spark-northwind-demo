#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONUTF8=1
if [ ! -f data/raw/Orders.csv ]; then .venv/bin/python scripts/prepare_data.py --mode auto; fi
exec .venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
