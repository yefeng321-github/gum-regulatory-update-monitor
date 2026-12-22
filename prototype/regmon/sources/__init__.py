# -*- coding: utf-8 -*-
"""Source adapters: one module per regulator so a broken source can be fixed
or disabled without touching the others.

Each adapter exposes ``fetch(as_of)`` and returns a :class:`SourceResult`
with normalised items plus a health record that is written to
``alerts.json -> stats.source_health`` (and shown in the digest header).
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field


@dataclass
class SourceResult:
    source: str
    items: list[dict] = field(default_factory=list)
    health: dict = field(default_factory=dict)


def item(source: str, date: dt.date, title: str, url: str, *, title_lang: str = "en",
         category: str = "announcement", snippet: str | None = None, ref: str | None = None) -> dict:
    return {
        "source": source,
        "date": date.isoformat(),
        "title": title,
        "title_lang": title_lang,
        "url": url,
        "category": category,
        "snippet": snippet,
        "ref": ref,
    }


def ok_health(items: list[dict], http: int, page: str, note: str = "") -> dict:
    return {"status": "ok", "http": http, "items_fetched": len(items), "error": None,
            "checked_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page": page, "note": note}


def bad_health(status: str, http: int | None, error: str, page: str, note: str = "") -> dict:
    return {"status": status, "http": http, "items_fetched": 0, "error": error,
            "checked_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "page": page, "note": note}
