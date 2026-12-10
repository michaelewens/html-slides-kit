#!/usr/bin/env python3
"""Style checker for decks built from this kit.

Enforces one type scale, which live editing tends to erode one "small fix" at a time:
  - exactly ONE .ftitle font-size rule, and it is 76px (titles never resized per slide)
  - NO inline font-size on a title (class "ftitle") or on any <ul>, <ol> or <li>
  - every CSS rule that sets a font-size on ul.b / ol.bn lists must
      (a) be declared in the deck with a comment  /* STYLE-OK: <selector start> */
          (or listed in --allow-file), and
      (b) use a size from the type scale: 46, 40, 38 or 34 px.

CSS is parsed rule by rule, so rules split across several lines are checked too.

Usage:
  python3 check_styles.py <deck.html> [--allow-file allowed_rules.txt]

Every violation is printed; exits non-zero on any. Run before presenting or exporting.
"""
import argparse
import re
import sys

TITLE_PX = "76px"
LIST_SIZES = {"46px", "40px", "38px", "34px"}

ap = argparse.ArgumentParser()
ap.add_argument("deck")
ap.add_argument("--allow-file", default=None)
a = ap.parse_args()

h = open(a.deck, encoding="utf8").read()
errors = []

allowed = [m.group(1) for m in re.finditer(r'/\*\s*STYLE-OK:\s*(.+?)\s*\*/', h)]
if a.allow_file:
    allowed += [l.strip() for l in open(a.allow_file) if l.strip() and not l.startswith("#")]

# ── inline sizes in the markup ────────────────────────────────────────────────
for tag in re.findall(r'<(?:h[1-6]|div|p|span)\b[^>]*>', h):
    if re.search(r'class="[^"]*\bftitle\b', tag) and re.search(r'style="[^"]*font-size', tag):
        errors.append(f"inline font-size on a title: {tag[:90]}")
for tag in re.findall(r'<(?:ul|ol|li)\b[^>]*style="[^"]*font-size[^"]*"[^>]*>', h):
    errors.append(f"inline font-size on a list element: {tag[:90]}")

# ── CSS rules, parsed across lines ────────────────────────────────────────────
css = "\n".join(re.findall(r'<style[^>]*>(.*?)</style>', h, re.S))
css = re.sub(r'/\*.*?\*/', ' ', css, flags=re.S)                    # drop comments
rules = []
for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', css):
    sel = " ".join(m.group(1).split())
    size = re.search(r'font-size\s*:\s*([\d.]+px)', m.group(2))
    if size:
        rules.append((sel, size.group(1)))

title_sizes = [s for sel, s in rules if re.search(r'(^|[\s,])\.ftitle\s*($|,)', sel)]
if len(title_sizes) != 1:
    errors.append(f"expected exactly 1 .ftitle font-size rule, found {len(title_sizes)}")
elif title_sizes[0] != TITLE_PX:
    errors.append(f".ftitle font-size is {title_sizes[0]}, expected {TITLE_PX}")

list_rules = [(sel, s) for sel, s in rules if re.search(r'ul\.b|ol\.bn', sel)]
for sel, s in list_rules:
    if not allowed:
        errors.append(f"list size rule with no STYLE-OK declaration in the deck: {sel} ({s})")
    elif not any(sel.startswith(p.rstrip("{").strip()) for p in allowed):
        errors.append(f"unsanctioned list size rule: {sel} ({s})")
    if s not in LIST_SIZES:
        errors.append(f"list size {s} is not on the type scale ({', '.join(sorted(LIST_SIZES))}): {sel}")

if errors:
    print("STYLE CHECK FAILED:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print(f"STYLE CHECK PASS: title {TITLE_PX}; {len(list_rules)} list size rules, all sanctioned and on the scale")
