#!/usr/bin/env bash
# Render a rig animation to MP4 (and optionally PNG frames).
#
#   ./render.sh ANIM.json OUT.mp4 [options]
#
# Options:
#   --rigs DIR          directory holding <rig>.rig.v2.json and the part folders
#                       (default: ../studio/rigs next to this project)
#   --placeholder       draw stand-in shapes for missing part art
#   --frames DIR        also keep the PNG frames here (transparent unless a
#                       background is set)
#   --background IMG    background image (overrides the animation file)
#   --background-color C  e.g. '#eee6cd' (overrides the animation file)
#   --validate          only load and check the animation, render nothing
#
# Environment: GODOT=/path/to/godot (default: godot on PATH), FFMPEG=ffmpeg
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GODOT="${GODOT:-godot}"
# Relative paths are taken from the caller's working directory.
CALLER_PWD="$PWD"
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s' "$CALLER_PWD/$1" ;; esac; }
FFMPEG="${FFMPEG:-ffmpeg}"

if [ $# -lt 1 ]; then sed -n '2,16p' "$0"; exit 1; fi
ANIM="$(abspath "$1")"; shift
OUT=""
if [ $# -gt 0 ] && [[ "$1" != --* ]]; then OUT="$(abspath "$1")"; shift; fi

RIGS="$(cd "$HERE/../studio/rigs" && pwd)"   # studio flat layout; override with --rigs
PLACEHOLDER=0; FRAMES=""; VALIDATE=0
PASS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --rigs) RIGS="$(abspath "$2")"; shift 2 ;;
    --placeholder) PLACEHOLDER=1; shift ;;
    --frames) FRAMES="$(abspath "$2")"; shift 2 ;;
    --background) PASS+=(--background "$(abspath "$2")"); shift 2 ;;
    --background-color) PASS+=(--background-color "$2"); shift 2 ;;
    --validate) VALIDATE=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
done

GODOT_ARGS=(--path "$HERE" --script src/main.gd)
RUN=(env)
if [ "$VALIDATE" = 1 ]; then
  "${GODOT}" --headless "${GODOT_ARGS[@]}" -- --anim "$ANIM" --rigs "$RIGS" --validate $( [ $PLACEHOLDER = 1 ] && echo --placeholder )
  exit $?
fi
if [ -z "$OUT" ]; then echo "need OUT.mp4" >&2; exit 1; fi
command -v "$GODOT" >/dev/null || { echo "Godot not found: set GODOT=/path/to/godot" >&2; exit 1; }
command -v "$FFMPEG" >/dev/null || { echo "ffmpeg not found" >&2; exit 1; }

# Frames go next to the output, never in a scratch directory.
WORK="${FRAMES:-$(dirname "$OUT")/.$(basename "$OUT" .mp4)-frames}"
mkdir -p "$WORK"
rm -f "$WORK"/frame_*.png

GL=(--rendering-driver opengl3)
if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null; then
  RUN=(xvfb-run -a -s "-screen 0 1280x720x24")
fi
PH=(); [ $PLACEHOLDER = 1 ] && PH=(--placeholder)

"${RUN[@]}" "$GODOT" "${GL[@]}" "${GODOT_ARGS[@]}" -- --anim "$ANIM" --rigs "$RIGS" --frames "$WORK" "${PH[@]}" "${PASS[@]}"

FPS="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("fps", 24))' "$ANIM")"
# MP4 has no alpha: transparent frames are flattened onto the background
# colour if one is given, otherwise onto white.
FLAT="$(python3 - "$ANIM" "${PASS[@]}" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
c = d.get("background_color", "")
a = sys.argv[2:]
if "--background-color" in a:
    c = a[a.index("--background-color") + 1]
print((c or "#ffffff").lstrip("#"))
PY
)"
# Scale the solid background to the frame size. scale2ref is used because
# some ffmpeg builds reject the rw/rh constants.
if [ "${RI_FRAMES_ONLY:-}" = 1 ]; then
  echo "wrote frames to $WORK"
  exit 0
fi
"$FFMPEG" -y -loglevel error -f lavfi -i "color=c=0x${FLAT}:s=2x2" -framerate "$FPS" -i "$WORK/frame_%05d.png" \
  -filter_complex "[0:v][1:v]scale2ref[bg][fg];[bg][fg]overlay=shortest=1:format=auto,setsar=1,format=yuv420p" \
  -frames:v "$(ls "$WORK"/frame_*.png | wc -l)" -c:v libx264 -crf 18 -r "$FPS" -movflags +faststart "$OUT"
if [ -z "$FRAMES" ]; then rm -rf "$WORK"; fi
echo "wrote $OUT"
