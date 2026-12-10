---
name: html-slides
description: Build and edit single-file HTML lecture slides (web decks) from the html-slides-kit templates. One fixed look, click-to-reveal builds, presenter view with speaker notes, PDF handouts, speech bubbles, and optional live poll slides. Use whenever the user wants to create, build, or edit HTML or browser slides, an interactive deck, or a lecture or talk with animations, charts, or clickable elements, even if they just say "make slides for X". Also use for "add a poll", "live poll", or "let them answer on their phones". Not for PowerPoint, Keynote, or LaTeX/Beamer decks.
---

# HTML slides

Build zero-dependency, single-file HTML decks in one fixed style. "One style, no
choices" is the point: every deck looks like the same course, and the user is
never stalled with a style picker. Change the look only when the user asks;
alternative color themes are in `$KIT/themes/`.

**Kit location:** `KIT=~/code/html-slides-kit` ← edit this line to where you cloned the kit.
`$KIT` below means this path: write it out in full, or start each shell command
with `KIT=~/code/html-slides-kit;`, since the variable is not set in a new shell.

## Starting a deck: the only setup question

Ask which starting template:

- **Showcase** (`$KIT/templates/showcase.html`): every component as a working
  example slide. Best for seeing what is possible or cherry-picking slide types.
- **Minimal** (`$KIT/templates/minimal.html`): title, one content slide,
  thank-you. Best for starting clean.

Both contain identical CSS and JavaScript. Copy the template to the deck's folder,
set its `<title>`, and fill in the title slide and footer (`Your University`,
`Prof. Your Name`, `Course Name &middot; Term`, written with `&middot;` in the
file) with the user's details. The footer repeats on every slide; replace it in
every slide pasted from the showcase too, and delete showcase `.hint` chips.

## Building the deck

**Working loop:** the user dictates changes one at a time. Make the edit,
reload the deck where the user is viewing it (if you cannot drive their
browser, ask them to reload), then report what changed in a
line or two. The user reviews the reloaded slide and dictates the next change.

1. **Use only the user's content.** Never invent bullets, examples, numbers,
   quotes, or speaker notes. If a slide needs something the user has not given,
   leave a placeholder and ask.
2. Paste slide markup from the showcase. Read `$KIT/docs/style-guide.md` for the
   class names of every slide type and component.
3. Titles sit at the top on content slides (`.pad`) and are centered on the
   title page (`.center`) and section dividers (`.pad.mid`).
4. **No kickers** (`<div class="kick">`) and no unrequested labels, captions, or
   "what this shows" lines. Put on the slide what the user gave you.
5. **Images:** a slide with a title and one image keeps the image in normal flow
   inside `.pad`, never absolutely positioned. Bullets plus screenshots use the
   `.split` grid. A corner image (QR code, logo) goes first inside a `.bodyflow`
   block, with the text after it. Many small absolutely positioned screenshots:
   flatten them first with `$KIT/scripts/stitch_collage.py`.
6. **One type scale:** titles 76px, bullets 46px. Where 46px text cannot fit
   on one slide, use `<ul class="b dense">` (38px). When content overflows,
   shrink the image first, not the text. Never add inline `font-size` to titles
   or list items; the full scale is in `$KIT/docs/style-guide.md`.
7. **Section slides:** at the start of each section, add a running-outline slide
   (`.so-*`), by hand or with `$KIT/scripts/add_section_slides.py`.
8. **Results slides** (regression tables, paper figures): follow
   `$KIT/docs/results-slides.md`. Bullets interpret; the table recites.

## Speech bubbles

For quotes or "what people said": `.bubbles > .bubble > p`, with `.alt` for the
second color and `.frag` to reveal one per click. See the showcase.

## Live polls (optional; needs a poll server)

Read `$KIT/docs/live-polls.md` first. From `$KIT/polls/poll-slide-partial.html`,
put the styles into the deck's `<style>` once, one markup block per poll (with
its own `data-slot`, and the deck's footer text), and the key prompt plus script
before `</body>` once. Copy `$KIT/polls/qrcode.min.js` to `vendor/qrcode.min.js`
in the deck's folder. Ask the user for the server URL, session id and each
poll's slot. The questions live on the poll server, not in the deck; never
invent them. Polls start closed; `r` on the slide opens one. Never write a
password or token into the deck.

## Presenter view and notes

`S` opens a speaker window (current slide, next slide, notes, clock, timer). Notes
go in `<div class="notes">…</div>` inside a slide: only the user's words, or an
empty block. To present, serve the deck over HTTP
(`python3 -m http.server 8000` in its folder). See `$KIT/docs/presenter-and-pdf.md`.

## Live editing

The user can press `E` in the browser and edit slide text directly. Those edits
live only in the open page. If you can read the page's DOM (through a browser
tool), pull `document.documentElement.outerHTML`, diff its text against the
source file (ignore page numbers, counter values, and the `active`/`on`/`open`
classes the script adds), and merge the user's wording changes into the source.

## QA before showing the user

```bash
python3 $KIT/scripts/check_styles.py deck.html
bash $KIT/scripts/check_overflow.sh deck.html
```

`check_styles.py` must pass. `check_overflow.sh` (needs ImageMagick) checks
every slide with all reveals shown; open each flagged slide and judge it.

Then screenshot each new or changed slide and look at it:

```bash
bash $KIT/scripts/screenshot_slide.sh deck.html N /tmp/slideN.png
```

## PDF handouts

```bash
bash $KIT/scripts/export_pdf.sh deck.html [out.pdf] [--reveals bullets|all|none] [--compress printer|ebook|none]
```

One slide per page, selectable text, the deck file untouched. Mark live-only
elements `class="no-print"`.

## Publishing online

When the user wants a deck at a public URL, follow `$KIT/docs/publishing.md`
(Cloudflare Pages). Confirm with the user before every deploy; a published deck
is public to anyone with the link.
