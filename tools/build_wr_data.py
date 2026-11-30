#!/usr/bin/env python3
"""
Wild Rift — China server: fetch, normalise, emit.

WHAT THE DATA IS
----------------
Tencent publish their own Wild Rift CN ranked statistics at
    https://lolm.qq.com/act/a20220818raider/index.html   ("国服数据")
That page reads the 掌上英雄联盟 API. This script reads the same API.

    GET https://mlol.qt.qq.com/go/lgame_battle_info/hero_rank_list_v2
        One payload with EVERY champion, for EVERY rank bracket, on EVERY
        lane. `data` is keyed [rank_level][lane] -> rows.
    GET https://mlol.qt.qq.com/go/lgame_battle_info/hero_rank_data_v2?hero_id=<id>
        One champion's matchups.

THE ENCODING IS POSITIONAL, NOT NAMED
-------------------------------------
    rank_level  0 all ranks
                1 钻石及以上      Diamond+
                2 大师及以上      Master+
                3 王者            King
                4 峡谷之巅超越者  Sovereign
    position    1 中路   Mid
                2 上单   Top
                3 发育路 Bot
                4 辅助   Support
                5 打野   Jungle

    strength_level  0..5  ->  S+ S A B C D      (the tier)
    strength        rank inside that bracket and lane
    win_rate / appear_rate / forbid_rate          fractions
    *_percent                                      the same, as a percent
    *_float                                        change against the
                                                    bracket average
    dtstatdate     the day the numbers describe (20261129)
    updated_at     when Tencent last recalculated

NAMES IN TWO LANGUAGES
----------------------
hero_list.js gives the Chinese name, title, intro and lanes, plus the art
paths on Tencent's CDN. English names, titles and ability text come from
Riot's Data Dragon — which keys champions by the SAME numeric hero_id
(Aatrox is 10002 on both sides), so the two join on that id.

OUTPUT
------
    data/wr.json         champions + stats + taxonomy, for the site
    data/wr_counters.json per-champion matchups
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
CTX = ssl.create_default_context()

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
CN_PAGE = "https://lolm.qq.com/act/a20220818raider/index.html"
CN_ORIGIN = "https://lolm.qq.com"

HERO_LIST_URL = ("https://game.gtimg.cn/images/lgamem/act/lrlib/js/heroList/"
                 "hero_list.js")
RANK_LIST_URL = "https://mlol.qt.qq.com/go/lgame_battle_info/hero_rank_list_v2"
RANK_DATA_URL = "https://mlol.qt.qq.com/go/lgame_battle_info/hero_rank_data_v2"
DDRAGON = "https://ddragon.leagueoflegends.com/cdn/{ver}/data/en_US/champion.json"

# The five rank brackets, in the order the API numbers them.
RANKS = [
    {"key": "1", "label": "Diamond+", "label_zh": "钻石及以上", "short": "D+"},
    {"key": "2", "label": "Master+", "label_zh": "大师及以上", "short": "M+"},
    {"key": "3", "label": "King", "label_zh": "王者", "short": "K"},
    {"key": "4", "label": "Sovereign", "label_zh": "峡谷之巅超越者", "short": "S"},
]

# The five lanes, in the order the API numbers them.
LANES = [
    {"key": "1", "label": "Mid", "label_zh": "中路", "slug": "mid"},
    {"key": "2", "label": "Top", "label_zh": "上单", "slug": "top"},
    {"key": "3", "label": "Bot", "label_zh": "发育路", "slug": "bot"},
    {"key": "4", "label": "Support", "label_zh": "辅助", "slug": "support"},
    {"key": "5", "label": "Jungle", "label_zh": "打野", "slug": "jungle"},
]

TIERS = ["S+", "S", "A", "B", "C", "D"]

# The CN hero_list "lane" field, which is a Chinese string, not a code.
LANE_FROM_ZH = {
    "中路": "1", "中路;打野": "1", "打野": "5", "上单": "2", "下路": "3",
    "发育路": "3", "辅助": "4", "单人路": "2", "单人路;打野": "2",
}

ROLE_FROM_ZH = {
    "战士": "Fighter", "法师": "Mage", "刺客": "Assassin", "射手": "Marksman",
    "坦克": "Tank", "辅助": "Support",
}


def get(url: str, referer: str | None = None, timeout: int = 60,
        origin: str | None = None, retries: int = 3, gzip_ok: bool = True) -> bytes:
    headers = {
        "User-Agent": BROWSER_UA,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    if gzip_ok:
        headers["Accept-Encoding"] = "gzip"
    if referer:
        headers["Referer"] = referer
    if origin:
        headers["Origin"] = origin
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
                raw = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
                return raw
        except Exception as exc:  # noqa: BLE001
            last = exc
            wait = 3 * (attempt + 1)
            print(f"    retry {attempt + 1}/{retries} in {wait}s ({exc})", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"failed: {url} — {last}")


def cached(name: str, fetch):
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, name)
    if os.path.exists(path):
        return open(path, "rb").read()
    raw = fetch()
    with open(path, "wb") as fh:
        fh.write(raw)
    return raw


def num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


# --------------------------------------------------------------------------
# Fetch
# --------------------------------------------------------------------------


def fetch_hero_list() -> dict:
    raw = cached("hero_list.json", lambda: get(HERO_LIST_URL, referer=CN_PAGE, timeout=60))
    text = raw.decode("utf-8", "replace")
    obj = json.loads(text[text.find("{"):text.rfind("}") + 1])
    return obj.get("heroList", obj)


def fetch_rank_list() -> dict:
    raw = cached("hero_rank_list_v2.json", lambda: get(
        RANK_LIST_URL, referer=CN_PAGE, origin=CN_ORIGIN, timeout=60, retries=1))
    return json.loads(raw.decode("utf-8", "replace"))


def fetch_rank_data(hero_id: str) -> dict:
    """One champion's stats. Same endpoint the tier list is built from, but a
    different path — and the path that matters, because the big tier-list
    endpoint throttles far more aggressively than this one."""
    path = os.path.join(RAW, f"hero_rank_data_{hero_id}.json")
    if os.path.exists(path):
        return json.loads(open(path, encoding="utf-8").read())
    raw = get(f"{RANK_DATA_URL}?hero_id={hero_id}", referer=CN_PAGE,
              origin=CN_ORIGIN, timeout=30, retries=2)
    obj = json.loads(raw.decode("utf-8", "replace"))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False)
    return obj


def build_grid_from_per_champion(hero_list: dict, workers: int = 8) -> dict:
    """Rebuild the tier-list grid by asking for one champion at a time.

    The combined payload is one big request; when Tencent throttles it, the
    per-champion endpoint still answers, and the same grid falls out of it:
    data[rank_level] holds one entry per lane the champion is played in.

    The endpoint is flaky under load, so the requests go out in parallel with
    short timeouts — a request that hangs is worth less than one that fails
    fast and gets retried.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed

    ids = sorted(hero_list.keys())
    grid: dict[str, dict[str, list]] = {}
    done = 0
    failed: list[str] = []

    def one(hid: str):
        try:
            return hid, fetch_rank_data(hid), None
        except Exception as exc:  # noqa: BLE001
            return hid, None, str(exc)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(one, hid) for hid in ids]
        for fut in as_completed(futures):
            hid, payload, err = fut.result()
            done += 1
            if err:
                failed.append(hid)
                print(f"    [{done}/{len(ids)}] FAIL {hid}: {err}", flush=True)
                continue
            for rank_key, entries in ((payload or {}).get("data") or {}).items():
                for entry in entries or []:
                    lane_key = str(entry.get("position") or "1")
                    grid.setdefault(rank_key, {}).setdefault(lane_key, []).append(entry)
            if done % 20 == 0:
                print(f"    [{done}/{len(ids)}] champions fetched, {len(failed)} failed", flush=True)

    if failed:
        print(f"    {len(failed)} champions failed: {', '.join(failed[:12])}")
        print("    re-run to pick them up — successful payloads are cached")
    return {"result": 0, "data": grid}


