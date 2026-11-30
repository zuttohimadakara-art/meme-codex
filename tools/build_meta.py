#!/usr/bin/env python3
"""
Moba Meta — static site generator.

Reads data/wr.json (Wild Rift, China server) and data/mlbb.json (Mobile
Legends: Bang Bang) and emits the whole site:

    index.html              tier list, filterable by bracket / lane / tier
    c/<slug>/index.html     one static page per Wild Rift champion
    rank/<key>/index.html   one page per rank bracket
    lane/<slug>/index.html  one page per lane
    tier/<letter>/index.html one page per tier
    mlbb/index.html         Mobile Legends meta
    mlbb/<slug>/index.html  one static page per MLBB hero
    data/index.json         light index the client filters against
    data/champions/<slug>.json
    sitemap.xml robots.txt llms.txt

Every page is server-rendered, so the site is fully readable with JavaScript
disabled and every champion is indexable on its own URL — which is the whole
point of the wrchina.gg pattern.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE = {
    "domain": "getquickfire.com",
    "name": "Moba Meta",
    "tagline": "The China-server meta, decoded.",
    "description": (
        "Wild Rift China server meta and Mobile Legends: Bang Bang builds — "
        "win rate, pick rate, ban rate, real builds and counters, updated daily."
    ),
    "adsense_client": "ca-pub-7628709998264706",
    "adsense_publisher": "pub-7628709998264706",
    "locale": "en_US",
    "lang": "en",
}

NAV = [
    ("Wild Rift", "/", "nav_wildrift"),
    ("Mobile Legends", "/mlbb/", "nav_mlbb"),
    ("Counters", "/counters/", "nav_counters"),
    ("About", "/about.html", "nav_about"),
]

TIER_ORDER = ["S+", "S", "A", "B", "C", "D"]
LANE_SLUGS = {"1": "mid", "2": "top", "3": "bot", "4": "support", "5": "jungle"}
LANE_LABELS = {"1": "Mid", "2": "Top", "3": "Bot", "4": "Support", "5": "Jungle"}
LANE_ZH = {"1": "中路", "2": "上单", "3": "发育路", "4": "辅助", "5": "打野"}
RANK_LABELS = {"1": "Diamond+", "2": "Master+", "3": "King", "4": "Sovereign"}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def esc(text) -> str:
    if text is None:
        return ""
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def jsonld(obj) -> str:
    dumped = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return dumped.replace("</", "<\\/").replace("\n", " ")


def slugify(value: str) -> str:
    value = (value or "").lower().strip().replace("'", "").replace("’", "")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def read_json(path: str):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")


def write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# --------------------------------------------------------------------------
# Shell
# --------------------------------------------------------------------------


def head_html(title, description, canonical, image="", body_class="",
              extra_head="", robots="index, follow, max-image-preview:large",
              pill="", date_text="") -> str:
    domain = SITE["domain"]
    og_image = image or f"https://{domain}/img/og/brand.png"
    body_attrs = f' class="{body_class}"' if body_class else ""
    nav = "".join(f'<a href="{h}" class="nav-link" data-i18n="{k}">{esc(t)}</a>'
                  for t, h, k in NAV)
    return f"""<!DOCTYPE html>
