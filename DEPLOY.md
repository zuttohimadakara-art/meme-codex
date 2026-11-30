# Deploying to getquickfire.com

## The topology (read this first)

There are **two repositories**, and they hold the same tree:

| Repo | Role |
|---|---|
| `zuttohimadakara-art/quickfire` | **the deploy source.** The Vercel project that owns `getquickfire.com` watches this repo's `main` branch. |
| `zuttohimadakara-art/meme-codex` | the working copy, and the repo the GitHub Pages workflow publishes to `gh-pages`. |

They were forked from each other at `ce4dd38`, so they share a history. **A change only
goes live if it is pushed to `quickfire`.**

```bash
git remote add quickfire https://github.com/zuttohimadakara-art/quickfire.git
git push quickfire main:main
```

Push to both and they stay in step:

```bash
git push origin main && git push quickfire main:main
```

---

## What happens on a push

1. **Vercel** deploys `main` of `quickfire` to production → `getquickfire.com`.
   Typically live within a minute. The `vercel[bot]` deployment shows up in the
   repo's *Deployments* tab.
2. **GitHub Pages** publishes the same tree to the `gh-pages` branch of whichever
   repo you pushed to. Because the build contains a `CNAME` file, GitHub Pages
   redirects its own URLs to `getquickfire.com`, so the Pages deployment is a
   mirror, not a second site.

---

## Before you push: regenerate the site

The HTML is generated. If you have changed anything under `data/`, rebuild first:

```bash
python tools/build_wr_data.py      # re-fetch Wild Rift CN + Data Dragon
python tools/build_mlbb_data.py    # re-fetch Mobile Legends
python tools/build_meta.py         # emit every page, the sitemap and the data
python tools/validate.py           # links, JSON-LD, sitemap, images
```

`tools/validate.py` must pass before a push — it is what catches a broken
canonical or a dead internal link across 297 pages.

---

## DNS

`getquickfire.com` resolves to `216.198.79.1`, which is Vercel. Leave it alone
unless you are moving off Vercel.

If you ever want GitHub Pages to serve the domain instead, replace that A record
with GitHub's addresses (`185.199.108.153`, `.109.153`, `.110.153`, `.111.153`)
and keep the `CNAME` file. GitHub Pages already has the build.

---

## URL shapes

`vercel.json` sets `trailingSlash: true` and `cleanUrls: true`, so:

- every directory page has a trailing slash — `/c/aatrox/`, `/rank/4/`, `/about/`
- `about` and `privacy` are **directories** (`about/index.html`), not flat files,
  because a flat `about.html` cannot have the trailing slash Vercel redirects to
- the geo function is at `/api/geo` (Vercel) — `consent.js` tries `/api/geo`
  first and falls back to `/geo` for Cloudflare Pages

---

## Still needs your input

**Microsoft Clarity** is wired up but deliberately disabled: `CLARITY_ID` in
`consent.js` is empty, so no analytics are sent anywhere until you put your own
project id in it. Set it and Clarity starts loading — but only after the reader
consents.

**AdSense** is live under `pub-7628709998264706` (already in `ads.txt`). The
consent banner is Google's certified IAB TCF CMP, which is what makes
personalised ads work in the EEA.

**One thing is missing that we could not find a source for:** the Wild Rift
item/rune builds that wrchina.gg publishes from the China-server leaderboard.
Tencent exposes no public endpoint for them. The MLBB builds are there, because
that source publishes them.