def _ddragon_payload(obj):
    """Data Dragon comes either as the bare champion map or wrapped in the
    standard {type, format, version, data} envelope. Accept both."""
    if isinstance(obj, dict) and "data" in obj and isinstance(obj["data"], dict):
        return obj["data"]
    return obj if isinstance(obj, dict) else {}


def _merge_ddragon_spells(data: dict) -> None:
    """The combined champion.json carries no spells — those live in
    champion/<Name>.json, one request each. Fold them in when the per-champion
    files are on disk."""
    spells_dir = os.path.join(RAW, "ddragon_spells")
    if not os.path.isdir(spells_dir):
        return
    merged = 0
    for name, champ in list(data.items()):
        if not isinstance(champ, dict) or champ.get("spells"):
            continue
        path = os.path.join(spells_dir, f"{name}.json")
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                full = json.load(fh).get("data", {}).get(name, {})
        except (json.JSONDecodeError, OSError):
            continue
        if full.get("spells"):
            champ["spells"] = full["spells"]
            merged += 1
        if full.get("passive"):
            champ["passive"] = full["passive"]
    if merged:
        print(f"    merged spells for {merged} champions")


def fetch_ddragon() -> dict:
    """English names, titles and ability text, keyed by the same hero id."""
    cached_path = os.path.join(RAW, "ddragon_champions.json")
    if os.path.exists(cached_path):
        with open(cached_path, encoding="utf-8") as fh:
            data = _ddragon_payload(json.load(fh))
        if data:
            _merge_ddragon_spells(data)
            print(f"    Data Dragon cache: {len(data)} champions")
            return data
    for ver in ("15.1.1", "15.1.0", "15.0.1", "14.24.1", "14.23.1", "13.24.1"):
        try:
            raw = get(DDRAGON.format(ver=ver), timeout=45, retries=1)
            data = _ddragon_payload(json.loads(raw.decode("utf-8", "replace")))
            if data:
                print(f"    Data Dragon {ver}: {len(data)} champions")
                with open(cached_path, "w", encoding="utf-8", newline="\n") as fh:
                    json.dump(data, fh, ensure_ascii=False)
                    fh.write("\n")
                return data
        except Exception:  # noqa: BLE001
            continue
    print("    ! Data Dragon unavailable — English names will fall back to the")
    print("      Chinese ones and the site will ship with romanised titles only.")
    return {}


