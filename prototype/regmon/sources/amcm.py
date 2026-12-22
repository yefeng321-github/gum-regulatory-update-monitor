# -*- coding: utf-8 -*-
"""AMCM (Macau) adapter — press releases and notices.

www.amcm.gov.mo is a single-page app: every page URL returns the same 8 KB
app shell. The data behind it is a public JSON API that the page itself calls:

    GET https://www.amcm.gov.mo/api/v1.0/cms/news
        ?PageSize=50&Page={n}&Filters.CatSlug={gap|notice}&Filters.IncludeSubCats=true

Categories (from /api/v1.0/news/all_news_cat):
    gap    -> 新聞發佈 (press releases)
    notice -> 通知公告 (notices / public warnings)
    gee    -> 統計發佈 (statistics releases — excluded by design, see PRD)

Content is published in Chinese (and Portuguese); the API returns no English
title, so items are stored with ``title_lang="zh"`` and summarised through the
zh keyword glossary in ``regmon.rules`` / ``regmon.summarize``.
PageSize above 50 is rejected by the API ("參數無效: PageSize").
"""
from __future__ import annotations

import datetime as dt
import json
import urllib.parse

from .. import util
from . import SourceResult, item, ok_health, bad_health

SOURCE = "AMCM"
NAME = "AMCM (Monetary Authority of Macao)"
API = "https://www.amcm.gov.mo/api/v1.0/cms/news"
LISTING = {
    "gap": "https://www.amcm.gov.mo/en/news-and-events/press-releases/",
    "notice": "https://www.amcm.gov.mo/en/news-and-events/notices/",
}
CATEGORIES = (("gap", "press-release"), ("notice", "notice"))
PAGE_SIZE = 50
MAX_PAGES = 2  # 100 items per category; page 1 alone already covers ~9 months


def _fetch_category(cat: str, label: str) -> tuple[list[dict], list[str]]:
    out: list[dict] = []
    errs: list[str] = []
    for page in range(1, MAX_PAGES + 1):
        q = urllib.parse.urlencode({"PageSize": PAGE_SIZE, "Page": page,
                                    "Filters.CatSlug": cat, "Filters.IncludeSubCats": "true"})
        try:
            raw = json.loads(util.http_get(API + "?" + q, timeout=60).decode("utf-8"))
        except Exception as e:
            errs.append("page %d: %s" % (page, str(e)[:160]))
            break
        if raw.get("code") not in (0, "0"):
            errs.append("page %d: API code %r %s" % (page, raw.get("code"), raw.get("message")))
            break
        batch = (raw.get("data") or {}).get("data") or []
        for it in batch:
            try:
                d = util.parse_date_any(it.get("date", ""))
            except Exception:
                continue
            title = util.squash(util.strip_html(it.get("title") or ""))
            snippet = util.squash(util.strip_html(it.get("content") or ""))[:400]
            out.append(item(SOURCE, d, title, LISTING[cat], title_lang="zh", category=label,
                            snippet=snippet or None, ref="id=%s&slug=%s" % (it.get("id"), it.get("slug"))))
        if len(batch) < PAGE_SIZE:
            break
    return out, errs


def fetch(as_of: dt.date | None = None) -> SourceResult:
    items: list[dict] = []
    errors: list[str] = []
    for cat, label in CATEGORIES:
        got, errs = _fetch_category(cat, label)
        items += got
        errors += ["%s: %s" % (cat, e) for e in errs]
    items.sort(key=lambda x: x["date"], reverse=True)
    if not items:
        return SourceResult(SOURCE, [], bad_health(util.FAILED, None, "; ".join(errors) or "no items",
                                                   API))
    health = ok_health(items, 200, API, note="cms/news JSON API; categories gap(新聞發佈)+notice(通知公告)")
    if errors:
        health["status"] = "partial"
        health["error"] = "; ".join(errors)[:300]
    return SourceResult(SOURCE, items, health)
