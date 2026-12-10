#!/usr/bin/env python3
"""Flatten a slide's absolutely-positioned screenshot collage into ONE
image, fit it into the available content box, and place it in normal flow below
the title. (To put it in a .split .media column instead, move the new <img>
there by hand afterwards.) The deck file is edited in place. Kills the "image overlaps title"
and "images overflow the slide" bugs that absolute positioning creates.

Why: a slide with several absolutely positioned screenshots is fragile
(overlaps, footer collisions). Stitching them into a single flow image makes the
slide behave like the "title + one image -> flow" rule.

Usage:
  stitch_collage.py <deck.html> <slide_number_1based> <output_basename> [avail_h]

  - The output PNG is written next to the slide's existing images (same relative
    prefix the slide already uses, e.g. images/) and referenced the
    same way, so it resolves over file:// and localhost alike.
  - avail_h (default 640) is the vertical px budget below the title at 1080-tall
    stage. Lower it for slides with a 2-line title.

Requires Pillow (pip install pillow).
"""
import re, sys, os
from PIL import Image

SS = 2            # supersample for retina crispness
AVAIL_W = 1560    # horizontal px budget inside .pad (1920 - 2*150 - margins)
TOP_MARGIN = 10

def px(v):
    return float(re.match(r'[-\d.]+', v).group(0))

def main():
    deck = sys.argv[1]
    slide_no = int(sys.argv[2])
    basename = sys.argv[3]
    avail_h = int(sys.argv[4]) if len(sys.argv) > 4 else 640

    slides_dir = os.path.dirname(os.path.abspath(deck))
    text = open(deck, encoding="utf-8").read()
    secs = list(re.compile(r'(?m)^[ \t]*<section class="slide.*?</section>', re.S).finditer(text))
    m = secs[slide_no-1]; sec = m.group(0)

    specs = []
    for tag in re.findall(r'<img\s+[^>]*?>', sec):
        src_m = re.search(r'src="([^"]+)"', tag)
        pos = [re.search(r'(?<![-\w])' + k + r':\s*([^;"]+)', tag) for k in ("left", "top", "width")]
        if not src_m or not all(pos):
            sys.exit("every <img> on the slide needs src and inline left/top/width (absolute "
                     f"positioning) to be stitched; this one does not: {tag[:120]}")
        src = src_m.group(1)
        left, top, w = (px(m.group(1)) for m in pos)
        im = Image.open(os.path.normpath(os.path.join(slides_dir, src))).convert("RGBA")
        specs.append((src, left, top, w, w*im.size[1]/im.size[0], im))
    if not specs:
        sys.exit(f"slide {slide_no} has no <img> tags to stitch")

    prefix = os.path.dirname(specs[0][0])                      # e.g. images ("" if beside the deck)
    out_dir = os.path.normpath(os.path.join(slides_dir, prefix))
    out_path = os.path.join(out_dir, basename + ".png")
    out_src = f"{prefix}/{basename}.png" if prefix else f"{basename}.png"

    minL = min(s[1] for s in specs); minT = min(s[2] for s in specs)
    bbox_w = max(s[1]+s[3] for s in specs) - minL
    bbox_h = max(s[2]+s[4] for s in specs) - minT

    canvas = Image.new("RGBA", (round(bbox_w*SS), round(bbox_h*SS)), (255,255,255,0))
    for _src, left, top, w, h, im in specs:                    # document order -> z-order
        rim = im.resize((max(1,round(w*SS)), max(1,round(h*SS))), Image.LANCZOS)
        canvas.alpha_composite(rim, (round((left-minL)*SS), round((top-minT)*SS)))
    flat = Image.new("RGB", canvas.size, (255,255,255)); flat.paste(canvas, (0,0), canvas)
    flat.save(out_path)

    scale = min(AVAIL_W/bbox_w, avail_h/bbox_h)
    disp_w = round(bbox_w*scale)

    sec2 = re.sub(r'\s*<img\s+[^>]*?>', '', sec)               # drop absolute imgs
    flow = (f'\n      <img src="{out_src}" '
            f'style="display:block; margin:{TOP_MARGIN}px auto 0; width:{disp_w}px; max-width:100%;">')
    pi = sec2.index('<div class="pad"'); depth = 0; close = None
    for mt in re.finditer(r'<div\b|</div>', sec2[pi:]):
        if mt.group(0) == '</div>':
            depth -= 1
            if depth == 0:
                close = pi + mt.start(); break
        else:
            depth += 1
    sec2 = sec2[:close] + flow + "\n    " + sec2[close:]
    open(deck, "w", encoding="utf-8").write(text[:m.start()] + sec2 + text[m.end():])

    print(f"S{slide_no}: {len(specs)} imgs -> 1 | bbox {bbox_w:.0f}x{bbox_h:.0f} | "
          f"disp_w {disp_w}px (h~{disp_w*bbox_h/bbox_w:.0f}) | {out_path}")

if __name__ == "__main__":
    main()
