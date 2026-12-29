#!/usr/bin/env bash
# Run the automated tests (headless is fine: tests do not render).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GODOT="${GODOT:-godot}"
exec "$GODOT" --headless --path "$HERE" --script tests/run_tests.gd
