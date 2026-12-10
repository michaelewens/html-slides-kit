# Live poll slides (optional)

A poll slide shows a question and a QR code. Students scan the code and answer
on their phones. The slide shows a live count of answers, and when you reveal
the results it shows the distribution: bars for multiple choice, a wall of cards
for free text.

![Live poll slide](screenshots/live-poll.png)

**This is an example, not a poll service.** Because a deck is a web page, a
slide can show live content from a web service. The poll slide is one example
of that. The questions, answers and student page live on a separate poll server,
which this kit does not include. Any server that implements the API below will
work with the slide as written, or you can adapt the script to a service you
already use. Everything else in the kit works without a server.

## Adding a poll slide

1. Copy `polls/poll-slide-partial.html`. It has three marked blocks:
   - **Styles** go inside the deck's `<style>`, once per deck.
   - **Markup** is one `<section class="slide chrome poll-slide" data-slot="1">`, once per poll.
   - **Key prompt and script** go before `</body>`, once per deck.
2. Copy `polls/qrcode.min.js` to `<deck folder>/vendor/qrcode.min.js`. Serve it
   locally rather than from a CDN: a classroom network that blocks outside
   scripts would otherwise take the QR code down.
3. Set the server and session at the top of the script:

   ```js
   const API     = "https://polls.example.com";
   const SESSION = 15;  // session id on the server
   ```

4. On each poll slide, set `data-slot` to the poll's position in the session
   (1-based). A slide can use a different session with `data-session="16"`.

Several polls in one deck means several copies of the markup block
(`data-slot="1"`, `"2"`, `"3"`) and still one script. Elements inside a poll
slide are found by `data-el`, not `id`, so the copies never collide, and the
poll keys act only on the slide that is on screen.

The slide assumes the poll server needs no password, and never blocks the deck
with a login screen. If your server does protect its actions, it answers them
with `401`; the slide then asks for a key (with a Cancel button), retries the
action with `Authorization: Bearer <key>`, and keeps the key in the browser's
`localStorage`, which only pages from the deck's own origin can read. Never put
a password or token in the deck file.

## In class

| Key | Effect |
|---|---|
| `v` | reveal results, or hide them if already revealed |
| `h` | hide results |
| `c` | close the poll (stop accepting answers) |
| `r` | reopen the poll and restart its clock |
| `n` / `p` | next / previous page of free-text answers |

Reveal is `v`, not Space, because Space advances the slide.

Polls start closed: loading the deck, or clicking through it before class, does
not open them. Press `r` on the poll slide when you want answers.

Until you reveal, the bars stay flat and the counts hidden, so nobody reads the
distribution off the screen while the room is still answering. The large counter
shows only how many have answered.

### Free-text answers

Free-text answers show as cards. Identical answers merge into one card with a
`×N` badge. The type shrinks until everything fits, down to 26px; below that the
wall pages instead (`n` / `p`), with the range and page number in the status line.

## Requirements on the server side

- **CORS:** the server must allow the origin the deck is served from (and the
  `Authorization` header, if it uses keys). A deck opened from `file://` has no usable origin:
  serve it over HTTP, for example `python3 -m http.server 8000` in the deck's
  folder.
- **If it uses keys: header auth, not cookies.** The deck and the API are on
  different sites, so a login cookie would be third-party, and some browsers
  drop it. The slide sends `Authorization: Bearer <key>` instead.

## API the slide expects

| Call | Returns / does |
|---|---|
| `GET /api/sessions/:id` | `{ classSize }` |
| `GET /api/polls?sessionId=:id` | array of polls: `{ id, position, question, type, options, status, activatedAt, revealedAt }`. `type` is `"free_text"` for free text; `options` is an array or a JSON string of one; `status` is `"active"` when open. |
| `POST /api/polls/:id/activate` | opens the poll; returns the poll object |
| `POST /api/polls/:id/reveal` | returns `{ results }`, an object mapping each answer to its count |
| `POST /api/polls/:id/hide` | hides results |
| `POST /api/polls/:id/close` | closes the poll |
| WebSocket `/ws` | the slide sends `{ type: "join", role: "projector", sessionId }` and listens for `poll_activated` (`{ poll }`), `response_count` (`{ pollId, count }`), `results_revealed` (`{ pollId, results }`), `results_hidden` and `poll_closed` (`{ pollId }`) |
| `GET /?s=:session` | the student answer page (the QR code points here) |

Reads need no key, so the question appears as soon as the deck loads. Writes
may require the bearer header; a `401` makes the slide ask for the key.

## When something goes wrong

| Symptom | Likely cause |
|---|---|
| "Cannot reach the poll server" on the slide | Wrong `API` address, server down, or the server blocks the deck's origin. The rest of the deck still works. |
| "Server refused (403)" in the status line | The server allows reads but not writes from the deck's origin: fix its CORS settings. |
| Key prompt keeps coming back | The server rejects the key; Cancel and check it on the server. |
| Slide stuck on "Loading the poll…" | The script stopped early: check the browser console. |
| Slide blank or no QR code | `vendor/qrcode.min.js` missing, or `SESSION`/`SLOT` point at nothing. |
| Answers arrive but nothing moves | Bars stay hidden until reveal; watch the counter. |

If the slide cannot connect during class, run the poll from your server's own
admin page instead; the rest of the deck keeps working.