<html lang="{SITE['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="{robots}">
<meta name="google-adsense-account" content="{SITE['adsense_client']}">
<meta name="theme-color" content="#0a0a0a">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE['name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image)}">
<meta property="og:locale" content="{SITE['locale']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(og_image)}">
<link rel="icon" type="image/svg+xml" href="/img/brand/favicon.svg">
<link rel="apple-touch-icon" href="/img/brand/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://game.gtimg.cn" crossorigin>
<link rel="preconnect" href="https://ddragon.leagueoflegends.com" crossorigin>
<link rel="stylesheet" href="/style.css?v=10">
<script src="/i18n.js?v=10"></script>
<script defer src="/app.js?v=10"></script>
<script defer src="/consent.js"></script>
{extra_head}
</head>
<body{body_attrs}>
<a class="skip" href="#main" data-i18n="skip">Skip to content</a>
<header class="site-header" id="siteHeader">
  <div class="header-inner">
    <a href="/" class="logo" aria-label="{esc(SITE['name'])} home">
      <span>Moba<span class="accent">Meta</span></span>
    </a>
    <nav class="primary-nav" aria-label="Primary">{nav}</nav>
    <div class="header-search">
      <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.34-4.34"></path>
      </svg>
      <input type="search" id="searchInput" placeholder="Search champions…" autocomplete="off"
             aria-label="Search champions" data-i18n-ph="search_ph" data-i18n-aria="search_label">
    </div>
    <div class="meta-info">
      <span class="pill" id="patch">{esc(pill)}</span>
      <span class="pill" id="ddate">{esc(date_text)}</span>
      <button type="button" class="pill pill-btn pill-solo" id="notify-btn" aria-haspopup="dialog"
              data-i18n="notify">Alerts</button>
      <select class="pill lang-sel" id="langSel" aria-label="Language"></select>
      <button type="button" class="pill pill-btn" id="share-btn" data-i18n="share">Share</button>
      <button type="button" class="pill pill-btn pill-solo" id="install-btn" hidden
              data-i18n="install_app">Install app</button>
    </div>
  </div>
</header>
"""


def footer_html(count: int, extra: str = "") -> str:
    year = _dt.date.today().year
    return f"""<footer class="site-footer">
  <div class="section-inner">
    <p class="foot-note" data-i18n="foot_note">Unofficial reference. Wild Rift data comes from
    Tencent's own China-server statistics; Mobile Legends data comes from the official ranked
    statistics. Not endorsed by Riot Games, Tencent or Moonton.</p>
    <p class="foot-links">
      <a href="/about.html" data-i18n="foot_about">About</a> ·
      <a href="/privacy.html" data-i18n="foot_privacy">Privacy</a> ·
      <a href="/llms.txt">llms.txt</a> ·
      <a href="/sitemap.xml" data-i18n="foot_sitemap">Sitemap</a>
    </p>
    <p class="foot-copy">© {year} {esc(SITE['name'])}. {count} entries indexed.</p>
  </div>
</footer>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Wild Rift
# --------------------------------------------------------------------------


def champ_card(champ: dict, stat: dict | None, eager: bool = False) -> str:
    loading = "eager" if eager else "lazy"
    s = stat or {}
    lanes = ",".join(LANE_SLUGS.get(l, l) for l in champ.get("lanes", []))
    meta = []
    if s:
        meta.append(f"{s.get('win', 0):.1f}% win")
        meta.append(f"{s.get('pick', 0):.1f}% pick")
    meta.append(champ.get("name_zh", ""))
    tier = s.get("tier", "")
    return (
        f'<a class="meme-card champ-card tier-{esc(tier.replace("+", "plus"))}" href="{esc(champ["url"])}"'
        f' data-slug="{esc(champ["slug"])}" data-game="wr"'
        f' data-lanes="{esc(lanes)}" data-tier="{esc(tier)}"'
        f' data-rank="{esc(champ.get("ranks", ""))}"'
        f' data-name="{esc((champ.get("name") or "").lower())}"'
        f' data-name-zh="{esc(champ.get("name_zh", ""))}"'
        f' data-roles="{esc(",".join(champ.get("roles", [])))}">'
        f'<span class="card-media">'
        f'<img src="{esc(champ.get("avatar", ""))}" alt="{esc(champ.get("name", ""))}"'
        f' loading="{loading}" decoding="async" width="120" height="120">'
        f'</span>'
        f'<span class="card-body">'
        f'<span class="card-title">{esc(champ.get("name", ""))}'
        + (f' <span class="tier-badge">{esc(tier)}</span>' if tier else "")
        + '</span>'
        f'<span class="card-meta">{esc(" · ".join(meta))}</span>'
        f'</span></a>'
    )


def readable_date(stat_date: str) -> str:
    """20261129 -> 2026-11-29"""
    s = str(stat_date or "")
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}" if len(s) == 8 else (s or "")


