#!/usr/bin/env bash
set -euo pipefail
python3.11 -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
pip install -e .
echo "Bootstrap complete."
