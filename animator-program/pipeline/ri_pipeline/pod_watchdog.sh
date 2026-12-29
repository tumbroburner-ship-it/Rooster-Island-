#!/usr/bin/env bash
# Pod-side watchdog. If the client stops touching the heartbeat file,
# shut the container down so a dead client cannot leave a GPU billing.
# Usage: pod_watchdog.sh HEARTBEAT_FILE STALE_SECONDS
set -euo pipefail
HEARTBEAT="${1:?heartbeat file}"
STALE="${2:-90}"
mkdir -p "$(dirname "$HEARTBEAT")"
touch "$HEARTBEAT"
while true; do
  now="$(date +%s)"
  if [ -f "$HEARTBEAT" ]; then
    mtime="$(stat -c %Y "$HEARTBEAT" 2>/dev/null || stat -f %m "$HEARTBEAT")"
  else
    mtime=0
  fi
  if [ $((now - mtime)) -gt "$STALE" ]; then
    echo "watchdog: heartbeat stale after ${STALE}s; shutting down" >&2
    # PID 1 exit ends the container. terminateOnExit is requested at create.
    kill -TERM 1 2>/dev/null || true
    sleep 2
    kill -KILL 1 2>/dev/null || true
    exit 0
  fi
  sleep 5
done
