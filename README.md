# Moba Meta

> The China-server meta, decoded. Wild Rift win/pick/ban for every champion from Tencent's own
> China-server statistics, plus Mobile Legends: Bang Bang hero meta and the builds actually played.

Live: **https://getquickfire.com**

---

## Where the data comes from

### Wild Rift — the China server

Tencent publish their own Wild Rift CN ranked statistics at
[lolm.qq.com/act/a20220818raider](https://lolm.qq.com/act/a20220818raider/index.html) (国服数据).
That page reads the 掌上英雄联盟 API. **This site reads the same API**, not a mirror of the page.

| Endpoint | Gives |
|---|---|
| `mlol.qt.qq.com/go/lgame_battle_info/hero_rank_list_v2` | every champion, every bracket, every lane |
| `mlol.qt.qq.com/go/lgame_battle_info/hero_rank_data_v2?hero_id=` | one champion's matchups |
| `game.gtimg.cn/.../heroList/hero_list.js` | champion names, roles, lanes, art |

The encoding is **positional, not named**:

```
rank_level  0 all ranks          lane  position  1 中路   Mid
            1 钻石及以上  Diamond+               2 上单   Top
            2 大师及以上  Master+               3 发育路 Bot
            3 王者        King                  4 辅助   Support
            4 峡谷之巅超越者 Sovereign           5 打野   Jungle
```

`strength_level` (0–5) **is** the tier: S+ S A B C D. `strength` is the rank inside that
bracket and lane. `*_float` is the change against the bracket average.

The big tier-list endpoint throttles hard. When it does, the pipeline falls back to
one request per champion — the same API, a different path, and the same grid falls out.

English names, titles and ability text come from Riot's Data Dragon. Champion ids are
identical on both sides (Aatrox is `10002` on Riot's side *and* Tencent's), so the two
datasets join exactly — no name matching, no guessing.

### Mobile Legends: Bang Bang

The official ranked hero statistics that [mobilelegends.com/rank](https://www.mobilelegends.com/rank)
publishes, served by the community API behind it:

```
mlbbdex.com/api/v1/heroes                 the roster
mlbbdex.com/api/v1/rankings               win / pick / ban + tier
mlbbdex.com/api/v1/heroes/<slug>/builds   builds actually played
mlbbdex.com/api/v1/heroes/<slug>/counters measured counters
```

The builds payload is the interesting one — by position, then by rank:

```json
{"Roam": {"all": [{
  "items": ["Fleeting Time","Guardian Helmet","Dominance Ice"],
  "emblem": "Tank",
  "talents": ["Agility","Wilderness Blessing","Concussive Blast"],
  "spell": "Petrify", "winRate": 55.32, "pickRate": 7.3}]}}
```

---

## Architecture

```
tools/build_wr_data.py    fetch + normalise Wild Rift  -> data/wr.json
tools/build_mlbb_data.py  fetch + normalise MLBB        -> data/mlbb.json
        │
        │  tools/build_meta.py
        ▼
index.html                the tier list, every champion × lane × bracket
c/<slug>/index.html       one static page per champion
rank/<n>/index.html       one page per rank bracket
lane/<lane>/index.html    one page per lane
tier/<tier>/index.html    one page per tier
mlbb/index.html           Mobile Legends meta
mlbb/<slug>/index.html    one static page per MLBB hero
data/index.json           light index
data/champions/<slug>.json
sitemap.xml robots.txt llms.txt
```

### The rules that matter

**The DOM is the data.** The tier table arrives complete — every champion, on every lane, in
every bracket, already in the page as a `<tr>` with its filters in `data-attributes`. The
client hides and shows those rows. No second copy of the data is ever downloaded, and the
page is usable the moment the HTML lands.

**Progressive enhancement everywhere.** The filter chips are real links to real landing
pages (`/rank/1/`, `/lane/mid/`, `/tier/S/`), so the site works with JavaScript disabled
and every filter has its own indexable URL.

**Data is never cached by the service worker.** The shell, the CSS and the images are
cached. `/data/*.json` is network-only, every time. On a statistics site a stale win rate
is a factual error, not a cosmetic one.

**The tiers are the source's own.** Tier letters come from the source data's strength
ranking, not from a formula written here.

---

## The bot policy

`robots.txt` is split in two on purpose:

- **Citation and search bots are welcome** — OpenAI Search, ChatGPT-User, Perplexity,
  Claude, Mistral, Google-Extended. They read the site, cite it, and send readers here.
- **Pure-training crawlers are refused** — GPTBot, anthropic-ai, CCBot, Bytespider,
  Applebot-Extended, and the SEO scrapers.

The AI rules deliberately sit *outside* `User-agent: *`, so the citation tier keeps
working. The blanket `Disallow: /*?*` other sites use is **not** used here: our own
assets carry a `?v=` version, and blocking query strings would stop Google from
rendering the pages at all.

The reasoning is written out in `about.html` rather than left implicit.

---

## Build

```bash
python tools/build_wr_data.py      # fetch + normalise Wild Rift
python tools/build_mlbb_data.py    # fetch + normalise Mobile Legends
python tools/build_meta.py         # emit the site
python tools/validate.py           # links, JSON-LD, sitemap, images
python tools/make_brand.py         # icons, OG card, offline + 404 pages
```

### Adding a champion

Champions come from the API, not by hand — so the corpus grows by itself. To correct an
entry or add a note, edit the generated `data/wr.json` and re-run `tools/build_meta.py`.

---

## Layout

```
index.html          the tier list
app.js              filtering, search, share, install, alerts
style.css           the whole design system
i18n.js             12 locales, UI translation
consent.js          Google IAB TCF CMP + AdSense + gated Clarity
sw.js               service worker (data is never cached)
manifest.webmanifest
data/               wr.json, mlbb.json, index.json, champions/
c/ rank/ lane/ tier/ mlbb/   generated pages
tools/              the pipeline
```

---

## Deploy

Static output, deployed from the repository. `vercel.json` handles the host config and the
GitHub Pages workflow publishes the same tree to `gh-pages`.

- Vercel: `vercel --prod` (or connect the repo and push)
- GitHub Pages: push to `main`, the workflow deploys it
- CNAME is `getquickfire.com` in both places

---

## Disclaimer

Unofficial and non-commercial. Not endorsed by Riot Games, Tencent or Moonton. Game names
and assets belong to their respective owners. This site publishes statistics, not opinions
about the people who play the games.
