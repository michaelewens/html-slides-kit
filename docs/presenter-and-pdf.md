# Presenting and exporting

## Presenter view

Press **`S`** on any slide. A second window opens with the current slide, a
preview of the next one, your speaker notes, a clock, and an elapsed timer
(click the timer to reset it). Windows of the same deck stay in sync: advance in
either one and the other follows.

![Presenter view](screenshots/presenter-view.png)

- **Notes:** add `<div class="notes">…</div>` anywhere inside a slide's
  `<section>`. Notes are hidden on the audience view. A slide without notes shows
  "(no notes)".
- **Serve the deck over HTTP for the talk.** Window sync uses `BroadcastChannel`,
  which is unreliable on `file://` in some browsers. From the deck's folder:
  `python3 -m http.server 8000`, then open `http://localhost:8000/deck.html`.
- **Two screens:** set the displays to extend (not mirror), drag the audience
  window full screen onto the projector, and keep the presenter window on the
  laptop.
- **Limit:** sync works slide by slide. Click-to-reveal steps within a slide are
  not mirrored between windows.

## PDF handouts

```bash
bash scripts/export_pdf.sh deck.html [out.pdf] [--reveals bullets|all|none] [--compress printer|ebook|none]
```

This prints the deck with headless Chrome: one slide per page, 16:9, selectable
text. It injects a print stylesheet into a temporary copy beside the deck, so
the deck file is never changed and relative image paths still resolve.

- `--reveals bullets` (default) shows click-to-reveal text but keeps revealed
  *images* hidden, since an image that overlays text would cover it on paper.
  `all` shows everything; `none` shows each slide's starting state.
- `--compress printer` (default) runs Ghostscript at 300 dpi, if Ghostscript is
  installed. `ebook` is 150 dpi. `none` skips it.
- Give anything that only makes sense live (a link to open, a demo button)
  `class="no-print"` and it is left out of the PDF.

Chrome is found automatically on macOS and Linux; otherwise set
`CHROME=/path/to/chrome`.

## Checks before you present

```bash
python3 scripts/check_styles.py deck.html     # one type scale, no stray font sizes
bash scripts/check_overflow.sh deck.html      # flags slides whose content reaches the footer
```

`check_overflow.sh` needs ImageMagick. Its flags are candidates to look at, not
verdicts: arrows and chart labels near the bottom can flag harmlessly.

To screenshot one slide:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --hide-scrollbars --window-size=1600,900 --virtual-time-budget=2600 \
  --screenshot=slide.png "file:///abs/path/deck.html#5"
```

`#5` jumps to slide 5; the time budget lets animations finish before capture.
