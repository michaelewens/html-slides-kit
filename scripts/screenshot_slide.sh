#!/usr/bin/env bash
# Screenshot one slide of a deck with headless Chrome/Chromium.
#
# Usage: screenshot_slide.sh <deck.html> <slide_number> [out.png] [--as-is]
#
# By default every click-to-reveal item is shown and charts are drawn, so the
# screenshot shows the slide's full content. Pass --as-is to capture the
# slide's starting state instead. A temporary copy is written beside the deck
# (so relative image paths resolve) and deleted afterwards.
set -euo pipefail
ASIS=0; POS=()
for a in "$@"; do [[ "$a" == "--as-is" ]] && ASIS=1 || POS+=("$a"); done
set -- "${POS[@]}"
DECK="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
N="${2:?usage: screenshot_slide.sh <deck.html> <slide_number> [out.png] [--as-is]}"
OUT="${3:-slide$N.png}"
source "$(dirname "$0")/find_chrome.sh"
TARGET="$DECK"
if [[ $ASIS -eq 0 ]]; then
  TARGET="$(dirname "$DECK")/.shot_$$_$(basename "$DECK")"
  trap 'rm -f "$TARGET"' EXIT
  sed 's#</head>#<style>.frag{opacity:1!important;visibility:visible!important;transform:none!important;}.barfill{height:var(--h)!important;}</style></head>#' "$DECK" > "$TARGET"
fi
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1600,900 \
  --virtual-time-budget=2600 --screenshot="$OUT" "file://$TARGET#$N" 2>/dev/null
echo "✓ $OUT"
