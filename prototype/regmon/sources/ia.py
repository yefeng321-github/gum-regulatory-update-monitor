# -*- coding: utf-8 -*-
"""IA (Insurance Authority) adapter — official press-release RSS feed.

www.ia.org.hk sits behind a Cloudflare managed challenge for HTML pages
(HTTP 403 to scripted clients), but the Authority publishes two public RSS
feeds that return the full press-release list as XML:

    https://www.ia.org.hk/en/rss/rss_news_en.xml   (476 items, 2015 -> today)
    https://www.ia.org.hk/sc/rss/rss_news_sc.xml   (Simplified Chinese mirror)

We use the English feed; the Chinese one is kept as a fallback.  No login,
no challenge bypass: plain GET of a public XML feed.

Item shape: <item><pubDate>2026-12-09</pubDate><title>...</title>
            <link>https://www.ia.org.hk/en/infocenter/press_releases/20261209.html</link>
            <description /></item>
"""
from __future__ import annotations

import datetime as dt
import xml.etree.ElementTree as ET

from .. import util
from . import SourceResult, item, ok_health, bad_health

SOURCE = "IA"
NAME = "IA (Insurance Authority)"
RSS_EN = "https://www.ia.org.hk/en/rss/rss_news_en.xml"
RSS_SC = "https://www.ia.org.hk/sc/rss/rss_news_sc.xml"
PAGE = "https://www.ia.org.hk/en/infocenter/press_releases.html"


def _parse(raw: bytes) -> list[dict]:
    root = ET.fromstring(raw)
    out: list[dict] = []
    for it in root.iter("item"):
        date_s = (it.findtext("pubDate") or "").strip()
        title = util.squash(util.strip_html(it.findtext("title") or ""))
        link = (it.findtext("link") or "").strip()
        if not title or not link:
            continue
        try:
            d = dt.date.fromisoformat(date_s[:10])
        except ValueError:
            try:
                d = util.parse_date_any(date_s)
            except ValueError:
                continue
        # ref: last path segment of the link, e.g. 20261209.html
        out.append(item(SOURCE, d, title, link, title_lang="en",
                        category="press-release", ref=link.rsplit("/", 1)[-1]))
    return out


def fetch(as_of: dt.date | None = None) -> SourceResult:
    errors: list[str] = []
    raw = None
    used = "en"
    last_exc: Exception | None = None
    try:
        raw = util.http_get(RSS_EN, timeout=40)
    except Exception as e:
        last_exc = e
        errors.append("en feed: %s" % str(e)[:160])
    if raw is None:
        try:
            raw = util.http_get(RSS_SC, timeout=40)
            used = "sc"
        except Exception as e:
            last_exc = e
            errors.append("sc feed: %s" % str(e)[:160])
    if raw is None:
        return SourceResult(SOURCE, [], bad_health(util.FAILED, util.http_status_of(last_exc) if last_exc else None,
                                                   "; ".join(errors), RSS_EN))
    try:
        items = _parse(raw)
    except Exception as e:
        return SourceResult(SOURCE, [], bad_health(util.FAILED, 200,
                                                   "RSS parse error: %s" % str(e)[:160], RSS_EN))
    items.sort(key=lambda x: x["date"], reverse=True)
    if not items:
        return SourceResult(SOURCE, [], bad_health(util.EMPTY, 200, "RSS returned no items", RSS_EN))
    health = ok_health(items, 200, RSS_EN if used == "en" else RSS_SC,
                       note="official RSS feed (%s); %d items from %s to %s" % (
                           "rss_news_en.xml" if used == "en" else "rss_news_sc.xml",
                           len(items), items[-1]["date"], items[0]["date"]))
    if errors:
        health["status"] = "partial"
        health["error"] = "; ".join(errors)[:300]
    return SourceResult(SOURCE, items, health)
