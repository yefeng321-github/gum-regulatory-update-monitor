# -*- coding: utf-8 -*-
"""MPFA adapter — press releases.

Public JSON endpoint used by the MPFA press-release list page itself
(POST, JSON body with year + dataSourceId). Returns the whole year per call.
English titles are embedded as HTML anchors; we strip the tags.
"""
from __future__ import annotations

import datetime as dt
import json

from .. import util
from . import SourceResult, item, ok_health, bad_health

SOURCE = "MPFA"
NAME = "MPFA (Mandatory Provident Fund Schemes Authority)"
API = "https://www.mpfa.org.hk/api/feature/pressrelease/data"
LIST_PAGE = "https://www.mpfa.org.hk/en/info-centre/press-releases"
DATASOURCE_ID = "{FDB292CA-7C79-43B7-A40B-D546423BBF74}"


def fetch(as_of: dt.date | None = None) -> SourceResult:
    as_of = as_of or dt.date.today()
    items: list[dict] = []
    errors: list[str] = []
    http_seen: int | None = None
    for year in (as_of.year, as_of.year - 1):
        payload = json.dumps({"year": str(year), "currentPage": 0, "pageSize": 300,
                              "currentLanguage": "en", "dataSourceId": DATASOURCE_ID}).encode("utf-8")
        try:
            raw = json.loads(util.http_get(API, data=payload).decode("utf-8"))
            http_seen = 200
        except Exception as e:  # record and continue with the other year
            errors.append("%s: %s" % (year, str(e)[:180]))
            continue
        for n in raw.get("news", []):
            try:
                d = util.parse_date_any(n["date"])
            except Exception:
                continue
            title = util.strip_html(n.get("title", ""))
            url = "https://www.mpfa.org.hk" + (n.get("url") or "")
            items.append(item(SOURCE, d, util.squash(title), url, title_lang="en",
                              category="press-release", ref=(n.get("url") or "").rsplit("/", 1)[-1]))
    items.sort(key=lambda x: x["date"], reverse=True)
    if not items:
        return SourceResult(SOURCE, [], bad_health(util.FAILED, http_seen, "; ".join(errors) or "no items",
                                                   LIST_PAGE))
    health = ok_health(items, http_seen or 200, LIST_PAGE,
                       note="official press-release JSON API; years fetched: %d, %d" % (as_of.year, as_of.year - 1))
    if errors:
        health["error"] = "; ".join(errors)[:300]
        health["status"] = "partial"
    return SourceResult(SOURCE, items, health)