def wr_home(wr: dict) -> str:
    meta = wr["meta"]
    champs = wr["champions"]
    ranks = meta["ranks"]
    stat_date = meta.get("stat_date", "")
    date_readable = readable_date(stat_date)

    # The tier table carries EVERY champion, on EVERY lane, in EVERY bracket —
    # one row each. The client filters those rows in place, so switching
    # bracket is instant and the URL stays shareable, and a crawler sees the
    # whole meta without running any JavaScript.
    table_rows = []
    for champ in champs.values():
        for lane_key, lane_stats in (champ.get("stats") or {}).items():
            for rank_key, s in lane_stats.items():
                table_rows.append((rank_key, lane_key, s.get("rank", 999), champ, lane_key, s))
    table_rows.sort(key=lambda r: (r[0], r[1], r[2]))

    rows_html = []
    for rank_key, _lane_sort, _strength, champ, lane, s in table_rows:
        d = s.get("d_win", 0)
        arrow = "▲" if d > 0 else ("▼" if d < 0 else "")
        rows_html.append(
            f'<tr data-slug="{esc(champ["slug"])}" data-rank="{esc(rank_key)}"'
            f' data-lane="{esc(LANE_SLUGS.get(lane, lane))}"'
            f' data-tier="{esc(s["tier"])}"'
            f' data-name="{esc((champ.get("name") or "").lower())}"'
            f' data-name-zh="{esc(champ.get("name_zh", ""))}"'
            f' data-roles="{esc(",".join(champ.get("roles", [])))}">'
            f'<td class="c-name"><a href="{esc(champ["url"])}">{esc(champ["name"])}</a>'
            f'<span class="c-zh">{esc(champ.get("name_zh", ""))}</span></td>'
            f'<td><span class="tier-badge tier-{esc(s["tier"].replace("+", "plus"))}">{esc(s["tier"])}</span></td>'
            f'<td>{esc(LANE_LABELS.get(lane, lane))}</td>'
            f'<td>{esc(RANK_LABELS.get(rank_key, rank_key))}</td>'
            f'<td class="num">{s.get("win", 0):.2f}% <span class="delta">{arrow}{abs(d):g}</span></td>'
            f'<td class="num">{s.get("pick", 0):.2f}%</td>'
            f'<td class="num">{s.get("ban", 0):.2f}%</td></tr>')

    chips_rank = "".join(
        f'<a class="chip{" active" if r["key"] == "1" else ""}" href="/rank/{esc(r["key"])}/" '
        f'data-value="{esc(r["key"])}">{esc(r["label"])}</a>'
        for r in ranks)
    chips_lane = "".join(
        f'<a class="chip" href="/lane/{esc(LANE_SLUGS[r["key"]])}/" data-value="{esc(r["key"])}">'
        f'{esc(r["label"])}</a>' for r in meta["lanes"])
    chips_tier = "".join(
        f'<a class="chip" href="/tier/{esc(slugify(t))}/" data-value="{esc(t)}">{esc(t)}</a>'
        for t in TIER_ORDER)

    site_ld = {
        "@context": "https://schema.org", "@type": "WebSite",
        "name": SITE["name"], "url": f"https://{SITE['domain']}/",
        "description": SITE["description"], "inLanguage": "en",
        "publisher": {"@type": "Organization", "name": SITE["name"],
                      "url": f"https://{SITE['domain']}/"},
    }
    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "Where does this Wild Rift data come from?",
             "acceptedAnswer": {"@type": "Answer", "text": (
                 "Straight from Tencent's own China-server ranked statistics, published at "
                 "lolm.qq.com and served by the 掌上英雄联盟 API. The four brackets are Diamond+, "
                 "Master+, King and Sovereign.")}},
            {"@type": "Question", "name": "Why the China server?",
             "acceptedAnswer": {"@type": "Answer", "text": (
                 "The China server is the most competitive region of Wild Rift. Its meta moves "
                 "weeks ahead of the rest of the world, so what the top players there are building "
                 "is the best early signal of what is coming.")}},
        ],
    }

    head = head_html(
        f"Wild Rift China Server Meta — {len(champs)} Champions, Tier List & Builds | {SITE['name']}",
        (f"Wild Rift tier list from the China server: win, pick and ban rate for all "
         f"{len(champs)} champions across four rank brackets, updated daily. "
         f"Plus Mobile Legends: Bang Bang hero meta and builds."),
        f"https://{SITE['domain']}/",
        extra_head=(f'<script type="application/ld+json">{jsonld(site_ld)}</script>\n'
                    f'<script type="application/ld+json">{jsonld(faq_ld)}</script>'),
        pill=f"{len(champs)} champions",
        date_text=date_readable or "",
    )

    body = f"""
<main id="main">
<section class="hero">
  <div class="hero-inner">
    <span class="eyebrow" data-i18n="hero_eyebrow">China server · updated daily</span>
    <h1 class="hero-title" data-i18n-html="hero_title">The China-server meta, <span class="accent">decoded</span>.</h1>
    <p class="hero-sub" data-i18n="hero_sub">Wild Rift win rate, pick rate and ban rate for every
    champion, straight from Tencent's own China-server statistics — plus Mobile Legends: Bang Bang
    hero meta and the builds that are actually being played.</p>
    <div class="hero-stats">
      <div class="stat"><span class="stat-num">{len(champs)}</span><span class="stat-label" data-i18n="stat_champs">champions</span></div>
      <div class="stat"><span class="stat-num">4</span><span class="stat-label" data-i18n="stat_brackets">brackets</span></div>
      <div class="stat"><span class="stat-num">5</span><span class="stat-label" data-i18n="stat_lanes">lanes</span></div>
      <div class="stat"><span class="stat-num">{esc(date_readable or '—')}</span><span class="stat-label" data-i18n="stat_data">data</span></div>
    </div>
  </div>
</section>

<section class="filter-bar" id="grid">
  <div class="section-inner filter-inner">
    <div class="filter-row">
      <h2 class="section-title" data-i18n="tierlist_title">Wild Rift tier list</h2>
      <div class="result-count"><span id="resultCount">{len(table_rows)}</span> / <span id="totalCount">{len(table_rows)}</span></div>
    </div>
    <div class="filter-group" data-filter="rank">
      <span class="filter-label" data-i18n="filter_bracket">Bracket</span>
      <a class="chip" href="/#grid" data-value="all" data-i18n="filter_all">All</a>
      {chips_rank}
    </div>
    <div class="filter-group" data-filter="lane">
      <span class="filter-label" data-i18n="filter_lane">Lane</span>
      <a class="chip active" href="/#grid" data-value="all" data-i18n="filter_all">All</a>
      {chips_lane}
    </div>
    <div class="filter-group" data-filter="tier">
      <span class="filter-label" data-i18n="filter_tier">Tier</span>
      <a class="chip active" href="/#grid" data-value="all" data-i18n="filter_all">All</a>
      {chips_tier}
    </div>
  </div>
</section>

<section class="grid-section">
  <div class="section-inner">
    <div class="table-wrap">
      <table class="tbl tier-tbl">
        <thead><tr><th>Champion</th><th>Tier</th><th>Lane</th><th>Bracket</th>
        <th class="num">Win</th><th class="num">Pick</th><th class="num">Ban</th></tr></thead>
        <tbody id="tierBody">{''.join(rows_html)}</tbody>
      </table>
    </div>
    <div class="empty-state" id="emptyState" hidden>
      <p class="empty-title" data-i18n="empty_title">Nothing matches those filters.</p>
      <p class="empty-sub" data-i18n="empty_sub">Try a different combination, or clear the filters.</p>
    </div>
  </div>
</section>

<section class="grid-section">
  <div class="section-inner">
    <div class="section-head">
      <h2 class="section-title" data-i18n="champ_title">Champions</h2>
      <span class="section-sub" data-i18n="champ_sub">Every champion, by lane</span>
    </div>
    <div class="meme-grid" id="memeGrid">{''.join(champ_card(c, None) for c in list(champs.values())[:0])}</div>
  </div>
</section>

<section class="faq-section" id="faq" aria-labelledby="faqTitle">
  <div class="section-inner narrow">
    <h2 class="section-title" id="faqTitle" data-i18n="faq_title">Frequently asked questions</h2>
    <details class="faq-item" open><summary data-i18n="faq1_q">Where does the Wild Rift data come from?</summary>
      <p data-i18n="faq1_a">Straight from Tencent's own China-server ranked statistics, published on
      lolm.qq.com and served by the 掌上英雄联盟 API. The four brackets are Diamond+, Master+, King and
      Sovereign, and the numbers are recalculated by Tencent every day.</p></details>
    <details class="faq-item"><summary data-i18n="faq2_q">Why the China server?</summary>
      <p data-i18n="faq2_a">The China server is the most competitive region of Wild Rift. Its meta
      moves weeks ahead of the rest of the world, so what its top players are building is the best
      early signal of what is coming everywhere else.</p></details>
  </div>
</section>
</main>
"""
    return head + body + footer_html(len(champs))


