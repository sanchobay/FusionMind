#!/usr/bin/env sh
# Start the FusionMind dashboard offline (macOS/Linux). Run from anywhere.
set -eu
cd "$(dirname "$0")/.."
exec "${PYTHON:-.venv/bin/python}" dashboard/run.py "$@"
