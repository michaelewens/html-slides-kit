#!/usr/bin/env bash
# export_pdf.sh <deck.html> [out.pdf] [--reveals bullets|all|none] [--compress printer|ebook|none]
#
# Export a deck built from this kit to a landscape (16:9), one-slide-per-page
# PDF with SELECTABLE TEXT, using Chrome's native print-to-PDF in a single pass.
#
# It injects a print stylesheet into a temporary copy written BESIDE the deck
# (so relative image paths resolve), prints it, and deletes the copy. The
# deck itself is never modified.
#
# Reveal handling (--reveals, default: bullets):
#   bullets : show text/bullet click-reveals; keep IMAGE reveals hidden
#             (image-overlay reveals would cover text in a static handout).
#   all     : show every reveal.
#   none    : base state, no reveals shown.
#
# Compression (--compress, default: printer; needs Ghostscript, else skipped):
#   printer : 300 dpi images, visually identical at display size.
#   ebook   : 150 dpi, smaller, slight softening.
#   none    : skip.
#
# Requires: Google Chrome or Chromium, python3. Set CHROME=/path/to/chrome to override.
set -euo pipefail

REVEALS="bullets"; COMPRESS="printer"; POS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --reveals) REVEALS="${2:?--reveals needs a value}"; shift 2;;
    --reveals=*) REVEALS="${1#*=}"; shift;;
    --compress) COMPRESS="${2:?--compress needs a value}"; shift 2;;
    --compress=*) COMPRESS="${1#*=}"; shift;;
    *) POS+=("$1"); shift;;
  esac
done
set -- "${POS[@]}"
case "$REVEALS" in bullets|all|none) ;; *) echo "bad --reveals: $REVEALS (bullets|all|none)" >&2; exit 1;; esac
case "$COMPRESS" in printer|ebook|none) ;; *) echo "bad --compress: $COMPRESS (printer|ebook|none)" >&2; exit 1;; esac

DECK="${1:?usage: export_pdf.sh <deck.html> [out.pdf] [--reveals bullets|all|none] [--compress printer|ebook|none]}"
DECK="$(cd "$(dirname "$DECK")" && pwd)/$(basename "$DECK")"
[[ -f "$DECK" ]] || { echo "not found: $DECK" >&2; exit 1; }
OUT="${2:-${DECK%.html}.pdf}"
mkdir -p "$(dirname "$OUT")"
OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"

source "$(dirname "$0")/find_chrome.sh"

case "$REVEALS" in
  all)     FRAG='.frag{opacity:1!important;visibility:visible!important;transform:none!important;}';;
  bullets) FRAG='.frag:not(img):not(:has(img)){opacity:1!important;visibility:visible!important;transform:none!important;}';;
  none)    FRAG='';;
esac

TMPHTML="$(dirname "$DECK")/.export_$$_$(basename "$DECK")"
TMPPDF="$(mktemp -t deckpdf.XXXXXX)"
trap 'rm -f "$TMPHTML" "$TMPPDF"' EXIT

python3 - "$DECK" "$TMPHTML" "$FRAG" <<'PY'
import sys
deck, out, frag = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(deck, encoding="utf-8").read()
css = ('<style media="print" data-export-print="1">\n'
       '@page{size:1920px 1080px;margin:0;}\n'
       'html,body{margin:0!important;padding:0!important;background:#fff!important;'
       'height:auto!important;min-height:0!important;overflow:visible!important;}\n'
       '.deck-viewport{position:static!important;overflow:visible!important;'
       'background:#fff!important;height:auto!important;}\n'
       '.deck-stage{position:static!important;transform:none!important;'
       'width:auto!important;height:auto!important;overflow:visible!important;}\n'
       '.slide{position:relative!important;inset:auto!important;left:auto!important;'
       'top:auto!important;display:block!important;visibility:visible!important;'
       'opacity:1!important;width:1920px!important;height:1080px!important;'
       'margin:0!important;overflow:hidden!important;break-after:page;'
       'page-break-after:always;transition:none!important;}\n'
       '.slide:last-child{break-after:auto;page-break-after:auto;}\n'
       '.editbadge,.hint{display:none!important;}\n'
       # charts only grow on the active slide on screen; draw them all for print
       '.barfill{height:var(--h)!important;transition:none!important;}\n'
       # screen-only elements (live links, demo buttons): tag them class="no-print"
       '.no-print{display:none!important;}\n'
       + (frag + '\n' if frag else '') +
       '</style>\n')
if 'data-export-print="1"' not in h:
    h = h.replace("</head>", css + "</head>", 1)
    # count-up numbers only run on the active slide; show every final value
    h = h.replace("</body>", "<script>addEventListener('load',()=>setTimeout(()=>"
                  "document.querySelectorAll('[data-count]').forEach(el=>{clearInterval(el._t);"
                  "el.textContent=el.dataset.count;}),50));</script>\n</body>", 1)
open(out, "w", encoding="utf-8").write(h)
PY

N=$(grep -o 'class="slide' "$DECK" | wc -l | tr -d ' ')
"$CHROME" --headless=new --no-pdf-header-footer --virtual-time-budget=10000 \
  --print-to-pdf="$OUT" "file://$TMPHTML" 2>/dev/null

RAW_SZ=$(wc -c < "$OUT" | tr -d ' ')
if [[ "$COMPRESS" != "none" ]] && command -v gs >/dev/null 2>&1; then
  if gs -q -sDEVICE=pdfwrite -dCompatibilityLevel=1.5 -dPDFSETTINGS=/$COMPRESS \
        -dNOPAUSE -dBATCH -dAutoRotatePages=/None -dPrinted=false \
        -sOutputFile="$TMPPDF" "$OUT" 2>/dev/null && [[ -s "$TMPPDF" ]]; then
    mv "$TMPPDF" "$OUT"
  fi
fi
SZ=$(wc -c < "$OUT" | tr -d ' ')
hr(){ awk -v b="$1" 'BEGIN{u="B KB MB GB";split(u,a," ");i=1;while(b>=1024&&i<4){b/=1024;i++}printf "%.1f%s",b,a[i]}'; }
echo "✓ $OUT  (~$N slides, reveals=$REVEALS, compress=$COMPRESS: $(hr "$RAW_SZ") -> $(hr "$SZ"))"