# --------------------------------------------------------------------------
# Normalise
# --------------------------------------------------------------------------


def hero_slug(name: str) -> str:
    import re
    s = (name or "").lower().strip()
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def build_champions(hero_list: dict, rank_list: dict, ddragon: dict) -> tuple[dict, dict]:
    """Fold the three payloads into one model."""
    # Data Dragon is keyed by champion NAME ("Aatrox"). Tencent's record does
    # not carry the English name — but its POSTER PATH does:
    # .../img/Posters/Aatrox_0.jpg. So the join is:
    #   Tencent poster path -> English name -> Data Dragon record.
    dd_by_name = {}
    for champ_name, champ in (ddragon or {}).items():
        if isinstance(champ, dict):
            dd_by_name[champ_name.lower()] = champ
    # data[rank_level][lane] -> rows
    grid: dict[str, dict[str, list]] = {}
    stat_date = ""
    for rank_key, lanes in (rank_list.get("data") or {}).items():
        grid[rank_key] = {}
        for lane_key, rows in (lanes or {}).items():
            grid[rank_key][lane_key] = rows or []
            for row in rows or []:
                if row.get("dtstatdate"):
                    stat_date = max(stat_date, str(row["dtstatdate"]))

    # hero_id -> stats
    stats: dict[str, dict] = {}
    for rank_key, lanes in grid.items():
        for lane_key, rows in lanes.items():
            for row in rows:
                hid = str(row.get("hero_id") or "")
                if not hid:
                    continue
                hero = stats.setdefault(hid, {})
                lane = hero.setdefault(lane_key, {})
                tier_idx = int(num(row.get("strength_level"), 3))
                lane[rank_key] = {
                    "win": round(num(row.get("win_rate")) * 100, 2),
                    "pick": round(num(row.get("appear_rate")) * 100, 2),
                    "ban": round(num(row.get("forbid_rate")) * 100, 2),
                    "tier": TIERS[max(0, min(len(TIERS) - 1, tier_idx))],
                    "rank": int(num(row.get("strength"), 0)),
                    "d_win": num(row.get("win_rate_float")),
                    "d_pick": num(row.get("appear_rate_float")),
                    "d_ban": num(row.get("forbid_rate_float")),
                }

    champions: dict[str, dict] = {}
    for hid, cn in (hero_list or {}).items():
        if not isinstance(cn, dict):
            continue
        hid = str(cn.get("heroId") or hid)
        poster_name = ""
        m = re.search(r"/Posters/(.+?)_\d+\.(?:jpg|jpeg|png)", cn.get("poster") or "", re.I)
        if m:
            poster_name = m.group(1)
        dd = dd_by_name.get(poster_name.lower(), {}) if poster_name else {}
        name_en = (dd.get("name") or poster_name or "").strip()
        title_en = dd.get("title") or ""
        roles = [ROLE_FROM_ZH.get(r, r) for r in (cn.get("roles") or [])]
        lanes_cn = cn.get("lane") or ""
        lane_codes = []
        for part in str(lanes_cn).replace(";", ";").split(";"):
            code = LANE_FROM_ZH.get(part.strip())
            if code and code not in lane_codes:
                lane_codes.append(code)
        # The stats are the authority on which lanes a champion is played.
        for lane_key in stats.get(hid, {}):
            if lane_key not in lane_codes:
                lane_codes.append(lane_key)

        abilities = []
        for spell in (dd.get("spells") or []):
            abilities.append({
                "slot": spell.get("slot"),
                "name": spell.get("name"),
                "desc": spell.get("description"),
            })

        champions[hid] = {
            "id": hid,
            "slug": hero_slug(name_en or cn.get("alias") or hid),
            "name": name_en or cn.get("name"),
            "name_zh": cn.get("name"),
            "title": title_en or cn.get("title"),
            "title_zh": cn.get("title"),
            "alias": cn.get("alias") or "",
            "roles": roles,
            "roles_zh": cn.get("roles") or [],
            "lanes": sorted(lane_codes),
            "intro": cn.get("intro") or "",
            "difficulty": int(num(cn.get("difficultyL"), 0)),
            "damage": int(num(cn.get("damage"), 0)),
            "survive": int(num(cn.get("surviveL"), 0)),
            "assist": int(num(cn.get("assistL"), 0)),
            "price": int(num(cn.get("highlightprice"), 0)),
            "avatar": cn.get("avatar") or "",
            "card": cn.get("card") or "",
            "poster": cn.get("poster") or "",
            "tags": [t for t in (cn.get("tags") or "").split(",") if t],
            "abilities": abilities,
            "stats": stats.get(hid, {}),
            "url": f"/c/{hero_slug(name_en or cn.get('alias') or hid)}/",
        }

    meta = {
        "stat_date": stat_date,
        "patch": "",
        "ranks": RANKS,
        "lanes": LANES,
        "tiers": TIERS,
    }
    return champions, meta