def wr_champion_page(wr: dict, champ: dict) -> str:
    domain = SITE["domain"]
    url = f"https://{domain}{champ['url']}"
    name = champ.get("name", "")
    title = f"{name} — Wild Rift China meta, builds and win rate"
    desc = (f"{name} ({champ.get('name_zh','')}): win rate, pick rate and ban rate across "
            f"four China-server rank brackets, plus lane, role and abilities.")
    image = champ.get("poster") or champ.get("card") or champ.get("avatar") or ""
    if image.startswith("/"):
        image = f"https://{domain}{image}"

    ld = {
        "@context": "https://schema.org", "@type": "CreativeWork",
        "name": name, "alternateName": champ.get("name_zh", ""),
        "headline": f"{name} — Wild Rift China server meta",
        "description": desc, "url": url, "image": image,
        "inLanguage": "en",
        "genre": ", ".join(champ.get("roles", [])),
        "publisher": {"@type": "Organization", "name": SITE["name"], "url": f"https://{domain}/"},
    }
    bc = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE["name"], "item": f"https://{domain}/"},
            {"@type": "ListItem", "position": 2, "name": "Wild Rift", "item": f"https://{domain}/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }

    head = head_html(title, desc, url, image=image, body_class="detail-page",
                      extra_head=(f'<script type="application/ld+json">{jsonld(ld)}</script>\n'
                                  f'<script type="application/ld+json">{jsonld(bc)}</script>'),
                      pill="Wild Rift",
                      date_text=readable_date(wr["meta"].get("stat_date", "")))

    stats = champ.get("stats") or {}
    table_rows = []
    for lane_key in sorted(stats, key=lambda k: int(k)):
        lane_stats = stats[lane_key]
        for rank_key in sorted(lane_stats):
            s = lane_stats[rank_key]
            d = s.get("d_win", 0)
            arrow = "▲" if d > 0 else ("▼" if d < 0 else "")
            table_rows.append(
                f'<tr><td>{esc(LANE_LABELS.get(lane_key, lane_key))}</td>'
                f'<td>{esc(RANK_LABELS.get(rank_key, rank_key))}</td>'
                f'<td><span class="tier-badge tier-{esc(s["tier"].replace("+","plus"))}">{esc(s["tier"])}</span></td>'
                f'<td class="num">{s.get("win",0):.2f}% <span class="delta">{arrow}{abs(d):g}</span></td>'
                f'<td class="num">{s.get("pick",0):.2f}%</td>'
                f'<td class="num">{s.get("ban",0):.2f}%</td>'
                f'<td class="num">#{s.get("rank",0)}</td></tr>')

    abil = "".join(
        f'<div class="ability"><h3>{esc(a.get("name",""))}</h3><p>{esc(a.get("desc",""))}</p></div>'
        for a in champ.get("abilities", []) if a.get("desc"))

    facts = [
        ("Roles", ", ".join(champ.get("roles", [])) or "—"),
        ("Lanes", ", ".join(LANE_LABELS.get(l, l) for l in champ.get("lanes", [])) or "—"),
        ("Difficulty", champ.get("difficulty", "—")),
        ("Damage", champ.get("damage", "—")),
        ("Survivability", champ.get("survive", "—")),
        ("Assist", champ.get("assist", "—")),
    ]
    facts_html = "".join(
        f'<div class="fact"><dt class="fact-k" data-i18n="fact_{k.lower().replace(" ","_")}">{esc(k)}</dt>'
        f'<dd class="fact-v">{esc(v)}</dd></div>' for k, v in facts)

    body = f"""
<main id="main" class="detail">
  <article class="detail-wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/" data-i18n="crumbs_home">Home</a> <span>/</span>
      <a href="/">Wild Rift</a> <span>/</span>
      <span aria-current="page">{esc(name)}</span>
    </nav>
    <header class="detail-head">
      <h1 class="detail-title">{esc(name)}</h1>
      <p class="detail-lede">{esc(champ.get("title", ""))} · {esc(champ.get("name_zh", ""))}</p>
    </header>
    <div class="detail-media">
      <img src="{esc(champ.get("poster") or champ.get("card") or champ.get("avatar",""))}" alt="{esc(name)}"
           width="1200" height="630" fetchpriority="high" decoding="async">
    </div>
    <dl class="facts">{facts_html}</dl>
    <section class="prose">
      <h2 data-i18n="wr_stats_title">China-server statistics</h2>
      <div class="table-wrap"><table class="tbl">
        <thead><tr><th>Lane</th><th>Bracket</th><th>Tier</th>
        <th class="num">Win</th><th class="num">Pick</th><th class="num">Ban</th><th class="num">Rank</th></tr></thead>
        <tbody>{''.join(table_rows)}</tbody></table></div>
    </section>
    {f'<section class="prose"><h2 data-i18n="wr_abilities">Abilities</h2>{abil}</section>' if abil else ''}
    <nav class="detail-nav" aria-label="Adjacent pages">
      <a class="detail-nav-item" href="/#grid">← Tier list</a>
      <a class="detail-nav-item" href="/lane/{esc(LANE_SLUGS.get(champ.get('lanes',['1'])[0],'mid'))}/">More from that lane →</a>
    </nav>
  </article>
</main>
"""
    return head + body + footer_html(len(wr["champions"]))


def wr_collection(wr: dict, kind: str, key: str, label: str, blurb: str) -> str:
    domain = SITE["domain"]
    path = {"rank": f"/rank/{key}/", "lane": f"/lane/{key}/", "tier": f"/tier/{key}/"}[kind]
    url = f"https://{domain}{path}"
    champs = wr["champions"]

    rows = []
    for champ in champs.values():
        stats = champ.get("stats") or {}
        for lane_key, lane_stats in stats.items():
            for rank_key, s in lane_stats.items():
                if kind == "rank" and rank_key != key:
                    continue
                if kind == "lane" and lane_key != key:
                    continue
                if kind == "tier" and s.get("tier") != key:
                    continue
                rows.append((s.get("rank", 999), champ, lane_key, s))
                break
    rows.sort(key=lambda r: r[0])

    body_rows = "".join(
        f'<tr><td class="c-name"><a href="{esc(c["url"])}">{esc(c["name"])}</a>'
        f'<span class="c-zh">{esc(c.get("name_zh",""))}</span></td>'
        f'<td><span class="tier-badge tier-{esc(s["tier"].replace("+","plus"))}">{esc(s["tier"])}</span></td>'
        f'<td>{esc(LANE_LABELS.get(lane,""))}</td>'
        f'<td class="num">{s.get("win",0):.2f}%</td>'
        f'<td class="num">{s.get("pick",0):.2f}%</td>'
        f'<td class="num">{s.get("ban",0):.2f}%</td></tr>'
        for _, c, lane, s in rows)

    ld = {
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": f"{label} — Wild Rift China server", "description": blurb, "url": url,
        "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": f"https://{domain}/"},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(rows),
                       "itemListElement": [
                           {"@type": "ListItem", "position": i + 1, "name": c["name"],
                            "url": f"https://{domain}{c['url']}"}
                           for i, (_, c, _l, _s) in enumerate(rows)]},
    }
    head = head_html(f"{label} — Wild Rift China Server | {SITE['name']}", blurb, url,
                     body_class="collection-page",
                     extra_head=f'<script type="application/ld+json">{jsonld(ld)}</script>',
                     pill="Wild Rift",
                     date_text=readable_date(wr["meta"].get("stat_date", "")))

    body = f"""
<main id="main" class="collection">
  <article class="detail-wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/" data-i18n="crumbs_home">Home</a> <span>/</span>
      <span aria-current="page">{esc(label)}</span>
    </nav>
    <header class="detail-head">
      <h1 class="detail-title">{esc(label)}</h1>
      <p class="detail-lede">{esc(blurb)}</p>
      <p class="detail-count">{len(rows)} champions</p>
    </header>
    <div class="table-wrap"><table class="tbl tier-tbl">
      <thead><tr><th>Champion</th><th>Tier</th><th>Lane</th>
      <th class="num">Win</th><th class="num">Pick</th><th class="num">Ban</th></tr></thead>
      <tbody>{body_rows}</tbody></table></div>
    <nav class="detail-nav"><a class="detail-nav-item" href="/#grid">← Tier list</a></nav>
  </article>
</main>
"""
    return head + body + footer_html(len(champs))


