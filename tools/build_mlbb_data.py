#!/usr/bin/env python3
"""
Mobile Legends: Bang Bang — fetch, normalise, emit.

SOURCES
-------
The official ranked hero statistics on mobilelegends.com/rank are served by a
community API. Two fronts onto the same data are used:

  https://mlbbdex.com/api/v1/heroes              the roster
  https://mlbbdex.com/api/v1/rankings            win / pick / ban + tier
  https://mlbbdex.com/api/v1/heroes/<slug>/builds   builds actually played
  https://mlbbdex.com/api/v1/heroes/<slug>/counters measured counters
  https://arena.rone.dev/api/heroes                relation data (strong/weak)

The builds payload is the interesting one:

  {"data": {"Roam": {"all": [
      {"items": ["Fleeting Time","Guardian Helmet","Dominance Ice"],
       "emblem": "Tank",
       "talents": ["Agility","Wilderness Blessing","Concussive Blast"],
       "spell": "Petrify",
       "winRate": 55.32, "pickRate": 7.3}]}}}

i.e. builds by position, then by rank, each with the three key items, the
emblem, the talents, the spell, and how often it is played.

OUTPUT
------
    data/mlbb.json   heroes + builds + counters + rankings
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import ssl
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "mlbb")
CTX = ssl.create_default_context()
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

BASES = ["https://mlbbdex.com", "https://api.mlbbdex.com"]
ARENA = "https://arena.rone.dev"


def get(url: str, referer=None, timeout=45, retries=2):
    headers = {
        "User-Agent": BROWSER_UA,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip",
    }
    if referer:
        headers["Referer"] = referer
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
                raw = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
                return resp.status, raw
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    return 0, str(last).encode()


def pick_base() -> str | None:
    for base in BASES:
        status, raw = get(f"{base}/api/v1/heroes", referer=base, timeout=25)
        if status == 200:
            try:
                json.loads(raw.decode("utf-8", "replace"))
                print(f"  using {base}")
                return base
            except json.JSONDecodeError:
                pass
        print(f"  {base} -> {status}")
    return None


def cached_get(base, path, name):
    os.makedirs(RAW, exist_ok=True)
    out = os.path.join(RAW, name)
    if os.path.exists(out):
        try:
            return json.loads(open(out, encoding="utf-8").read())
        except json.JSONDecodeError:
            pass
    status, raw = get(f"{base}{path}", referer=base, timeout=60)
    if status != 200:
        return None
    try:
        obj = json.loads(raw.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return None
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False)
    return obj


def normalise_builds(payload) -> list:
    """{position: {rank: [build, ...]}} -> a flat list."""
    out = []
    data = (payload or {}).get("data") or {}
    if not isinstance(data, dict):
        return out
    for position, ranks in data.items():
        if not isinstance(ranks, dict):
            continue
        for rank, builds in ranks.items():
            if not isinstance(builds, list):
                continue
            for b in builds:
                if not isinstance(b, dict):
                    continue
                out.append({
                    "position": position,
                    "rank": rank,
                    "core": b.get("items") or [],
                    "emblem": b.get("emblem") or "",
                    "talents": b.get("talents") or [],
                    "spell": b.get("spell") or "",
                    "win": b.get("winRate"),
                    "pick": b.get("pickRate"),
                })
    return out


def normalise_counters(payload) -> dict:
    data = (payload or {}).get("data") or {}
    if not isinstance(data, dict):
        return {}
    out = {}
    for scope, sides in data.items():
        if not isinstance(sides, dict):
            continue
        out[scope] = {
            "strong": [{"slug": c.get("slug"), "advantage": c.get("advantage")}
                       for c in (sides.get("strong") or []) if isinstance(c, dict)],
            "weak": [{"slug": c.get("slug"), "advantage": c.get("advantage")}
                     for c in (sides.get("weak") or []) if isinstance(c, dict)],
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hero-limit", type=int, default=0)
    parser.add_argument("--skip-builds", action="store_true")
    args = parser.parse_args()

    print("1/4  locating the API")
    base = pick_base()
    if not base:
        print("  no MLBB source answered")
        return 1

    print("2/4  roster and rankings")
    roster = cached_get(base, "/api/v1/heroes", "heroes.json") or {}
    heroes = roster.get("data") or []
    ranking_payload = cached_get(base, "/api/v1/rankings", "rankings.json") or {}
    rank_data = ranking_payload.get("data") or {}
    rankings = rank_data.get("heroes") if isinstance(rank_data, dict) else rank_data
    rankings = rankings or []
    measured_at = rank_data.get("measuredAt", "") if isinstance(rank_data, dict) else ""
    source = roster.get("source") or ranking_payload.get("source") or ""
    print(f"    {len(heroes)} heroes, {len(rankings)} ranked, measured {measured_at}")

    print("3/4  builds and counters")
    slugs = [h.get("slug") for h in heroes if h.get("slug")]
    if args.hero_limit:
        slugs = slugs[:args.hero_limit]

    by_slug = {}
    for h in heroes:
        slug = h.get("slug")
        if not slug:
            continue
        entry = {
            "slug": slug,
            "name": h.get("name", ""),
            "title": h.get("title", ""),
            "roles": h.get("roles") or [],
            "lanes": h.get("lanes") or [],
            "specialties": h.get("specialties") or [],
            "release": h.get("release", ""),
            "ratings": h.get("ratings") or {},
            "skills": h.get("skills") or [],
            "skins": h.get("skins", 0),
            "builds": [],
            "counters": {},
            "url": f"/mlbb/{slug}/",
        }
        by_slug[slug] = entry

    nb = nc = 0
    for i, slug in enumerate(slugs, 1):
        if not args.skip_builds:
            b = cached_get(base, f"/api/v1/heroes/{slug}/builds", f"builds/{slug}.json")
            if b:
                by_slug[slug]["builds"] = normalise_builds(b)
                nb += 1
        c = cached_get(base, f"/api/v1/heroes/{slug}/counters", f"counters/{slug}.json")
        if c:
            by_slug[slug]["counters"] = normalise_counters(c)
            nc += 1
        if i % 20 == 0:
            print(f"    [{i}/{len(slugs)}] builds={nb} counters={nc}")
        time.sleep(0.12)
    print(f"    builds {nb}/{len(slugs)}   counters {nc}/{len(slugs)}")

    print("4/4  write")
    payload = {
        "meta": {"measured_at": measured_at, "source": source, "count": len(by_slug)},
        "heroes": list(by_slug.values()),
        "rankings": rankings,
    }
    out = os.path.join(ROOT, "data", "mlbb.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")
    print(f"    wrote {out}  ({os.path.getsize(out):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
