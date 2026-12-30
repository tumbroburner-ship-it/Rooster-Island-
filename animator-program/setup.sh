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

# ─────────────────────────────────────────────────────────────────────────
# ADDED 2026-12-29 by Muse — studio asset presence check (extension, the
# original check above is unchanged). Full list: studio/ASSET-STATUS.md.
# Reports rig packages present in studio/rigs/ and the known-missing assets
# so a fresh clone knows what the studio still needs.
# Count with find: a bare `ls` glob fails under `set -euo pipefail` when
# no *.rig.v2.json or *-parts-v2 paths exist yet.
# ─────────────────────────────────────────────────────────────────────────
echo
echo "Studio assets (extension check):"
rig_count=0
parts_count=0
if [ -d studio/rigs ]; then
  rig_count="$(find studio/rigs -maxdepth 1 -type f -name '*.rig.v2.json' | wc -l | tr -d ' ')"
  parts_count="$(find studio/rigs -maxdepth 1 -type d -name '*-parts-v2' | wc -l | tr -d ' ')"
fi
echo "  rig packages: ${rig_count} JSON, ${parts_count} part folders (30 expected)"
for item in \
  "MISSING rig: uncle-punako (no anchor art — needs a character card)" \
  "MISSING rig: mina-cowrie (no anchor art — needs a character card)" \
  "BY DESIGN no rig: medium-rare (never depicted, voice only)" \
  "PARTIAL rig: brine (legs source-cropped, not invented)" \
  "PARTIAL rig: jackson (legs source-cropped, not invented)" \
  "CANDIDATE rigs on unapproved cards: alton, gsbass, gsdrums, gsguitar, gssax, gstbone, gstpt" \
  "MISSING background: tent interior day / tent interior night / street / Mango's interior (Ep2)" \
  "MISSING props: collection hat, Manx suitcase, punch bowl + jars, carried fish, crate radio" \
  "MISSING audio: Showstopper Medley master MP3 (lands Jan 25, 2027)" \
  "PENDING doc: animator-program/ep01-beats.json (Markdown beats exist; JSON conversion pending)"
do
  echo "  ${item}"
done
