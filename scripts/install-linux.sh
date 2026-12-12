#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if ! command -v python3 >/dev/null 2>&1; then echo 'Install Python 3 first.' >&2; exit 1; fi
python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install --upgrade pip
"$ROOT/.venv/bin/pip" install -r "$ROOT/requirements.txt"
mkdir -p "$ROOT/shared"
chmod 700 "$ROOT/shared"
echo 'Installation complete. Start with: bash scripts/start.sh'
