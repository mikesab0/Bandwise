#!/bin/bash
# Starts SpectraIQ. The first run sets everything up.
cd "$(dirname "$0")" || exit 1
PY=""
for p in python3.14 python3.13 python3.12 python3.11 python3 /usr/local/bin/python3 /opt/homebrew/bin/python3; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  echo "SpectraIQ needs Python 3.11 or newer. Install it from https://www.python.org/downloads/ and run this again."
  exit 1
fi
if [ ! -f .venv/ready ]; then
  echo "First-time setup. This takes a few minutes..."
  "$PY" -m venv --clear .venv && .venv/bin/python -m pip install -q -r requirements.txt && touch .venv/ready || {
    echo "Setup failed. Copy the text above and send it to Claude."; exit 1; }
fi
echo "Starting SpectraIQ. Keep this window open. Press Ctrl + C to stop."
exec .venv/bin/python -m streamlit run app.py --browser.gatherUsageStats false --server.showEmailPrompt false "$@"