# --------------------------------------------------------------------------
# Mobile Legends
# --------------------------------------------------------------------------


def mlbb_counters_page(mlbb: dict) -> str:
    """Who beats whom, from the measured counter data."""
    domain = SITE["domain"]
    by_slug = {h["slug"]: h for h in mlbb["heroes"]}
    rows = []
    for hero in mlbb["heroes"]:
        counters = hero.get("counters") or {}
        scope = counters.get("all") or next(iter(counters.values()), None)
        if not scope:
            continue
        strong = [c for c in scope.get("strong", []) if c.get("slug") in by_slug]
        weak = [c for c in scope.get("weak", []) if c.get("slug") in by_slug]
        if not strong and not weak:
            continue
        beats = ", ".join(f'{by_slug[c["slug"]]["name"]} (+{c.get("advantage",0):g})'
                          for c in strong[:6])
        beaten = ", ".join(f'{by_slug[c["slug"]]["name"]} ({c.get("advantage",0):g})'
                           for c in weak[:6])
        rows.append(
            f'<tr><td class="c-name"><a href="/mlbb/{esc(hero["slug"])}/">{esc(hero["name"])}</a>'
            f'<span class="c-zh">{esc(", ".join(hero.get("lanes", [])))}</span></td>'
            f'<td>{esc(beats) or "—"}</td><td>{esc(beaten) or "—"}</td></tr>')
    desc = ("Measured Mobile Legends counters: which heroes each hero beats, and which ones "
            "beat it, as win-rate gaps.")
    head = head_html(f"Mobile Legends Counters — Who Beats Whom | {SITE['name']}", desc,
                     f"https://{domain}/counters/", body_class="collection-page",
                     pill="Mobile Legends",
                     date_text=str((mlbb.get("meta") or {}).get("measured_at", ""))[:10])
    body = f"""
<main id="main" class="collection">
  <article class="detail-wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/" data-i18n="crumbs_home">Home</a> <span>/</span>
      <span aria-current="page">Counters</span>
    </nav>
    <header class="detail-head">
      <h1 class="detail-title">Counters</h1>
      <p class="detail-lede">{esc(desc)}</p>
      <p class="detail-count">{len(rows)} heroes</p>
    </header>
    <div class="table-wrap"><table class="tbl tier-tbl">
      <thead><tr><th>Hero</th><th>Beats</th><th>Beaten by</th></tr></thead>
      <tbody>{''.join(rows)}</tbody></table></div>
    <nav class="detail-nav"><a class="detail-nav-item" href="/mlbb/">← All heroes</a></nav>
  </article>
</main>
"""
    return head + body + footer_html(len(mlbb["heroes"]))