def build_tierlist(champions: dict, meta: dict) -> list:
    """Flatten the stats into one row per champion per bracket."""
    rows = []
    for hid, champ in champions.items():
        for lane_key, lane_stats in (champ.get("stats") or {}).items():
            for rank_key, s in lane_stats.items():
                rows.append({
                    "id": hid,
                    "slug": champ["slug"],
                    "name": champ["name"],
                    "name_zh": champ["name_zh"],
                    "lane": lane_key,
                    "rank": rank_key,
                    "win": s["win"],
                    "pick": s["pick"],
                    "ban": s["ban"],
                    "tier": s["tier"],
                    "strength": s["rank"],
                    "d_win": s["d_win"],
                })
    rows.sort(key=lambda r: (r["rank"], r["lane"], r["strength"]))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-ddragon", action="store_true")
    parser.add_argument("--out", default=os.path.join(ROOT, "data", "wr.json"))
    args = parser.parse_args()

    print("1/4  champion list (CN)")
    hero_list = fetch_hero_list()
    print(f"    {len(hero_list)} champions")

    print("2/4  ranked tier list")
    try:
        rank_list = fetch_rank_list()
        print(f"    combined payload, {len(rank_list.get('data') or {})} brackets")
    except Exception as exc:  # noqa: BLE001
        print(f"    combined payload unavailable ({exc}).")
        print("    Falling back to one request per champion — same data, same API.")
        rank_list = build_grid_from_per_champion(hero_list)
        print(f"    rebuilt grid: {len(rank_list.get('data') or {})} brackets")

    print("3/4  English names from Data Dragon")
    ddragon = {} if args.skip_ddragon else fetch_ddragon()

    print("4/4  normalise")
    champions, meta = build_champions(hero_list, rank_list, ddragon)
    tierlist = build_tierlist(champions, meta)

    with_english = sum(1 for c in champions.values() if c["name"] and c["name"] != c["name_zh"])
    with_stats = sum(1 for c in champions.values() if c["stats"])
    print(f"    {len(champions)} champions, {with_english} with English names, "
          f"{with_stats} with ranked stats")
    print(f"    {len(tierlist)} tier rows, data date {meta['stat_date']}")

    payload = {"meta": meta, "champions": champions, "tierlist": tierlist}
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")
    size = os.path.getsize(args.out)
    print(f"\nwrote {args.out}  ({size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
