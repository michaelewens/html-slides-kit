#!/usr/bin/env python3
"""Style checker for decks built from this kit.

Enforces one type scale, which live editing tends to erode one "small fix" at a time:
  - exactly ONE .ftitle font-size rule, and it is 76px (titles never resized per-slide)
  - NO inline font-size on <h2 class="ftitle">, <ul>, or <li>
  - every bullet-size rule (ul.b / ol.bn selectors with font-size) must be in the
    deck's sanctioned set, declared in a comment block:  /* STYLE-OK: <selector-prefix> */
    one per line anywhere in the stylesheet, OR passed via --allow-file.

Usage:
  python3 check_styles.py <deck.html> [--allow-file allowed_rules.txt]

Every violation is printed; exits non-zero on any. Run before presenting or exporting.
"""
import argparse
import re
import sys

ap = argparse.ArgumentParser()
ap.add_argument("deck")
ap.add_argument("--allow-file", default=None)
a = ap.parse_args()

h = open(a.deck, encoding="utf8").read()
errors = []

allowed = set()
for m in re.finditer(r'/\*\s*STYLE-OK:\s*(.+?)\s*\*/', h):
    allowed.add(m.group(1))
if a.allow_file:
    allowed |= {l.strip() for l in open(a.allow_file) if l.strip() and not l.startswith("#")}

for m in re.finditer(r'<h2 class="ftitle"[^>]*style="[^"]*font-size[^"]*"', h):
    errors.append(f"inline font-size on a title: {m.group(0)[:90]}")
for m in re.finditer(r'<(?:ul|li)[^>]*style="[^"]*font-size[^"]*"', h):
    errors.append(f"inline font-size on a list element: {m.group(0)[:90]}")

ftitle_rules = re.findall(r'\.ftitle\s*\{[^}]*font-size:\s*([\d.]+px)', h)
if len(ftitle_rules) != 1:
    errors.append(f"expected exactly 1 .ftitle font-size rule, found {len(ftitle_rules)}")
elif ftitle_rules[0] != "76px":
    errors.append(f".ftitle font-size is {ftitle_rules[0]}, expected 76px")

bullet_rules = []
for line in h.split("\n"):
    line = line.strip()
    if line.startswith("/*") or line.startswith("*"):
        continue
    if re.search(r'(ul\.b|ol\.bn)[^{]*\{[^}]*font-size', line):
        bullet_rules.append(line)
        if allowed and not any(line.startswith(p) for p in allowed):
            errors.append(f"unsanctioned bullet size rule: {line[:100]}")

if not allowed and bullet_rules:
    print("NOTE: no STYLE-OK manifest found; listing bullet-size rules for review:")
    for r in bullet_rules:
        print("   ", r[:110])

if errors:
    print("STYLE CHECK FAILED:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print(f"STYLE CHECK PASS: 1 title size; {len(bullet_rules)} bullet rules"
      + (f", all sanctioned" if allowed else " (no manifest to enforce against)"))
