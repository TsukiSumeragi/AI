#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

if [ -f ".venv/bin/streamlit" ]; then
    exec .venv/bin/streamlit run app.py "$@"
elif command -v streamlit >/dev/null 2>&1; then
    exec streamlit run app.py "$@"
else
    echo "Virtual environment (.venv) belum tersedia. Membuat environment baru..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    exec streamlit run app.py "$@"
fi
