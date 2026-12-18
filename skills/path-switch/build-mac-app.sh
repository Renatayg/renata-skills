#!/bin/bash
set -euo pipefail

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_APP="${1:-$HOME/Desktop/PathSwitch.app}"
RES="$OUT_APP/Contents/Resources"
LOG="$HOME/.pathswitch-server.log"

rm -rf "$OUT_APP"
mkdir -p "$OUT_APP/Contents/MacOS" "$RES"

cp "$SRC_DIR/index.html" "$RES/index.html"
cp "$SRC_DIR/server.py" "$RES/server.py"

# Render the launchd template with this machine's absolute paths. The launcher
# installs it into ~/Library/LaunchAgents on first run, so the helper service
# survives app exit and restarts after a crash.
sed -e "s|__SERVER_PY__|$RES/server.py|g" -e "s|__LOG__|$LOG|g" \
  "$SRC_DIR/com.local.pathswitch.server.plist.template" \
  > "$RES/com.local.pathswitch.server.plist"

cat << 'EOF' > "$OUT_APP/Contents/Info.plist"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>
  <string>PathSwitch</string>
  <key>CFBundleDisplayName</key>
  <string>Path Switch</string>
  <key>CFBundleIdentifier</key>
  <string>com.local.pathswitch</string>
  <key>CFBundleVersion</key>
  <string>2.1</string>
  <key>CFBundleShortVersionString</key>
  <string>2.1</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleExecutable</key>
  <string>PathSwitch</string>
  <key>LSMinimumSystemVersion</key>
  <string>11.0</string>
</dict>
</plist>
EOF

cat << 'EOF' > "$OUT_APP/Contents/MacOS/PathSwitch"
#!/bin/bash
# PathSwitch launcher - keep the local helper alive, then open the app window.
DIR="$(cd "$(dirname "$0")/../Resources" && pwd)"
URL="http://127.0.0.1:18421"
LABEL="com.local.pathswitch.server"
AGENT="$HOME/Library/LaunchAgents/$LABEL.plist"
BUNDLED_AGENT="$DIR/$LABEL.plist"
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

# 1) Preferred: launchd-managed helper (survives app exit, restarts on crash).
#    The plist ships inside the app bundle and is installed on first run.
if [ -f "$BUNDLED_AGENT" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  if [ ! -f "$AGENT" ] || ! cmp -s "$BUNDLED_AGENT" "$AGENT"; then
    cp -f "$BUNDLED_AGENT" "$AGENT"
  fi
  if ! launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1; then
    launchctl bootstrap "$DOMAIN" "$AGENT" >/dev/null 2>&1 || launchctl load -w "$AGENT" >/dev/null 2>&1
  fi
  if launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1 && ! healthy; then
    launchctl kickstart -k "$DOMAIN/$LABEL" >/dev/null 2>&1
    wait_healthy
  fi
fi

# 2) Fallback: direct launch when launchd is unavailable (e.g. sandbox).
if ! healthy; then
  nohup /usr/bin/python3 "$DIR/server.py" </dev/null >>"$LOG" 2>&1 &
  wait_healthy
fi

# 3) Open the app window in Chrome app mode.
if [ -d "/Applications/Google Chrome.app" ]; then
  open -na "Google Chrome" --args --app="$URL" --user-data-dir="$HOME/.pathswitch-chrome" >/dev/null 2>&1 || open "$URL"
else
  open "$URL"
fi
EOF

chmod +x "$OUT_APP/Contents/MacOS/PathSwitch" "$RES/server.py"
echo "Built: $OUT_APP"
echo "Helper log: $LOG"