def mlbb_home(mlbb: dict) -> str:
    domain = SITE["domain"]
    heroes = mlbb["heroes"]
    rankings = mlbb.get("rankings") or []
    by_slug = {h["slug"]: h for h in heroes}
    rows = []
    for r in rankings:
        h = by_slug.get(r.get("slug", ""), {})
        rows.append(
            f'<tr><td class="c-name"><a href="/mlbb/{esc(r.get("slug",""))}/">{esc(r.get("name",""))}</a>'
            f'<span class="c-zh">{esc(", ".join(h.get("lanes", [])))}</span></td>'
            f'<td><span class="tier-badge tier-{esc(r.get("tier","").replace("+","plus"))}">{esc(r.get("tier",""))}</span></td>'
            f'<td class="num">{r.get("winRate",0):.2f}%</td>'
            f'<td class="num">{r.get("pickRate",0):.2f}%</td>'
            f'<td class="num">{r.get("banRate",0):.2f}%</td></tr>')
    desc = (f"Mobile Legends: Bang Bang hero meta — win, pick and ban rate for all "
            f"{len(heroes)} heroes, with the builds that are actually being played.")
    head = head_html(f"Mobile Legends: Bang Bang Hero Meta & Builds | {SITE['name']}",
                     desc, f"https://{domain}/mlbb/", body_class="collection-page",
                     pill="Mobile Legends",
                     date_text=str((mlbb.get("meta") or {}).get("measured_at", ""))[:10])
    body = f"""
<main id="main" class="collection">
  <article class="detail-wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/" data-i18n="crumbs_home">Home</a> <span>/</span>
      <span aria-current="page">Mobile Legends</span>
    </nav>
    <header class="detail-head">
      <h1 class="detail-title">Mobile Legends: Bang Bang</h1>
      <p class="detail-lede">{esc(desc)}</p>
    </header>
    <div class="table-wrap"><table class="tbl tier-tbl">
      <thead><tr><th>Hero</th><th>Tier</th><th class="num">Win</th>
      <th class="num">Pick</th><th class="num">Ban</th></tr></thead>
      <tbody>{''.join(rows)}</tbody></table></div>
  </article>
</main>
"""
    return head + body + footer_html(len(heroes))


