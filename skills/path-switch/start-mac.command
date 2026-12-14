#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"
URL="http://127.0.0.1:18421"

if ! curl -sf "$URL/api/health" >/dev/null 2>&1; then
  nohup /usr/bin/python3 "$DIR/server.py" >/dev/null 2>&1 &
  for i in {1..20}; do
    if curl -sf "$URL/api/health" >/dev/null 2>&1; then
      break
    fi
    sleep 0.1
  done
fi

if [ -d "/Applications/Google Chrome.app" ]; then
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --app="$URL" >/dev/null 2>&1 &
else
  open "$URL"
fi
