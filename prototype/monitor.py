#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GUM Regulatory Update Monitor — command line entry point (v0.2).

    python monitor.py                 live fetch of the four regulators, 90-day window
    python monitor.py --offline       use data/snapshot.json (no network; reproducible)
    python monitor.py --as-of 2026-12-22 --days 90
    python monitor.py --out DIR       write alerts.json / alerts.csv / alerts_digest.html to DIR

Exit code: 0 if at least one source returned items, 2 if every source failed.
Standard library only. curl (built-in on Windows 10+, macOS, most Linux) is
used as the HTTP transport when present; urllib otherwise.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from regmon import __version__, pipeline  # noqa: E402


def _parse_date(s: str | None) -> dt.date:
    if not s:
        return dt.date.today()
    return dt.date.fromisoformat(s)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="GUM Regulatory Update Monitor prototype")
    ap.add_argument("--as-of", help="as-of date YYYY-MM-DD (default: today)")
    ap.add_argument("--days", type=int, default=pipeline.DEFAULT_DAYS, help="look-back window in days (default 90)")
    ap.add_argument("--offline", action="store_true", help="use data/snapshot.json instead of network")
    ap.add_argument("--out", help="output directory (default: prototype/output)")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--version", action="version", version="regmon " + __version__)
    args = ap.parse_args(argv)

    try:
        as_of = _parse_date(args.as_of)
    except ValueError:
        ap.error("--as-of must be YYYY-MM-DD")

    result = pipeline.build(as_of=as_of, days=args.days, offline=args.offline)
    paths = pipeline.write_outputs(result, Path(args.out) if args.out else None)

    st = result["stats"]
    if not args.quiet:
        print("GUM Regulatory Update Monitor v%s  |  mode=%s  |  as of %s  |  window %s -> %s (%d days)"
              % (__version__, result["meta"]["mode"], st["as_of"], st["window_start"], st["as_of"], st["window_days"]))
        print("fetched %d items from %d sources -> %d in window -> %d unique (%d duplicate(s) merged)"
              % (st["fetched_total"], len(st["source_health"]), st["in_window_total"],
                 st["unique_in_window"], st["duplicates"]))
        print("High %d | Medium %d | Low %d | Ignored %d"
              % (st["counts"].get("High", 0), st["counts"].get("Medium", 0),
                 st["counts"].get("Low", 0), st["counts"].get("Ignore", 0)))
        for name, h in st["source_health"].items():
            sb = st["by_source"].get(name, {})
            print("  %-5s %-8s fetched=%3d in_window=%2d %s"
                  % (name, h.get("status"), sb.get("fetched", 0), sb.get("in_window", 0),
                     ("error: " + str(h.get("error"))[:80]) if h.get("error") else ""))
        print("outputs:", ", ".join(str(p) for p in paths.values()))
    healthy = any(h.get("status") in ("ok", "partial") for h in st["source_health"].values())
    return 0 if healthy else 2


if __name__ == "__main__":
    raise SystemExit(main())
