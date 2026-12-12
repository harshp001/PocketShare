#!/data/data/com.termux/files/usr/bin/bash
# Also works on Linux when invoked with bash.
set -e
cd "$(dirname "$0")/.."
if [ -d .venv ]; then source .venv/bin/activate; fi
python app.py
