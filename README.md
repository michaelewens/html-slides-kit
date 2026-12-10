# html-slides-kit

Single-file HTML lecture decks. Each deck is one `.html` file you open in a
browser. There is no build step, no framework and no server. The font loads
from Google Fonts; offline, the deck falls back to the system sans-serif.

![Title slide](docs/screenshots/title.png)

## What you get

- **One consistent look** on a fixed 16:9 stage, scaled to any screen.
- **Click-to-reveal builds**, animated charts, tabs, show/hide rows, live
  sliders, count-up numbers, hover definitions, speech bubbles.
- **Presenter view** (`S`): current slide, next slide, speaker notes, clock and timer.
- **PDF handouts** with selectable text, one slide per page.
- **Publish online** with one command on Cloudflare Pages; the guide is written
  so an AI agent can follow it. See [docs/publishing.md](docs/publishing.md).
- **Edit in the browser** (`E`): click any text on a slide and change it. The
  changes live only in the open page until you copy them into the `.html` file;
  reloading discards them.
- **Live content from web services** (optional). Because a deck is a web page, a
  slide can pull in live data. The included example is a poll slide: students
  answer on their phones and the results appear on the slide. It needs a poll
  server, which is not included; see [docs/live-polls.md](docs/live-polls.md).
- **A Claude Code skill**, so you can ask Claude to build and edit decks in this style.

## Slide formats

| | |
|---|---|
| ![Bullets](docs/screenshots/bullets.png) | ![Section slide with running outline](docs/screenshots/section-outline.png) |
| Bullets | Section slide with running outline |
| ![Animated chart](docs/screenshots/chart.png) | ![Two-column cards](docs/screenshots/cards.png) |
| Animated bar chart | Two-column cards |
| ![Tabs](docs/screenshots/tabs.png) | ![Live slider](docs/screenshots/slider.png) |
| Tabs | Live slider |
| ![Show/hide rows](docs/screenshots/accordion.png) | ![Speech bubbles](docs/screenshots/speech-bubbles.png) |
| Show/hide rows | Speech bubbles |

### Presenter view

![Presenter view](docs/screenshots/presenter-view.png)

### Live poll

![Live poll slide](docs/screenshots/live-poll.png)

## Quick start

```bash
git clone https://github.com/michaelewens/html-slides-kit.git
cd html-slides-kit
mkdir -p ~/my-course
cp templates/minimal.html ~/my-course/lecture1.html
open ~/my-course/lecture1.html     # macOS; on Linux: xdg-open; or double-click the file
```

Then edit the HTML in any text editor:

1. Replace `Presentation Title`, `Subtitle goes here`, `Prof. Your Name`,
   `Your University` and `Course Name &middot; Term` (the templates write the
   dot as `&middot;`, so search for that). The footer is written out on every
   slide, so slides pasted from the showcase need it replaced too.
