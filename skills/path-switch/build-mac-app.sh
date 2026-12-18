#!/bin/bash
set -euo pipefail

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_APP="${1:-$HOME/Desktop/PathSwitch.app}"

rm -rf "$OUT_APP"
mkdir -p "$OUT_APP/Contents/MacOS" "$OUT_APP/Contents/Resources"

cp "$SRC_DIR/index.html" "$OUT_APP/Contents/Resources/index.html"
cp "$SRC_DIR/server.py" "$OUT_APP/Contents/Resources/server.py"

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
  <string>2.0</string>
  <key>CFBundleShortVersionString</key>
  <string>2.0</string>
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
DIR="$(cd "$(dirname "$0")/../Resources" && pwd)"
URL="http://127.0.0.1:18421"

if ! curl -sf "$URL/api/health" >/dev/null 2>&1; then
  nohup /usr/bin/python3 "$DIR/server.py" </dev/null >/dev/null 2>&1 &
  for i in {1..30}; do
    if curl -sf "$URL/api/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.1
  done
fi

if [ -d "/Applications/Google Chrome.app" ]; then
  open -na "Google Chrome" --args --app="$URL" --user-data-dir="$HOME/.pathswitch-chrome" >/dev/null 2>&1 || open "$URL"
else
  open "$URL"
fi
EOF

chmod +x "$OUT_APP/Contents/MacOS/PathSwitch" "$OUT_APP/Contents/Resources/server.py"
echo "Built: $OUT_APP"
