# -*- coding: utf-8 -*-
"""SFC adapter — official RSS feeds + static policy-statements table.

The SFC website is largely client-rendered, so most HTML list pages return an
empty app shell to scripted clients.  Two server-side surfaces do work and are
public:

1. Three official RSS feeds (XML, served at the RSS-Feeds pages themselves):
       https://www.sfc.hk/en/RSS-Feeds/Circulars
       https://www.sfc.hk/en/RSS-Feeds/Consultations-and-Conclusions
       https://www.sfc.hk/en/RSS-Feeds/Press-releases
   Each item carries <guid> (refNo, e.g. 26EC89), <link> and <pubDate>.

2. The "Policy statements and announcements" page is a static HTML table
   (rows: <td>08 Oct 2026</td><td><a href="...">Title</a></td>).  It is low
   frequency, but adds statements that never appear in the three RSS feeds.

Feeds are short (5-7 items each at any time), so the live snapshot covers
recent weeks only; older history is available from the policy-statements
table (2016 -> today).  Both are merged and de-duplicated by link.
"""
from __future__ import annotations

import datetime as dt
import re
import urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

from .. import util
from . import SourceResult, item, ok_health, bad_health

SOURCE = "SFC"
NAME = "SFC (Securities and Futures Commission)"
FEEDS = {
    "circular": "https://www.sfc.hk/en/RSS-Feeds/Circulars",
    "consultation": "https://www.sfc.hk/en/RSS-Feeds/Consultations-and-Conclusions",
    "press-release": "https://www.sfc.hk/en/RSS-Feeds/Press-releases",
}
POLICY_PAGE = "https://www.sfc.hk/en/News-and-announcements/Policy-statements-and-announcements"

_ROW = re.compile(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", re.S)
_LINK = re.compile(r'href="([^"]+)"[^>]*>(.*?)</a>', re.S)


def _parse_feed(raw: bytes, category: str) -> list[dict]:
    root = ET.fromstring(raw)
    out: list[dict] = []
    for it in root.iter("item"):
        title = util.squash(util.strip_html(it.findtext("title") or ""))
        link = (it.findtext("link") or "").strip()
        if not title or not link:
            continue
        pd = (it.findtext("pubDate") or "").strip()
        try:
            d = parsedate_to_datetime(pd).date()
        except Exception:
            try:
                d = util.parse_date_any(pd)
            except ValueError:
                continue
        guid = (it.findtext("guid") or "").strip() or link.rsplit("=", 1)[-1]
        out.append(item(SOURCE, d, title, link, title_lang="en",
                        category=category, ref=guid))
    return out


def _parse_policy_table(h: str) -> list[dict]:
    out: list[dict] = []
    for ds, cell in _ROW.findall(h):
        m = _LINK.search(cell)
        if not m:
            continue
        try:
            d = util.parse_date_any(ds)
        except ValueError:
            continue
        url = urllib.parse.urljoin("https://www.sfc.hk", util.strip_html(m.group(1)).strip())
        out.append(item(SOURCE, d, util.squash(util.strip_html(m.group(2))), url,
                        title_lang="en", category="policy-statement",
                        ref=url.rsplit("/", 1)[-1]))
    return out


def fetch(as_of: dt.date | None = None) -> SourceResult:
    items: list[dict] = []
    errors: list[str] = []
    feeds_ok = 0
    for cat, url in FEEDS.items():
        try:
            raw = util.http_get(url, timeout=40)
            got = _parse_feed(raw, cat)
            feeds_ok += 1
            items += got
        except Exception as e:
            errors.append("%s: %s" % (cat, str(e)[:120]))
    # supplementary static table (kept even if feeds fail)
    table: list[dict] = []
    try:
        h = util.http_get(POLICY_PAGE, timeout=40).decode("utf-8", errors="ignore")
        table = _parse_policy_table(h)
        items += table
    except Exception as e:
        errors.append("policy table: %s" % str(e)[:120])
    # de-duplicate by URL (a refNo can appear in more than one feed)
    seen: set[str] = set()
    uniq: list[dict] = []
    for it in items:
        key = it["url"].strip()
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    uniq.sort(key=lambda x: x["date"], reverse=True)
    if not uniq:
        return SourceResult(SOURCE, [], bad_health(util.FAILED, None,
                                                   "; ".join(errors) or "no items", POLICY_PAGE))
    health = ok_health(uniq, 200,
                       "SFC RSS feeds (3) + policy-statements table",
                       note="RSS feeds ok: %d/3; policy-statement rows: %d; total unique items: %d" % (
                           feeds_ok, len(table), len(uniq)))
    if errors:
        health["status"] = "partial"
        health["error"] = "; ".join(errors)[:300]
    return SourceResult(SOURCE, uniq, health)
