#!/usr/bin/env bash
# Overflow scan: renders every slide headless at 1920x1080 and flags slides with
# ink in the band just above the footer rule (rows 974-995). A flag is a
# CANDIDATE, not a verdict: open the flagged slides and look. Arrows and chart
# axis labels can flag harmlessly.
#
# It checks a temporary copy (written beside the deck, then deleted) with every
# click-to-reveal item shown and every chart drawn, so content that only
# appears after clicks is checked too.
#
# Usage: check_overflow.sh <deck.html> [out_dir]
# Requires: Chrome/Chromium and ImageMagick (`magick`).
set -euo pipefail
DECK="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="${2:-$(mktemp -d)}"
source "$(dirname "$0")/find_chrome.sh"
command -v magick >/dev/null || { echo "needs ImageMagick (magick)" >&2; exit 1; }
N=$(grep -o '<section class="slide' "$DECK" | wc -l | tr -d ' ')
mkdir -p "$OUT"
TMPHTML="$(dirname "$DECK")/.overflow_$$_$(basename "$DECK")"
trap 'rm -f "$TMPHTML"' EXIT
sed 's#</head>#<style>.frag{opacity:1!important;visibility:visible!important;transform:none!important;}.barfill{height:var(--h)!important;}</style></head>#' "$DECK" > "$TMPHTML"
for n in $(seq 1 "$N"); do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1920,1080 \
    --virtual-time-budget=2200 --screenshot="$OUT/ovf$n.png" "file://$TMPHTML#$n" 2>/dev/null
done
echo "flagged slides (band mean < 0.998):"
for n in $(seq 1 "$N"); do
  v=$(magick "$OUT/ovf$n.png" -crop 1920x22+0+974 -colorspace Gray -format "%[fx:mean]" info:)
  awk -v n="$n" -v v="$v" 'BEGIN{ if (v < 0.998) print "  slide " n "  band=" v }'
done
echo "renders in $OUT"