def mlbb_hero_page(mlbb: dict, hero: dict, ranking: dict) -> str:
    domain = SITE["domain"]
    path = f"/mlbb/{hero['slug']}/"
    url = f"https://{domain}{path}"
    name = hero.get("name", "")
    title = f"{name} — Mobile Legends hero meta, build and counters"
    desc = (f"{name} ({hero.get('title','')}): win rate {ranking.get('winRate',0):.1f}%, "
            f"pick {ranking.get('pickRate',0):.1f}%, ban {ranking.get('banRate',0):.1f}%, "
            f"lane {', '.join(hero.get('lanes',[]))}.")
    ld = {
        "@context": "https://schema.org", "@type": "CreativeWork",
        "name": name, "description": desc, "url": url,
        "genre": ", ".join(hero.get("roles", [])),
        "publisher": {"@type": "Organization", "name": SITE["name"], "url": f"https://{domain}/"},
    }
    head = head_html(title, desc, url, body_class="detail-page",
                      extra_head=f'<script type="application/ld+json">{jsonld(ld)}</script>',
                      pill="Mobile Legends",
                      date_text=str((mlbb.get("meta") or {}).get("measured_at", ""))[:10])
    builds = hero.get("builds") or []
    build_rows = "".join(
        f'<tr><td>{esc(b.get("position",""))}</td><td>{esc(b.get("rank",""))}</td>'
        f'<td>{esc(", ".join(b.get("core", [])))}</td>'
        f'<td>{esc(b.get("emblem",""))}</td><td class="num">{b.get("rate","")}</td></tr>'
        for b in builds)
    body = f"""
<main id="main" class="detail">
  <article class="detail-wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/" data-i18n="crumbs_home">Home</a> <span>/</span>
      <a href="/mlbb/">Mobile Legends</a> <span>/</span>
      <span aria-current="page">{esc(name)}</span>
    </nav>
    <header class="detail-head">
      <h1 class="detail-title">{esc(name)}</h1>
      <p class="detail-lede">{esc(hero.get("title",""))} · {esc(", ".join(hero.get("roles",[])))} · {esc(", ".join(hero.get("lanes",[])))}</p>
    </header>
    <dl class="facts">
      <div class="fact"><dt class="fact-k">Tier</dt><dd class="fact-v">{esc(ranking.get("tier",""))}</dd></div>
      <div class="fact"><dt class="fact-k">Win</dt><dd class="fact-v">{ranking.get("winRate",0):.2f}%</dd></div>
      <div class="fact"><dt class="fact-k">Pick</dt><dd class="fact-v">{ranking.get("pickRate",0):.2f}%</dd></div>
      <div class="fact"><dt class="fact-k">Ban</dt><dd class="fact-v">{ranking.get("banRate",0):.2f}%</dd></div>
    </dl>
    {f'<section class="prose"><h2>Builds</h2><div class="table-wrap"><table class="tbl">'
     f'<thead><tr><th>Position</th><th>Rank</th><th>Core items</th><th>Emblem</th><th class="num">Rate</th></tr></thead>'
     f'<tbody>{build_rows}</tbody></table></div></section>' if build_rows else ''}
    <nav class="detail-nav"><a class="detail-nav-item" href="/mlbb/">← All heroes</a></nav>
  </article>
</main>
"""
    return head + body + footer_html(len(mlbb["heroes"]))


# --------------------------------------------------------------------------
# SEO
# --------------------------------------------------------------------------


def build_sitemap(urls: list) -> str:
    today = _dt.date.today().isoformat()
    rows = [f'<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq>'
            f'<priority>{p}</priority></url>' for u, p in urls]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def build_robots() -> str:
    return f"""# robots.txt for {SITE['name']}
#
# Citation and search bots are welcome — they link back and send readers.
# Pure-training crawlers are refused: the analysis here is original.
User-agent: Googlebot-Image
Disallow: /img/

User-agent: Googlebot
Disallow: /api/
Disallow: /data/
Disallow: /*?q=
Disallow: /*&q=
Disallow: /*?rank=
Disallow: /*&rank=
Disallow: /*?lane=
Disallow: /*&lane=
Disallow: /*?tier=
Disallow: /*&tier=

User-agent: Bingbot
Disallow: /img/
Disallow: /api/
Disallow: /data/

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: MistralAI-User
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: anthropic-ai
Disallow: /

User-agent: Applebot-Extended
Disallow: /

User-agent: CCBot
Disallow: /

User-agent: Bytespider
Disallow: /

User-agent: meta-externalagent
Disallow: /

User-agent: FacebookBot
Disallow: /

User-agent: Diffbot
Disallow: /

User-agent: AhrefsBot
Disallow: /

User-agent: SemrushBot
Disallow: /

User-agent: MJ12bot
Disallow: /

User-agent: ia_archiver
Disallow: /

User-agent: YandexBot
Disallow: /

User-agent: *
Disallow: /api/
Disallow: /data/
Allow: /

Sitemap: https://{SITE['domain']}/sitemap.xml
"""


