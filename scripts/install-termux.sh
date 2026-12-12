#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if ! command -v pkg >/dev/null 2>&1; then echo 'Run this inside Termux.' >&2; exit 1; fi
pkg update -y
pkg install -y python
python -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install --upgrade pip
"$ROOT/.venv/bin/pip" install -r "$ROOT/requirements.txt"
mkdir -p "$ROOT/shared"
chmod 700 "$ROOT/shared"
echo 'Installation complete. Start with: bash scripts/start.sh'
echo 'Optional: run termux-setup-storage if you want to copy files from Android shared storage.'