2. Each slide is one `<section class="slide …">…</section>`. Copy the slide
   types you want from `templates/showcase.html` (open it in a browser to see
   them all) and paste them between the existing slides. The small grey
   `<div class="hint">` chips on some showcase slides are notes for you;
   delete them. Sliders and tabs also need their ids changed when copied:
   see [Interactive components](docs/style-guide.md#interactive-components).
3. Images go in a folder beside the deck (for example `images/`) and are
   referenced with a relative path.
4. Speaker notes go in `<div class="notes">…</div>` inside a slide.

Arrow keys or a click move forward. To make a PDF handout:

```bash
bash scripts/export_pdf.sh ~/my-course/lecture1.html
```

To present with the presenter view (`S`), serve the folder over HTTP; opened
straight from disk, the two windows may not stay in sync:

```bash
cd ~/my-course && python3 -m http.server 8000
# open http://localhost:8000/lecture1.html
```

## Documentation

- [Style guide and component catalog](docs/style-guide.md): every slide type, the type scale, keyboard shortcuts
- [Presenting and PDF export](docs/presenter-and-pdf.md): presenter view, handouts, the checks to run before presenting
- [Publishing online](docs/publishing.md): Cloudflare Pages, written for AI agents
- [Results slides](docs/results-slides.md): presenting regression tables and figures
- [Live poll slides](docs/live-polls.md): the optional poll example
- [Themes](themes/README.md): switching or making a color theme

## Using it with Claude Code

Install the skill:

```bash
mkdir -p ~/.claude/skills
cp -r claude-skill/html-slides ~/.claude/skills/
```

Edit the `KIT=` line in `~/.claude/skills/html-slides/SKILL.md` to point at where
you cloned this repo. Then ask Claude Code for slides in plain language.

### Creating a deck

Ask for it in one line, for example:

> Create a slide deck with the title "X Y Z" and add an introduction slide with points A, B and C.

Claude copies a template, fills in the title slide and footer, and adds the
slides you described.

You need to see the deck while you talk to Claude: a browser window beside the
terminal that you refresh after each change works, as does a terminal with a
built-in browser pane that Claude can reload.

### How it works in practice

"Do you just ask Claude to make a slide?" Yes. I dictate comments that have to
be put into the deck. Claude edits the deck and reloads it in a browser pane
next to the chat; I look at the slide and dictate the next change.

> **Me:** slide 11 should just be "Let's ask PE investors about AI"
>
> **Claude:** Slide 11 is now titled "Let's ask PE investors about AI", with the
> content unchanged. The split is reloaded.
>
> **Me:** the bullet with the answers is boring. Ideas on how to format that in
> a more interesting way? Maybe figure with speech bubbles?
>
> **Claude:** I rebuilt slide 11 with your speech-bubble idea: the question sits
> at the top, and the five answers are speech bubbles that appear one per click.
>
> **Me:** in the "equivalent" slide, switch the 2nd and third column
>
> **Claude:** I swapped the columns on slide 12. The slide still fits, and the
> split is reloaded.

### Rules that keep every deck consistent

The skill gives Claude a fixed set of rules, and two scripts check them, so a
deck stays clean after many rounds of edits:

- **One type scale.** Titles are always 76px and bullets 46px, with one smaller
  38px size allowed on a slide where text cannot fit otherwise. No per-slide
  font sizes. `scripts/check_styles.py` fails the deck if any creep in.
- **No overflow.** When a slide is too full, the image shrinks or the slide
  splits; the text does not shrink. `scripts/check_overflow.sh` renders every
  slide and flags any whose content reaches the footer.
- **Images never overlap titles.** A title-plus-image slide keeps the image in
  normal flow below the title; bullets plus screenshots use a two-column grid.
- **Only your content.** Claude does not invent bullets, examples, numbers,
  quotes or speaker notes, and adds no labels or captions you did not ask for.
- **Every slide is checked by eye.** Claude screenshots each new or changed
  slide and looks at it before reporting back.

## What is in the repo

```
templates/   minimal.html and showcase.html, the starting points
themes/      color themes (neutral is the default; navy is the alternative)
examples/    speech-bubbles.html
docs/        style guide, presenting and PDF export, publishing online, results slides, live polls
scripts/     PDF export, screenshots, style and overflow checks, section slides, image stitching
polls/       optional live-poll slide and its QR code library
claude-skill/  the Claude Code skill
```

## Requirements

- Any modern browser to view and present.
- For the scripts: Python 3, and Google Chrome or Chromium (PDF export,
  screenshots, overflow check).
- ImageMagick 7 (the `magick` command), for `check_overflow.sh`.
- The scripts are bash and run on macOS and Linux. If Chrome is somewhere
  unusual, set `CHROME=/path/to/chrome` before running them.
- Optional: Ghostscript (smaller PDFs), Pillow (`stitch_collage.py`).
- To publish online: Node.js and Cloudflare's `wrangler` (see
  [docs/publishing.md](docs/publishing.md)).

## License

MIT; see [LICENSE](LICENSE). `polls/qrcode.min.js` is the MIT-licensed `qrcode`
package; see [polls/THIRD_PARTY_LICENSES](polls/THIRD_PARTY_LICENSES).
