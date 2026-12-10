#!/usr/bin/env bash
# Screenshot one slide of a deck with headless Chrome/Chromium.
#
# Usage: screenshot_slide.sh <deck.html> <slide_number> [out.png]
# The time budget lets entrance animations and counters finish before capture.
set -euo pipefail
DECK="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
N="${2:?usage: screenshot_slide.sh <deck.html> <slide_number> [out.png]}"
OUT="${3:-slide$N.png}"
source "$(dirname "$0")/find_chrome.sh"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1600,900 \
  --virtual-time-budget=2600 --screenshot="$OUT" "file://$DECK#$N" 2>/dev/null
echo "✓ $OUT"
