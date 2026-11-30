# Deploying to getquickfire.com

The site is built, committed and pushed to `main`. It is **already published to GitHub
Pages** — the workflow ran and `gh-pages` carries the new build (verified: the home page
is `Wild Rift China Server Meta — 143 Champions…`, and the old meme pages are gone).

But the domain does not point at GitHub Pages yet:

```
getquickfire.com  A  216.198.79.1      ← Vercel
```

That A record points at a Vercel project that is **not connected to this repository**
(the repo's deployment history contains only `github-pages` entries, no Vercel
deployments). So pushing to `main` updates GitHub Pages, but the domain keeps serving
Vercel — which still has the old meme site.

Pick one of the two routes below. Both are a few minutes of your time; Route A is the
better long-term setup.

---

## Route A — connect the repo to Vercel (recommended)

Keeps Vercel, and every future push deploys by itself.

1. Vercel dashboard → your project (the one with `getquickfire.com` attached)
2. **Settings → Git** → *Connect Git Repository*
   → `zuttohimadakara-art` → `meme-codex`
3. **Production Branch**: `main`
4. Save. Vercel deploys immediately.

The repo already contains `vercel.json`, `CNAME` and `api/geo.js`, so a static deploy
with the Functions route should work as-is.

> While you are in there: **Settings → Functions → Include Vercel IP geolocation → on.**
> `/api/geo` reads `x-vercel-ip-country` to decide whether the reader is in the EEA/UK/CH
> for the consent banner. Without it the site assumes the CMP region, which is the safe
> default but shows the notice to more people than necessary.

## Route B — point the domain at GitHub Pages (fastest)

The site is already published there and the `CNAME` file is in the build, so this is a
DNS change only.

1. Porkbun → *Domain* → `getquickfire.com` → *DNS Records*
2. **Replace** the `A` record `216.198.79.1` with GitHub Pages' addresses:

   | Type | Host | Value |
   |---|---|---|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |

   Or, if you prefer a CNAME, use `zuttohimadakara-art.github.io`.
3. Leave the `CNAME` file alone — GitHub Pages needs it to serve the custom domain.

DNS changes take a few minutes to propagate.

## Route C — the CLI

If you would rather authenticate locally:

```bash
npm i -g vercel
cd <this repo>
vercel login
vercel link                 # pick the project that owns getquickfire.com
vercel --prod
```

`vercel link` writes a `.vercel/project.json`; add it to `.gitignore` if you use this
route so it does not end up in the repository.

---

## After it is live

Check these three URLs:

- `https://getquickfire.com/` — the tier list
- `https://getquickfire.com/c/aatrox/` — a champion page
- `https://getquickfire.com/mlbb/` — Mobile Legends

Then submit the new sitemap in Google Search Console: `https://getquickfire.com/sitemap.xml`
— it now lists 296 URLs instead of 2.

---

## One thing that still needs your input

**Microsoft Clarity** is wired up but deliberately disabled: `CLARITY_ID` in
`consent.js` is empty, so no analytics are sent anywhere until you put your own project
id in it. Set it and Clarity starts loading — but only after the reader consents.

**AdSense** is live under your publisher id `pub-7628709998264706` (already in
`ads.txt`). The consent banner is Google's certified IAB TCF CMP, which is what makes
personalised ads work in the EEA.
