#!/usr/bin/env bash
# Check that this clone can run the animation pipeline.
# Reports what is installed and what is missing. Does not download anything
# into /tmp that a later run would need.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

if ! python3 -c "import yaml" 2>/dev/null; then
  echo "PyYAML is missing. Installing from pipeline/requirements.txt ..."
  python3 -m pip install --user -r pipeline/requirements.txt
fi

python3 pipeline/ri.py check