def build_llms(wr: dict, mlbb: dict | None) -> str:
    domain = SITE["domain"]
    champs = wr["champions"]
    ranks = wr["meta"]["ranks"]
    lines = [
        f"# {SITE['name']} ({domain})",
        "",
        f"> {SITE['description']}",
        "",
        f"## Wild Rift — China server",
        "",
        f"{len(champs)} champions with win rate, pick rate and ban rate from Tencent's own "
        f"China-server ranked statistics, across {len(ranks)} rank brackets and five lanes.",
        "",
        f"- Data date: {wr['meta'].get('stat_date','')}",
        f"- Brackets: " + ", ".join(f"{r['label']} ({r['label_zh']})" for r in ranks),
        "- `/` — the tier list, filterable by bracket, lane and tier",
        "- `/c/<slug>/` — one page per champion: statistics, roles, abilities",
        "- `/rank/<n>/`, `/lane/<lane>/`, `/tier/<tier>/` — landing pages per bracket, lane and tier",
        "- `/data/index.json` — machine-readable index",
        "- `/data/champions/<slug>.json` — machine-readable record for one champion",
        "",
    ]
    if mlbb:
        lines += [
            "## Mobile Legends: Bang Bang",
            "",
            f"{len(mlbb['heroes'])} heroes with win, pick and ban rate and the builds that are "
            f"actually being played.",
            "",
            "- `/mlbb/` — the hero tier list",
            "- `/mlbb/<slug>/` — one page per hero",
            "",
        ]
    lines += [
        "## Usage",
        "",
        "The analysis here is original. Cite the individual page.",
        "",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=ROOT)
    args = parser.parse_args()
    root = os.path.abspath(args.root)

    wr = read_json(os.path.join(root, "data", "wr.json"))
    if not wr:
        print("data/wr.json missing — run tools/build_wr_data.py first", file=sys.stderr)
        return 1
    mlbb = read_json(os.path.join(root, "data", "mlbb.json"))

    champs = wr["champions"]
    meta = wr["meta"]
    print(f"Wild Rift: {len(champs)} champions, data date {meta.get('stat_date')}")

    # ---- home ----
    write_text(os.path.join(root, "index.html"), wr_home(wr))
    print("  · index.html")

    # ---- champion pages ----
    for champ in champs.values():
        write_text(os.path.join(root, "c", champ["slug"], "index.html"), wr_champion_page(wr, champ))
    print(f"  · {len(champs)} champion pages")

    # ---- collections ----
    urls = [(f"https://{SITE['domain']}/", "1.0"),
            (f"https://{SITE['domain']}/about.html", "0.5"),
            (f"https://{SITE['domain']}/privacy.html", "0.3")]
    for r in meta["ranks"]:
        write_text(os.path.join(root, "rank", r["key"], "index.html"),
                   wr_collection(wr, "rank", r["key"], r["label"],
                                 f"Wild Rift champions at {r['label']} ({r['label_zh']}) on the "
                                 f"China server, with win, pick and ban rate."))
        urls.append((f"https://{SITE['domain']}/rank/{r['key']}/", "0.7"))
    for lane in meta["lanes"]:
        slug = LANE_SLUGS[lane["key"]]
        write_text(os.path.join(root, "lane", slug, "index.html"),
                   wr_collection(wr, "lane", lane["key"], lane["label"],
                                 f"Wild Rift {lane['label'].lower()} champions on the China server, "
                                 f"with win, pick and ban rate by rank bracket."))
        urls.append((f"https://{SITE['domain']}/lane/{slug}/", "0.7"))
    for t in TIER_ORDER:
        write_text(os.path.join(root, "tier", slugify(t), "index.html"),
                   wr_collection(wr, "tier", t, f"Tier {t}",
                                 f"Every Wild Rift champion rated tier {t} on the China server."))
        urls.append((f"https://{SITE['domain']}/tier/{slugify(t)}/", "0.6"))
    print(f"  · {len(meta['ranks']) + len(meta['lanes']) + len(TIER_ORDER)} collection pages")

    # ---- client data ----
    light = []
    for champ in champs.values():
        best = None
        for lane_key, lane_stats in (champ.get("stats") or {}).items():
            for rank_key, s in lane_stats.items():
                if best is None or s.get("rank", 999) < best[2].get("rank", 999):
                    best = (lane_key, rank_key, s)
        light.append({
            "slug": champ["slug"], "name": champ["name"], "name_zh": champ.get("name_zh", ""),
            "url": champ["url"], "avatar": champ.get("avatar", ""),
            "roles": champ.get("roles", []),
            "lanes": [LANE_SLUGS.get(l, l) for l in champ.get("lanes", [])],
            "lane_codes": champ.get("lanes", []),
            "tier": best[2].get("tier", "") if best else "",
            "win": best[2].get("win", 0) if best else 0,
            "pick": best[2].get("pick", 0) if best else 0,
            "ban": best[2].get("ban", 0) if best else 0,
            "rank": best[2].get("rank", 0) if best else 0,
            "best_lane": LANE_SLUGS.get(best[0], "") if best else "",
            "best_bracket": best[1] if best else "",
        })
    write_json(os.path.join(root, "data", "index.json"), light)
    for champ in champs.values():
        write_json(os.path.join(root, "data", "champions", f"{champ['slug']}.json"), champ)
    print(f"  · data/index.json + {len(champs)} champion records")

    # ---- Mobile Legends ----
    if mlbb:
        write_text(os.path.join(root, "mlbb", "index.html"), mlbb_home(mlbb))
        write_text(os.path.join(root, "counters", "index.html"), mlbb_counters_page(mlbb))
        urls.append((f"https://{SITE['domain']}/counters/", "0.7"))
        rank_by_slug = {r.get("slug"): r for r in (mlbb.get("rankings") or [])}
        for hero in mlbb["heroes"]:
            write_text(os.path.join(root, "mlbb", hero["slug"], "index.html"),
                       mlbb_hero_page(mlbb, hero, rank_by_slug.get(hero["slug"], {})))
            urls.append((f"https://{SITE['domain']}/mlbb/{hero['slug']}/", "0.8"))
        urls.append((f"https://{SITE['domain']}/mlbb/", "0.8"))
        print(f"  · MLBB: {len(mlbb['heroes'])} hero pages")

    # ---- SEO ----
    for champ in champs.values():
        urls.append((f"https://{SITE['domain']}{champ['url']}", "0.8"))
    write_text(os.path.join(root, "sitemap.xml"), build_sitemap(urls))
    write_text(os.path.join(root, "robots.txt"), build_robots())
    write_text(os.path.join(root, "llms.txt"), build_llms(wr, mlbb))
    print(f"  · sitemap.xml ({len(urls)} URLs), robots.txt, llms.txt")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
