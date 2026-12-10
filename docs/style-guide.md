# Style guide and component catalog

Every deck built from this kit shares one look. Both templates contain all of the
CSS and JavaScript below, so using a component means pasting its slide markup.
`templates/showcase.html` has a working example of every slide type and
component listed here.

## Type and color

- **Font:** Source Sans 3 (Google Fonts), set by `*{font-family:'Source Sans 3',sans-serif;}`.
- **Colors** are CSS variables in one `:root` block (see `themes/`):
  `--accent`, `--accent-2`, `--red`, `--green`, `--gray`, `--lightgray`, `--headergray`, `--ink`.
- **Bullets:** small filled squares in `--accent`.

## One type scale

| Element | Size |
|---|---|
| Frame title (`.ftitle`) | 76px |
| Bullets (`ul.b li`) and numbered items (`ol.bn > li`) | 46px |
| Nested bullets (a list inside a list item) | 40px |
| Sub-line inside a bullet (`<small>`) | 34px |
| Bullets in the `.split` text column | 38px |
| Dense bullets (`<ul class="b dense">`), one slide at a time | 38px |

When content does not fit, shrink the image or split the slide first; use
`dense` only where 46px text cannot fit. `scripts/check_styles.py` enforces the
scale: one title rule at 76px, no inline `font-size` on titles or list items,
and every list-size rule declared in the deck with a `/* STYLE-OK: <rule start> */`
comment. The templates already carry those comments for the sizes above; a new
list size fails the check until you declare it.

## Layout

- **Fixed 16:9 stage** at 1920×1080, scaled to the window by `fit()`. It letterboxes
  and never reflows, so a slide looks the same on a laptop and a projector.
- **`.pad`** is the content box, anchored at the top: the frame title sits at the
  top and the body flows beneath it.
- **`.pad.mid`** centers its content. Use it for section dividers and the
  thank-you slide; the title page uses `.center`.
- **Footer** (`class="chrome"` on the `<section>`): thin rule, wordmark on the left
  (`.wm`), course and term in the center (`.ctr`), page number on the right (`.pg`).
  Page numbers are filled in by JavaScript, so adding or removing slides never
  breaks the numbering. A slide without footer elements should not have `chrome`.

## Adding a slide

Each slide is one `<section class="slide …">…</section>` inside
`<div class="deck-stage">`. Paste a slide's whole `<section>` from the showcase
between two existing slides, then replace its text.

## Slide types

| Type | Markup |
|---|---|
| Title page | `.center` with `.t-title`, `.t-sub`, `.t-meta` |
| Section divider | `.pad.mid > .d-wrap` with `.d-part` and `.d-title` |
| Section slide with running outline | `.so-wrap`: `.so-left > .so-title` + `.so-list` of `.so-cur` (current) and `.so-oth` (others). `scripts/add_section_slides.py` generates these. |
| Bullets | `.pad` with `h2.ftitle` + `ul.b > li` (add `<small>` inside an `li` for a sub-line) |
| Numbered list | `ol.bn > li`; nest a `ul.b` inside an item for sub-points |
| Question, then revealed answer | `.qa > .q` + `.a.frag` (the answer appears on click) |
| Two-column cards | `.cols` grid of `.card` (add `.warn` for a red header) |
| Text + screenshots | `.split > (.txt > ul.b) + (.media > img…)`; add `.media-left` to flip sides |
| Title + one image | the `<img>` in normal flow inside `.pad`, below the title (see below) |
| Corner image (QR code, logo) | inside `.bodyflow`, `<img class="corner-tr" style="width:NNNpx">` first, then the text (see below) |
| Looping animation | `.flow` of `.node` circles joined by `.link` bars (CSS only); a GIF or `<video autoplay loop muted>` drops in the same way |
| Speech bubbles | `.bubbles > .bubble > p`; `.bubble.alt` for the second color |

### Images: flow, not absolute positioning

For a slide that is a title plus one image, keep the image in normal flow:

```html
<div class="pad">
  <h2 class="ftitle">…</h2>
  <img src="images/figure.png" style="display:block; margin:20px auto 0; width:1100px;">
</div>
```

The image then always renders below the title, whether the title takes one line
or two. An absolutely positioned image with a hard-coded `top` overlaps the title
as soon as the title wraps. Keep `position:absolute` for composed slides only
(an arrow over a chart, a pinned callout).

For bullets plus screenshots, use `.split`; cap a tall screenshot with an inline
`max-height`. If a slide has many small absolutely positioned screenshots,
`scripts/stitch_collage.py` flattens them into one image first.

### Corner image

The text wraps around a corner image only when both sit inside a `.bodyflow`
block, with the image first:

```html
<div class="pad">
  <h2 class="ftitle">…</h2>
  <div class="bodyflow">
    <img class="corner-tr" src="images/qr.png" style="width:300px">
    <p class="bodyplain">Text that wraps around the image…</p>
  </div>
</div>
```

The image's negative top margin lifts it beside the title: about `-150px` for a
one-line title, `-70px` for two lines (override inline).

## Interactive components

| Component | Markup | Behavior |
|---|---|---|
| Click-to-reveal | add `class="frag"` to any element | → or click reveals the next `.frag` before moving to the next slide |
| Animated bar chart | `.chart > .bar > .barfill` with `style="--h:NN%"` | bars grow each time the slide opens |
| Show/hide rows | `.togglerow.no-advance > .tg > (.head + .body)` | clicking a head expands its body in place |
| Tabs | `.tabs.no-advance > .tab[data-tab=ID]` + `.tabpanel#ID` on the same slide | clicking a tab swaps the panel; tab ids must be unique in the deck |
| Live slider | `.widget.no-advance` with `<input type="range">` | the template's script computes a present value as you drag; for your own widget, change the element ids (`rate`, `rateval`, `pv`) and the formula in the script |
| Count-up numbers | `.metric > .big[data-count=N]` | counts from 0 to N when the slide opens |
| Hover definition | `.term > .tip` | hovering shows the definition |
| Speaker notes | `<div class="notes">…</div>` inside a slide | hidden on the slide; shown in the presenter view |

Put `no-advance` on any container that holds clickable controls, so clicking
inside it does not move to the next slide.

## Keyboard

| Key | Action |
|---|---|
| → · Space · Page Down · click | next reveal, then next slide |
| ← · Page Up | back |
| `S` | open the presenter view |
| `E` | toggle edit mode: click text on the slide and type (titles, bullets, cards, answers, labels, notes); `Esc` leaves it |
| `#N` in the URL | jump to slide N |

Keys typed into a text box (such as the poll key prompt) are never treated as
shortcuts.

**Showcase hint chips.** Some showcase slides carry a small grey
`<div class="hint">` saying how to use the slide ("click a row"). They are
notes for you; delete them from slides you copy.

**Edits made with `E` live only in the open page.** Reloading discards them.
Copy the changes into the `.html` file, or have your AI assistant read the live
page and merge them.

## Kickers are off

The small uppercase label above a frame title (`<div class="kick">`) is hidden by
CSS. It takes vertical space on every slide, so the templates do not use it.

## Changing the look

Swap the `:root` block for one from `themes/`, or edit the values. To change the
font, edit the Google Fonts `<link>` and the `font-family` rule. Leave the stage
classes (`.deck-viewport`, `.deck-stage`, `.slide`) alone.
