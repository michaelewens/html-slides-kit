# Publishing decks online (Cloudflare Pages)

Written for an AI coding agent (Claude Code or similar) acting for a user who wants
their decks at a public URL. A person can follow it too.

Every deck is one HTML file plus its images, so any static host works. This
guide uses Cloudflare Pages: one command to deploy, a free `*.pages.dev`
address, and optional custom domains.

## Rules for the agent

- **Publishing makes the deck public.** Anyone with the URL can open it, and it
  may be cached. Confirm with the user before every deploy, and say which
  decks will go up.
- **Never write tokens, passwords or API keys** into the site folder, a deck,
  or a script. `wrangler login` stores credentials outside the project.
- **Deploy a dedicated folder,** never a whole project directory: only what is
  in the folder you name gets uploaded.
- Report the URL after each deploy, and open it to confirm the deck loads.

## One-time setup

1. **Install the Cloudflare CLI** (`wrangler`, needs Node.js):

   ```bash
   npm install -g wrangler
   wrangler --version
   ```

2. **Log in.** This opens a browser for the user to approve; the user has to
   do this step.

   ```bash
   wrangler login
   wrangler whoami      # confirms which account is active
   ```

3. **Create a site folder** that holds only what should be public. Give each
   deck its own folder with an `index.html`, so URLs end cleanly:

   ```
   site/
     index.html                      landing page (without it the site's root address shows an error)
     _redirects                      optional short links (see below)
     fall-2026/
       corporate-finance/
         lecture-01/
           index.html                the deck
           images/…                  images the deck uses, same relative paths
           vendor/qrcode.min.js      only if the deck has poll slides
   ```

   Keep `site/` outside any git repository (for example `~/slides-site/`), and
   record its location and the project name where future sessions will find
   them (the project's notes or CLAUDE.md). `wrangler pages project list` shows
   existing projects.

   Copy a deck in with everything its relative paths point to. Before copying,
   list the deck's `src=`, `href=` and CSS `url(...)` targets that are relative paths (skip
   any starting with `http://`, `https://`, `data:` or `#`, such as the Google
   Fonts link) and check that each one exists in the new location. A path
   that climbs out of the deck's folder (`../`) must be rewritten: copy the
   file into the deck's folder and point the path there.

4. **Create the Pages project.** Ask the user for a name (lowercase letters,
   numbers, hyphens). Names are unique across all of Cloudflare, so a common
   one like `my-slides` may be taken; the command says so, and you pick another.
   If the user has more than one Cloudflare account, set
   `CLOUDFLARE_ACCOUNT_ID` to the right one first.

   ```bash
   wrangler pages project create my-slides --production-branch main
   ```

## Deploy

```bash
wrangler pages deploy site --project-name my-slides --branch main
```

The deck is then at `https://my-slides.pages.dev/fall-2026/corporate-finance/lecture-01/`.
Deploying again replaces the site with the folder's current contents, so a deck
removed from `site/` disappears from the web on the next deploy.

To check what is live: `wrangler pages deployment list --project-name my-slides`.

## Short links

A file named `_redirects` at the top of `site/` maps short paths to decks, one
per line: source, destination, status code.

```
/l1  /fall-2026/corporate-finance/lecture-01/  302
```

`https://my-slides.pages.dev/l1` then opens the deck. Use `302` (temporary) so
the link can be repointed later. Redeploy after editing the file.

## Your own domain

Custom domains are added in the Cloudflare dashboard, not with `wrangler`:
open the Pages project, add a custom domain (for example
`slides.example.edu`), and follow the DNS instructions shown. This is the
user's step, since it needs access to the domain's DNS.

## Decks with live poll slides

A poll slide talks to a separate poll server (see [live-polls.md](live-polls.md)).
The server has to allow the published site's origin (for example
`https://my-slides.pages.dev`, or the custom domain) in its CORS settings. What
fails without it depends on the server: if it blocks the origin entirely, the
slide shows "Cannot reach the poll server"; if it allows reads from anywhere but
restricts writes, the question shows but opening, revealing and closing fail.
Add the origin on the server before class, not after the first failure.

## Checklist after a deploy

1. Open the deck URL in a private window (no saved keys); the title slide shows
   and arrow keys move through it.
2. Jump to a slide with images (`…/lecture-01/#5`); the images load.
3. Press `S`; the presenter view opens and follows the main window. If you
   cannot open a browser yourself, ask the user to check this one.
4. If the deck has polls: the question and QR code appear on the poll slide.
   If it says "Cannot reach the poll server", the server is down or does not
   allow the site's origin (above); the rest of the deck still works, so the
   lecture can go on and the poll can run from the server's own page.
5. Tell the user the URL and any short link.
