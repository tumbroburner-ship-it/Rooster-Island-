#!/usr/bin/env bash
# Check that this clone can run the animation pipeline.
# Reports what is installed and what is missing. Does not download anything
# into /tmp that a later run would need.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

need_pip=0
python3 -c "import yaml" 2>/dev/null || need_pip=1
python3 -c "import numpy" 2>/dev/null || need_pip=1
python3 -c "from PIL import Image" 2>/dev/null || need_pip=1
python3 -c "import librosa" 2>/dev/null || need_pip=1

if [ "$need_pip" = 1 ]; then
  echo "Python packages missing. Installing from pipeline/requirements.txt ..."
  python3 -m pip install --user -r pipeline/requirements.txt
fi

python3 pipeline/ri.py check
