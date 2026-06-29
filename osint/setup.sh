#!/usr/bin/env bash
# Setup script for the holehe OSINT tool inside this folder.
# Creates a local Python virtualenv and installs holehe from PyPI.
#
# Note: this environment's network policy blocks cloning from github.com,
# so holehe is installed from PyPI (the published package), not git-cloned.
set -euo pipefail

cd "$(dirname "$0")"

python3 -m venv venv
./venv/bin/pip install --upgrade pip setuptools wheel
./venv/bin/pip install holehe

echo
echo "holehe installed. Run it with:"
echo "  ./run.sh someone@example.com"
echo "or directly:"
echo "  ./venv/bin/holehe someone@example.com"
