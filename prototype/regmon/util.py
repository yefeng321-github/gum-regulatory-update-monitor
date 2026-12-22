# -*- coding: utf-8 -*-
"""Shared helpers: resilient HTTP, date parsing, text normalisation."""
from __future__ import annotations

import datetime as dt
import html as _html
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request

USER_AGENT = "GUM-RegMonitor-prototype/0.2 (public data only; contact: candidate)"

# Statuses recorded in stats.source_health
OK = "ok"
EMPTY = "empty"
BLOCKED = "blocked"
FAILED = "failed"

_CURL = shutil.which("curl")


class HttpStatusError(RuntimeError):
    """HTTP status >= 400 returned by the transport."""

    def __init__(self, code: int | None, message: str):
        super().__init__(message)
        self.code = code


def _curl(url: str, data: bytes | None, hdrs: dict, timeout: int) -> bytes:
    """curl transport. Some regulator hosts reset Python's TLS handshake from
    certain networks, and Python's urllib is slow to fail over; curl is fast
    and is present on Windows 10+, macOS and most Linux images."""
    cmd = ["curl", "-sS", "-L", "--http1.1", "--max-time", str(timeout),
           "-w", "\n__REGMON_STATUS__%{http_code}"]
    for k, v in hdrs.items():
        cmd += ["-H", f"{k}: {v}"]
    if data is not None:
        cmd += ["-X", "POST", "--data-binary", "@-"]
    cmd.append(url)
    out = subprocess.run(cmd, input=data, capture_output=True, timeout=timeout + 20)
    body, status = out.stdout, None
    m = re.search(rb"\n__REGMON_STATUS__(\d{3})\s*$", body or b"")
    if m:
        status = int(m.group(1))
        body = body[:m.start()]
    if out.returncode != 0 or status is None:
        raise RuntimeError("curl exit %s: %s" % (
            out.returncode, (out.stderr or b"").decode("utf-8", "ignore")[:200]))
    if status >= 400:
        raise HttpStatusError(status, "HTTP %d from %s" % (status, url))
    return body


def _urllib(url: str, data: bytes | None, hdrs: dict, timeout: int) -> bytes:
    req = urllib.request.Request(url, data=data, headers=hdrs,
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_get(url: str, *, data: bytes | None = None, headers: dict | None = None,
             timeout: int = 30, tries: int = 3) -> bytes:
    """GET (or POST when *data* is given) with retries.
    Uses curl when installed (fast, reliable TLS), else urllib. Raises
    RuntimeError on failure; HTTP 4xx/5xx are re-raised as HttpStatusError
    (``.code`` holds the status)."""
    hdrs = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if headers:
        hdrs.update(headers)
    if data is not None:
        hdrs.setdefault("Content-Type", "application/json")
    transport = _curl if _CURL else _urllib
    last: Exception | None = None
    for attempt in range(tries):
        try:
            return transport(url, data, hdrs, timeout)
        except HttpStatusError as e:  # real HTTP status — do not retry 4xx
            last = e
            if e.code is not None and 400 <= e.code < 500:
                break
            time.sleep(1.2 * (attempt + 1))
        except Exception as e:  # network/TLS errors are retried
            last = e
            time.sleep(1.2 * (attempt + 1))
    raise RuntimeError("GET %s failed: %r" % (url, last)) from last


def http_status_of(exc: Exception | None) -> int | None:
    if exc is None:
        return None
    code = getattr(exc, "code", None)
    if isinstance(code, int):
        return code
    m = re.search(r"HTTP Error (\d{3})", str(exc))
    return int(m.group(1)) if m else None


def strip_html(s: str) -> str:
    return _html.unescape(re.sub(r"<[^>]+>", " ", s or "")).strip()


def squash(s: str) -> str:
    """Collapse whitespace and normalise unicode spaces/quotes for storage."""
    s = (s or "").replace("\u00a0", " ").replace("\u3000", " ")
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()


def parse_date_any(s: str) -> dt.date:
    s = squash(s)
    for fmt in ("%d/%m/%Y", "%d %b %Y", "%d %B %Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S",
                "%Y/%m/%d", "%b %d, %Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    raise ValueError("unrecognised date: %r" % s)


def now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
