# Themes

A theme is one CSS `:root` block of color variables. Every color in a deck reads
from these, so switching themes means replacing that one block in the deck's
`<style>` (look for `/* === THEME: colors + type === */`).

| File | Accent |
|---|---|
| `neutral.css` | slate teal `#1f5f74` (default in the templates) |
| `navy.css` | navy `#2c3e8f` |

To make your own, copy a file and change the values. `--accent` colors titles on
the title page, bullets, charts and bubbles; `--accent-2` is the second bubble
color and the chart gradient. The font is set separately: change the Google
Fonts `<link>` in `<head>` and the `*{font-family:…}` rule.
