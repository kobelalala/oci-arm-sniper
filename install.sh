#!/usr/bin/env bash
# One-click install for OCI ARM Sniper. Review before running: less install.sh
set -euo pipefail
cd "$(dirname "$0")"

echo "== OCI ARM Sniper installer =="
if ! command -v python3 >/dev/null; then
  echo "python3 not found. Install Python 3.9+ first."; exit 1
fi
python3 -m venv .venv 2>/dev/null || true
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "Dependencies installed into ./.venv (nothing installed system-wide)."
echo
echo "Next: configure your Oracle API key (docs/SETUP.md), then run:"
echo "  .venv/bin/python src/setup_wizard.py"
