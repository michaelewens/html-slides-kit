# Style guide and component catalog

Every deck built from this kit shares one look. Both templates contain all of the
CSS and JavaScript below, so using a component means pasting its slide markup.
`templates/showcase.html` has a working example of each one.

## Type and color

- **Font:** Source Sans 3 (Google Fonts), set by `*{font-family:'Source Sans 3',sans-serif;}`.
- **Colors** are CSS variables in one `:root` block (see `themes/`):
  `--accent`, `--accent-2`, `--red`, `--green`, `--gray`, `--lightgray`, `--headergray`, `--ink`.
- **Bullets:** small filled squares in `--accent`.

## One type scale

| Element | Size |
|---|---|
| Frame title (`.ftitle`) | 76px |
| Bullets (`ul.b li`) | 46px |
| Dense bullets (one sanctioned smaller size, per slide) | 38px |

When content does not fit, shrink the image or split the slide; do not shrink the
text. `scripts/check_styles.py` enforces this: exactly one title size, no inline
`font-size` on titles or list items, and every bullet-size rule declared with a
`/* STYLE-OK: <selector-prefix> */` comment.

## Layout

- **Fixed 16:9 stage** at 1920×1080, scaled to the window by `fit()`. It letterboxes
  and never reflows, so a slide looks the same on a laptop and a projector.
- **`.pad`** is the content box, anchored at the top: the frame title sits at the
  top and the body flows beneath it.
- **`.pad.mid`** centers its content. Use it for the title page and section dividers.
- **Footer** (`class="chrome"` on the `<section>`): thin rule, wordmark on the left
  (`.wm`), course and term in the center (`.ctr`), page number on the right (`.pg`).
  Page numbers are filled in by JavaScript, so adding or removing slides never
  breaks the numbering.

## Slide types

| Type | Markup |
|---|---|
| Title page | `.center` with `.t-title`, `.t-sub`, `.t-meta` |
| Section divider | `.pad.mid > .d-wrap` with `.d-part` and `.d-title` |
| Section slide with running outline | `.so-wrap`: `.so-left > .so-title` + `.so-list` of `.so-cur` (current) and `.so-oth` (others). `scripts/add_section_slides.py` generates these. |
| Bullets | `.pad` with `h2.ftitle` + `ul.b > li` (add `<small>` inside an `li` for a sub-line) |
| Numbered list | `ol.bn > li` |
| Two-column cards | `.cols` grid of `.card` (add `.warn` for a red header) |
| Text + screenshots | `.split > (.txt > ul.b) + (.media > img…)`; add `.media-left` to flip sides |
| Title + one image | put the `<img>` in normal flow inside `.pad`, below the title (see below) |
| Corner image (QR code, logo) | `<img class="corner-tr" style="width:NNNpx">` as the first child of the body; text wraps around it |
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

For bullets plus screenshots, use `.split`. If a slide has many small
screenshots, `scripts/stitch_collage.py` flattens them into one image first.

## Interactive components

| Component | Markup | Behavior |
|---|---|---|
| Click-to-reveal | add `class="frag"` to any element | → or click reveals the next `.frag` before moving to the next slide |
| Animated bar chart | `.chart > .bar > .barfill` with `style="--h:NN%"` | bars grow each time the slide opens |
| Show/hide rows | `.togglerow.no-advance > .tg > (.head + .body)` | clicking a head expands its body in place |
| Tabs | `.tabs.no-advance > .tab[data-tab=ID]` + `.tabpanel#ID` | clicking a tab swaps the panel |
| Live slider | `.widget.no-advance` with `<input type="range">` | script updates an output as you drag (the showcase computes a present value) |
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
| `E` | toggle edit mode: click any text on the slide and type |
| `#N` in the URL | jump to slide N |

## Kickers are off

The small uppercase label above a frame title (`<div class="kick">`) is hidden by
CSS. It takes vertical space on every slide, so the templates do not use it.

## Changing the look

Swap the `:root` block for one from `themes/`, or edit the values. To change the
font, edit the Google Fonts `<link>` and the `font-family` rule. Leave the stage
classes (`.deck-viewport`, `.deck-stage`, `.slide`) alone.
