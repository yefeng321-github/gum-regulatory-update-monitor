#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Backtest: compare the rule-based classifier against the hand-labelled gold set.

    python backtest.py                 uses output/alerts.json (run monitor.py first)
    python backtest.py --offline       rebuilds alerts from data/snapshot.json first
    python backtest.py --json PATH     write metrics json (default output/backtest_metrics.json)
    python backtest.py --md PATH       write a markdown report (default output/backtest_report.md)

The gold set (data/gold.csv) was labelled by hand for every unique announcement
in the 90-day window (one labeler; see the PRD's limitations).
Matching key: source + date + normalised title (first 60 chars).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from regmon import pipeline  # noqa: E402

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"
LEVELS = ["High", "Medium", "Low", "Ignore"]


def _norm(t: str) -> str:
    return "".join(c for c in (t or "").lower() if c.isalnum())[:60]


def _key(source: str, date: str, title: str) -> str:
    return "%s|%s|%s" % (source, date[:10], _norm(title))


def load_gold(path: Path | None = None) -> dict[str, dict]:
    path = path or (DATA / "gold.csv")
    out = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            out[_key(row["source"], row["date"], row["title"])] = row
    return out


def load_tool(result: dict) -> dict[str, dict]:
    out = {}
    for r in result["items"]:
        out[_key(r["source"], r["date"], r["title"])] = r
    return out


def _prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else None
    rc = tp / (tp + fn) if tp + fn else None
    f1 = (2 * p * rc / (p + rc)) if (p and rc) else None
    return {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": rc, "f1": f1}


def metrics(tool: dict[str, dict], gold: dict[str, dict]) -> dict:
    keys = [k for k in gold if k in tool]
    missing = [k for k in gold if k not in tool]
    extra = [k for k in tool if k not in gold]
    pairs = [(gold[k], tool[k]) for k in keys]

    cm = {g: {t: 0 for t in LEVELS} for g in LEVELS}
    for g, r in pairs:
        cm[g["gold_impact"]][r["impact"]] = cm[g["gold_impact"]].get(r["impact"], 0) + 1

    n = len(pairs)
    correct = sum(cm[lv].get(lv, 0) for lv in LEVELS)

    per = {}
    for lv in ("High", "Medium"):
        tp = cm[lv].get(lv, 0)
        fn = sum(cm[lv][t] for t in LEVELS if t != lv)
        fp = sum(cm[g].get(lv, 0) for g in LEVELS if g != lv)
        per[lv] = _prf(tp, fp, fn)

    # Actionable (High + Medium): two views
    def bucket(lv):
        return "Action" if lv in ("High", "Medium") else lv

    act_gold = [g for g, r in pairs if g["gold_impact"] in ("High", "Medium")]
    act_caught = [g for g, r in pairs if g["gold_impact"] in ("High", "Medium") and r["impact"] != "Ignore"]
    act_exact = [g for g, r in pairs if g["gold_impact"] in ("High", "Medium") and r["impact"] == g["gold_impact"]]
    tool_act = [(g, r) for g, r in pairs if r["impact"] in ("High", "Medium")]
    tool_act_ok = [(g, r) for g, r in tool_act if g["gold_impact"] in ("High", "Medium")]

    def ratio(a, b):
        return (a / b) if b else None

    misses = []
    for k in keys:
        g, r = gold[k], tool[k]
        if g["gold_impact"] != r["impact"]:
            misses.append({
                "date": g["date"], "source": g["source"], "title": g["title"],
                "gold": g["gold_impact"], "tool": r["impact"], "score": r.get("score"),
                "signals": r.get("signals", []),
            })
    misses.sort(key=lambda m: ({"High": 0, "Medium": 1, "Low": 2, "Ignore": 3}[m["gold"]],
                               {"High": 0, "Medium": 1, "Low": 2, "Ignore": 3}[m["tool"]]))

    by_source = {}
    for src in ("MPFA", "SFC", "IA", "AMCM"):
        sp = [(g, r) for g, r in pairs if g["source"] == src]
        if not sp:
            continue
        by_source[src] = {
            "n": len(sp),
            "exact": sum(1 for g, r in sp if g["gold_impact"] == r["impact"]),
            "gold_high": sum(1 for g, _ in sp if g["gold_impact"] == "High"),
            "gold_medium": sum(1 for g, _ in sp if g["gold_impact"] == "Medium"),
            "gold_low": sum(1 for g, _ in sp if g["gold_impact"] == "Low"),
            "gold_ignore": sum(1 for g, _ in sp if g["gold_impact"] == "Ignore"),
            "tool_high_correct": sum(1 for g, r in sp if r["impact"] == "High" and g["gold_impact"] == "High"),
            "tool_medium_correct": sum(1 for g, r in sp if r["impact"] == "Medium" and g["gold_impact"] == "Medium"),
        }

    return {
        "n_gold": len(gold), "n_tool_in_window": len(tool), "matched": n,
        "missing_entries": len(missing), "extra_entries": len(extra),
        "accuracy": correct / n if n else None,
        "confusion": cm,
        "per_class": per,
        "actionable": {
            "gold_actionable": len(act_gold),
            "triage_recall": ratio(len(act_caught), len(act_gold)),   # caught at any level (not ignored)
            "strict_recall": ratio(len(act_exact), len(act_gold)),     # exact bucket match
            "tool_actionable": len(tool_act),
            "actionable_precision": ratio(len(tool_act_ok), len(tool_act)),
        },
        "high_recall": per["High"]["recall"], "high_precision": per["High"]["precision"],
        "severe_misses": sum(1 for g, r in pairs if g["gold_impact"] == "High" and r["impact"] != "High"),
        "false_alarms": sum(1 for g, r in pairs if g["gold_impact"] == "Ignore" and r["impact"] in ("High", "Medium")),
        "misses": misses,
        "by_source": by_source,
    }


def render_md(m: dict, result: dict) -> str:
    st = result["stats"]
    lines = []
    a = lines.append
    a("# Backtest — Regulatory Update Monitor v%s" % result["meta"]["version"])
    a("")
    a("- Window: **%s → %s** (%d days)  ·  rules `%s`  ·  gold set: %d hand-labelled items  ·  run %s"
      % (st["window_start"], st["as_of"], st["window_days"], st["rules_version"], m["n_gold"], st["generated_at"]))
    a("")
    a("## Headline")
    a("")
    a("| Metric | Value |")
    a("|---|---|")
    acc = m["accuracy"]
    a("| 4-class accuracy (High/Medium/Low/Ignore) | %d/%d = %.1f%% |" % (round(acc * m["matched"]), m["matched"], acc * 100))
    a("| High recall (gold High → tool High) | %d/%d = %.0f%% |" % (
        m["per_class"]["High"]["tp"], m["per_class"]["High"]["tp"] + m["per_class"]["High"]["fn"],
        (m["per_class"]["High"]["recall"] or 0) * 100))
    a("| High precision (tool High → gold High) | %d/%d = %.0f%% |" % (
        m["per_class"]["High"]["tp"], m["per_class"]["High"]["tp"] + m["per_class"]["High"]["fp"],
        (m["per_class"]["High"]["precision"] or 0) * 100))
    a("| Actionable triage recall (gold H+M caught at any level) | %d/%d = %.0f%% |" % (
        round(m["actionable"]["triage_recall"] * m["actionable"]["gold_actionable"]),
        m["actionable"]["gold_actionable"], m["actionable"]["triage_recall"] * 100))
    a("| Actionable strict recall (exact bucket) | %d/%d = %.0f%% |" % (
        round(m["actionable"]["strict_recall"] * m["actionable"]["gold_actionable"]),
        m["actionable"]["gold_actionable"], m["actionable"]["strict_recall"] * 100))
    a("| Actionable precision (tool H+M → gold H+M) | %d/%d = %.0f%% |" % (
        round(m["actionable"]["actionable_precision"] * m["actionable"]["tool_actionable"]),
        m["actionable"]["tool_actionable"], m["actionable"]["actionable_precision"] * 100))
    a("| Severe misses (gold High → tool lower) | %d |" % m["severe_misses"])
    a("| False alarms (gold Ignore → tool H/M) | %d |" % m["false_alarms"])
    a("")
    a("## Confusion matrix (rows = gold, columns = tool)")
    a("")
    a("| gold \\ tool | High | Medium | Low | Ignore | total |")
    a("|---|---|---|---|---|---|")
    for g in LEVELS:
        row = m["confusion"][g]
        a("| **%s** | %d | %d | %d | %d | %d |" % (g, row["High"], row["Medium"], row["Low"], row["Ignore"], sum(row.values())))
    a("")
    a("## By source")
    a("")
    a("| Source | n | exact | gold H / M / L / Ign | correct H | correct M |")
    a("|---|---|---|---|---|---|")
    for src, b in m["by_source"].items():
        a("| %s | %d | %d | %d / %d / %d / %d | %d | %d |" % (
            src, b["n"], b["exact"], b["gold_high"], b["gold_medium"], b["gold_low"], b["gold_ignore"],
            b["tool_high_correct"], b["tool_medium_correct"]))
    a("")
    a("## Mismatches (%d)" % len(m["misses"]))
    a("")
    a("| date | source | gold | tool | score | title |")
    a("|---|---|---|---|---|---|")
    for x in m["misses"]:
        a("| %s | %s | %s | %s | %s | %s |" % (x["date"], x["source"], x["gold"], x["tool"], x["score"], x["title"][:96].replace("|", "/")))
    a("")
    a("_Calibration, not validation: the same 90-day window was used to tune the keyword weights, and labels are one reviewer's judgement._")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="rebuild alerts from snapshot first")
    ap.add_argument("--json", default=str(OUT / "backtest_metrics.json"))
    ap.add_argument("--md", default=str(OUT / "backtest_report.md"))
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if args.offline:
        res = pipeline.build(offline=True)
    else:
        p = OUT / "alerts.json"
        if not p.exists():
            ap.error("output/alerts.json not found — run `python monitor.py` (or --offline) first")
        res = json.loads(p.read_text(encoding="utf-8"))
    gold = load_gold()
    tool = load_tool(res)
    m = metrics(tool, gold)
    Path(args.json).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(args.md).write_text(render_md(m, res), encoding="utf-8")
    if not args.quiet:
        print("accuracy %.1f%% (%d/%d) | High recall %.0f%% precision %.0f%% | triage recall %.0f%% strict %.0f%% | severe misses %d false alarms %d"
              % (m["accuracy"] * 100, round(m["accuracy"] * m["matched"]), m["matched"],
                 (m["high_recall"] or 0) * 100, (m["high_precision"] or 0) * 100,
                 m["actionable"]["triage_recall"] * 100, m["actionable"]["strict_recall"] * 100,
                 m["severe_misses"], m["false_alarms"]))
        print("wrote", args.json, "and", args.md)
        for x in m["misses"]:
            print("  %s gold=%-6s tool=%-6s %s" % (x["date"], x["gold"], x["tool"], x["title"][:80]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
