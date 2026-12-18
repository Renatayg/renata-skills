#!/bin/bash
# Start PathSwitch from the source directory (no .app bundle needed).
DIR="$(cd "$(dirname "$0")" && pwd)"
URL="http://127.0.0.1:18421"
LABEL="com.local.pathswitch.server"
AGENT="$HOME/Library/LaunchAgents/$LABEL.plist"
TEMPLATE="$DIR/$LABEL.plist.template"
LOG="$HOME/.pathswitch-server.log"
DOMAIN="gui/$(id -u)"

healthy() { curl -sf "$URL/api/health" >/dev/null 2>&1; }

wait_healthy() {
  for i in {1..40}; do
    healthy && return 0
    sleep 0.1
  done
  return 1
}

# 1) Preferred: launchd-managed helper (survives terminal exit, restarts on crash).
if [ -f "$TEMPLATE" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  RENDERED="$(mktemp)"
  sed -e "s|__SERVER_PY__|$DIR/server.py|g" -e "s|__LOG__|$LOG|g" "$TEMPLATE" > "$RENDERED"
  if [ ! -f "$AGENT" ] || ! cmp -s "$RENDERED" "$AGENT"; then
    cp -f "$RENDERED" "$AGENT"
  fi
  rm -f "$RENDERED"
  if ! launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1; then
    launchctl bootstrap "$DOMAIN" "$AGENT" >/dev/null 2>&1 || launchctl load -w "$AGENT" >/dev/null 2>&1
  fi
  if launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1 && ! healthy; then
    launchctl kickstart -k "$DOMAIN/$LABEL" >/dev/null 2>&1
    wait_healthy
  fi
fi

# 2) Fallback: direct launch when launchd is unavailable.
if ! healthy; then
  nohup /usr/bin/python3 "$DIR/server.py" </dev/null >>"$LOG" 2>&1 &
  wait_healthy
fi

# 3) Open the app window.
if [ -d "/Applications/Google Chrome.app" ]; then
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --app="$URL" >/dev/null 2>&1 &
else
  open "$URL"
fi
