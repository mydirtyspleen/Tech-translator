#!/usr/bin/env bash
# ATOM_PLATFORM install script
set -euo pipefail

echo "==> Installing ATOM_PLATFORM..."

# Require Python 3.12+
PYTHON=${PYTHON:-python3}
PYTHON_VERSION=$($PYTHON --version 2>&1 | cut -d' ' -f2)
echo "    Python: $PYTHON_VERSION"

# Install dependencies
echo "==> Installing dependencies..."
$PYTHON -m pip install --upgrade pip
$PYTHON -m pip install -r requirements.txt

# Install the package in editable mode
echo "==> Installing atom-platform..."
$PYTHON -m pip install -e .

echo ""
echo "==> ATOM_PLATFORM installed successfully."
echo ""
echo "Quick start:"
echo "  atom scan /path/to/your/repo"
echo "  atom serve"
echo "  atom --help"
