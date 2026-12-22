# -*- coding: utf-8 -*-
"""Pipeline: fetch (or load snapshot) -> window -> classify -> summarise -> dedupe -> stats."""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from . import __version__, util
from .rules import RULES_VERSION, classify
from .summarize import summarize
from .sources import amcm, ia, mpfa, sfc

ROOT = Path(__file__).resolve().parents[1]  # prototype/
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "output"
SNAPSHOT = DATA_DIR / "snapshot.json"

SOURCES = (mpfa, sfc, amcm, ia)
SOURCE_ORDER = {"MPFA": 0, "SFC": 1, "IA": 2, "AMCM": 3}
DEFAULT_DAYS = 90
IMPACT_RANK = {"High": 0, "Medium": 1, "Low": 2, "Ignore": 3}


def _fetch_one(mod) -> tuple[str, dict]:
    """Fetch one source; never raises (failure is recorded in health)."""
    try:
        r = mod.fetch()
        return mod.SOURCE, {"items": r.items, "health": dict(r.health)}
    except Exception as e:  # defensive: adapters already catch, but keep pipeline alive
        return mod.SOURCE, {"items": [], "health": {
            "status": util.FAILED, "http": None, "items_fetched": 0,
            "error": "adapter crashed: %r" % (e,), "checked_at": util.now_iso(),
            "page": "", "note": ""}}


def fetch_live(source_names: tuple[str, ...] | None = None) -> dict[str, dict]:
    mods = [m for m in SOURCES if not source_names or m.SOURCE in source_names]
    out: dict[str, dict] = {}
    with cf.ThreadPoolExecutor(max_workers=len(mods)) as ex:
        for name, payload in ex.map(_fetch_one, mods):
            out[name] = payload
    return out


def load_snapshot(path: Path | None = None) -> dict[str, dict]:
    path = path or SNAPSHOT
    snap = json.loads(Path(path).read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for name, d in snap["sources"].items():
        health = dict(d.get("health") or {})
        health["mode"] = "offline_snapshot"
        health["snapshot_fetched_at"] = snap.get("fetched_at")
        out[name] = {"items": d["items"], "health": health}
    return out


def _norm_title(t: str) -> str:
    return "".join(ch for ch in (t or "").lower() if ch.isalnum() or "\u4e00" <= ch <= "\u9fff")


def _item_id(source: str, date: str, url: str) -> str:
    return hashlib.sha1(("%s|%s|%s" % (source, date, url)).encode("utf-8")).hexdigest()[:10]


def build(as_of: dt.date | None = None, days: int = DEFAULT_DAYS, offline: bool = False,
          snapshot_path: Path | None = None,
          fetched: dict[str, dict] | None = None) -> dict:
    """Build the full result dict (no file side effects)."""
    as_of = as_of or dt.date.today()
    run_at = util.now_iso()
    window_start = as_of - dt.timedelta(days=days)
    payload = fetched if fetched is not None else (
        load_snapshot(snapshot_path) if offline else fetch_live())

    records: list[dict] = []
    stats_by_source: dict[str, dict] = {}
    source_health: dict[str, dict] = {}
    fetched_total = 0
    for name in sorted(payload, key=lambda n: SOURCE_ORDER.get(n, 9)):
        d = payload[name]
        source_health[name] = d["health"]
        fetched_total += len(d["items"])
        in_win = 0
        for it in d["items"]:
            try:
                date = it["date"] if isinstance(it["date"], str) else it["date"].isoformat()
                dd = dt.date.fromisoformat(date[:10])
            except Exception:
                continue
            if not (window_start <= dd <= as_of):
                continue
            in_win += 1
            cls = classify(it["source"], it["title"], it.get("snippet") or "", it.get("category", ""))
            summ = summarize(it, cls)
            rec = {
                "id": _item_id(it["source"], date, it["url"]),
                "source": it["source"], "date": date, "category": it.get("category", ""),
                "title": it["title"], "url": it["url"],
                "title_lang": it.get("title_lang", "en"),
                "business_lines": cls.get("business_lines") or [],
                "impact": cls.get("impact") or "Ignore",
                "relevance": cls.get("relevance", "ignored"),
                "score": cls.get("score", 0),
                "signals": cls.get("signals") or [],
                "impact_reason": cls.get("reason", ""),
                "summary": summ["summary"],
                "gloss": summ.get("gloss"),
                "implication": summ["implication"],
                "action": summ["action"],
                "summary_method": summ["summary_method"],
                "rules_version": RULES_VERSION,
                "run_at": run_at,
            }
            # cross-source duplicate detection: same normalised headline
            rec["_norm"] = _norm_title(it["title"])
            records.append(rec)
        stats_by_source[name] = {"in_window": in_win}

    # ---- de-duplicate across sources (keep the first source in SOURCE_ORDER)
    records.sort(key=lambda r: (r["date"], SOURCE_ORDER.get(r["source"], 9)))
    primary: dict[str, dict] = {}
    dupes = 0
    for r in records:
        key = r["_norm"]
        if key in primary:
            first = primary[key]
            r["duplicate_of"] = first["id"]
            first.setdefault("also_sources", []).append(r["source"])
            dupes += 1
        else:
            primary[key] = r

    all_records = sorted(records, key=lambda r: (IMPACT_RANK.get(r["impact"], 9), r["date"], r["source"]), reverse=False)
    # order within impact: newest first
    all_records.sort(key=lambda r: (IMPACT_RANK.get(r["impact"], 9), -dt.date.fromisoformat(r["date"]).toordinal(),
                                    SOURCE_ORDER.get(r["source"], 9)))
    unique = [r for r in all_records if not r.get("duplicate_of")]
    for r in all_records:
        r.pop("_norm", None)

    counts = {"High": 0, "Medium": 0, "Low": 0, "Ignore": 0}
    for r in unique:
        counts[r["impact"]] = counts.get(r["impact"], 0) + 1
    for name, sb in stats_by_source.items():
        sb["high"] = sum(1 for r in unique if r["source"] == name and r["impact"] == "High")
        sb["medium"] = sum(1 for r in unique if r["source"] == name and r["impact"] == "Medium")
        sb["low"] = sum(1 for r in unique if r["source"] == name and r["impact"] == "Low")
        sb["fetched"] = len(payload[name]["items"])

    stats = {
        "as_of": as_of.isoformat(), "window_start": window_start.isoformat(),
        "window_days": days, "generated_at": run_at,
        "rules_version": RULES_VERSION,
        "fetched_total": fetched_total,
        "in_window_total": len(records),
        "unique_in_window": len(unique),
        "duplicates": dupes,
        "counts": counts,
        "relevant": len(unique) - counts.get("Ignore", 0),
        "ignored": counts.get("Ignore", 0),
        "by_source": stats_by_source,
        "source_health": source_health,
    }
    return {
        "meta": {"tool": "GUM Regulatory Update Monitor", "version": __version__,
                 "rules_version": RULES_VERSION, "as_of": as_of.isoformat(),
                 "window_days": days, "window_start": window_start.isoformat(),
                 "run_at": run_at, "mode": "offline_snapshot" if offline else "live"},
        "stats": stats,
        "items": all_records,
    }


def write_outputs(result: dict, out_dir: Path | None = None) -> dict[str, Path]:
    from . import outputs
    out_dir = Path(out_dir) if out_dir else OUT_DIR
    return outputs.write(result, out_dir)
