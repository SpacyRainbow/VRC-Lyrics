#!/usr/bin/env bash
# Launch VRC Lyrics on Linux from the project venv.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
exec .venv/bin/python app.py
