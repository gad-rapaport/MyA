#!/usr/bin/env bash
# Convenience wrapper to run holehe from this folder's virtualenv.
# Usage: ./run.sh someone@example.com [extra holehe args]
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -x ./venv/bin/holehe ]; then
  echo "holehe not installed yet. Running setup.sh first..."
  ./setup.sh
fi

exec ./venv/bin/holehe "$@"
