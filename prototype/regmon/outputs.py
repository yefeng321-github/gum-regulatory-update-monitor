# -*- coding: utf-8 -*-
"""Writers for the three digest artefacts: alerts.json, alerts.csv, alerts_digest.html."""
from __future__ import annotations

import csv
import datetime as dt
import html
import json
from pathlib import Path

SRC_LABEL = {"MPFA": "MPFA", "SFC": "SFC", "IA": "IA", "AMCM": "AMCM"}

CSS = """
:root{--ink:#111827;--muted:#6b7280;--line:#e5e7eb;--bg:#f6f7f9;--card:#ffffff;
--high:#b42318;--high-bg:#fef3f2;--high-line:#fecdca;--med:#b54708;--med-bg:#fffaeb;--med-line:#fede89;
--low:#344054;--low-bg:#f2f4f7;--low-line:#d0d5dd;--ok:#067647;--okbg:#ecfdf3;--bad:#b42318;--badbg:#fef3f2}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"PingFang HK","Microsoft YaHei",sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:0 22px}
header.top{background:#0f172a;color:#fff;padding:26px 0 20px}
.brand{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#94a3b8}
.brand b{color:#fff;letter-spacing:.02em}
header h1{margin:6px 0 4px;font-size:26px;letter-spacing:-.01em}
header .meta{color:#cbd5e1;font-size:13px}
header .meta b{color:#fff;font-weight:600}
main{padding:22px 0 40px}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:0 0 18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 12px 10px}
.kpi .n{font-size:22px;font-weight:700;line-height:1.1}
.kpi .l{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin-top:3px}
.kpi.high .n{color:var(--high)} .kpi.med .n{color:var(--med)}
.health{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.hchip{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 11px;font-size:12px}
.hchip b{font-weight:600}
.hchip.ok{border-color:#abefc6;background:var(--okbg);color:#067647}
.hchip.partial{border-color:#fede89;background:var(--med-bg);color:#93370d}
.hchip.bad{border-color:#fecdca;background:var(--badbg);color:var(--bad)}
.banner{border:1px solid var(--high-line);background:var(--high-bg);color:#912018;border-radius:10px;padding:12px 14px;margin:0 0 16px;font-size:13px}
.banner b{display:block;margin-bottom:2px}
h2.sec{font-size:15px;letter-spacing:.01em;margin:26px 0 10px;display:flex;align-items:baseline;gap:8px}
h2.sec .n{font-size:12px;color:var(--muted);font-weight:500}
h2.sec.high{color:var(--high)} h2.sec.med{color:var(--med)} h2.sec.low{color:var(--low)}
.card{background:var(--card);border:1px solid var(--line);border-left-width:4px;border-radius:10px;padding:13px 15px 11px;margin:0 0 10px}
.card.high{border-left-color:var(--high)} .card.med{border-left-color:#dc6803} .card.low{border-left-color:#98a2b3}
.crow{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--muted);flex-wrap:wrap}
.src{background:#111827;color:#fff;border-radius:4px;padding:1px 6px;font-size:11px;font-weight:600;letter-spacing:.02em}
.cat{text-transform:capitalize}
.score{margin-left:auto;font-variant-numeric:tabular-nums}
.card h3{margin:6px 0 6px;font-size:15.5px;line-height:1.35}
.card h3 a{color:inherit;text-decoration:none;border-bottom:1px solid #d0d5dd}
.card h3 a:hover{color:#1d4ed8;border-color:#1d4ed8}
.lines{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 8px}
.chip{font-size:11px;border:1px solid var(--line);background:#f9fafb;border-radius:999px;padding:1px 9px;color:#344054}
.summary{margin:0 0 7px}
.why{margin:0 0 5px;color:#475467;font-size:13px}
.act{margin:0;font-size:12.5px;color:#1d2939}
.act b{color:var(--ink)}
details.ignored{margin-top:22px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}
details.ignored summary{cursor:pointer;font-weight:600;font-size:13.5px}
table.ign{margin-top:8px;width:100%;border-collapse:collapse;font-size:12.5px}
table.ign td{padding:5px 6px;border-top:1px solid var(--line);vertical-align:top}
table.ign td.d{white-space:nowrap;color:var(--muted);width:86px}
table.ign td.s{width:56px;color:var(--muted);font-weight:600}
table.ign a{color:#344054;text-decoration:none}
table.ign a:hover{text-decoration:underline}
footer{margin-top:26px;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
footer code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;background:#eef1f4;border-radius:4px;padding:1px 5px}
@media print{body{background:#fff}.wrap{max-width:none;padding:0 10px}header.top{background:#fff;color:#111;padding:8px 0}.brand,header .meta{color:#555}.card{break-inside:avoid}}
"""

_ICU = {"High": "high", "Medium": "med", "Low": "low"}


def _esc(s) -> str:
    return html.escape(str(s if s is not None else ""))


def _fmt_date(d: str) -> str:
    try:
        return dt.date.fromisoformat(d[:10]).strftime("%-d %b %Y")
    except Exception:
        return d


def _fmt_date_win(d: str) -> str:
    try:
        return dt.date.fromisoformat(d[:10]).strftime("%d %b %Y")
    except Exception:
        return d


def _health_chip(name: str, h: dict, sb: dict) -> str:
    st = (h or {}).get("status", "?")
    cls = "ok" if st == "ok" else ("partial" if st == "partial" else "bad")
    extra = ""
    if st == "ok":
        extra = " · %d fetched · %d in window" % (sb.get("fetched", 0), sb.get("in_window", 0))
    elif h.get("error"):
        extra = " · " + str(h["error"])[:60]
    return '<span class="hchip %s"><b>%s</b> %s%s</span>' % (
        cls, _esc(name), _esc(st), _esc(extra))


def _card(r: dict) -> str:
    ic = _ICU.get(r["impact"], "low")
    lines = "".join('<span class="chip">%s</span>' % _esc(l) for l in (r.get("business_lines") or []))
    also = ""
    if r.get("also_sources"):
        also = '<span class="cat">also published by %s</span>' % _esc(", ".join(r["also_sources"]))
    act = ""
    if r.get("action"):
        act = '<p class="act"><b>Action:</b> %s</p>' % _esc(r["action"])
    return ('<article class="card %s">'
            '<div class="crow"><span class="src">%s</span><span>%s</span>'
            '<span class="cat">%s</span>%s<span class="score">score %s</span></div>'
            '<h3><a href="%s" target="_blank" rel="noopener">%s</a></h3>'
            '<div class="lines">%s</div>'
            '<p class="summary">%s</p>'
            '<p class="why"><b>Rating:</b> %s</p>%s</article>') % (
        ic, _esc(r["source"]), _esc(r["date"]), _esc(r.get("category", "")), also,
        _esc(r.get("score", "")), _esc(r["url"]), _esc(r["title"]), lines,
        _esc(r.get("summary", "")),
        _esc(r.get("impact_reason") or ""), act)


def render_html(res: dict) -> str:
    meta, st = res["meta"], res["stats"]
    items = res["items"]
    counts = st["counts"]
    health = st.get("source_health", {})
    by_src = st.get("by_source", {})

    banner = ""
    bad = [n for n, h in health.items() if (h or {}).get("status") not in ("ok", "partial")]
    par = [n for n, h in health.items() if (h or {}).get("status") == "partial"]
    if bad or par:
        bits = []
        for n in bad + par:
            h = health[n]
            msg = (h or {}).get("error") or (h or {}).get("note") or ""
            bits.append("%s: %s %s%s" % (n, (h or {}).get("status"), msg,
                                         (" — manual check: " + h["manual_check_url"]) if h.get("manual_check_url") else ""))
        banner = ('<div class="banner"><b>Source health warning — %d of %d sources need attention</b>%s</div>'
                  % (len(bad) + len(par), len(health), _esc(" | ".join(bits))))

    chips = "".join(_health_chip(n, health.get(n, {}), by_src.get(n, {})) for n in ("MPFA", "SFC", "IA", "AMCM"))
    kpis = [
        (st["unique_in_window"], "updates in window", ""),
        (counts.get("High", 0), "High · act this week", "high"),
        (counts.get("Medium", 0), "Medium · read soon", "med"),
        (counts.get("Low", 0), "Low · awareness", ""),
        (counts.get("Ignore", 0), "ignored · routine", ""),
        ("%d/%d" % (sum(1 for n in health if (health[n] or {}).get("status") in ("ok", "partial")), len(health)),
         "sources healthy", ""),
    ]
    kpi_html = "".join('<div class="kpi %s"><div class="n">%s</div><div class="l">%s</div></div>'
                       % (c, _esc(n), _esc(l)) for n, l, c in kpis)

    sections = []
    for impact, title, cls in (("High", "Act this week — High", "high"),
                               ("Medium", "Read soon — Medium", "med"),
                               ("Low", "Awareness — Low", "low")):
        rows = [r for r in items if r["impact"] == impact and not r.get("duplicate_of")]
        if not rows:
            continue
        cards = "".join(_card(r) for r in rows)
        sections.append('<h2 class="sec %s">%s <span class="n">%d</span></h2>%s'
                        % (cls, _esc(title), len(rows), cards))

    ign = [r for r in items if r["impact"] == "Ignore"]
    ign_rows = "".join(
        '<tr><td class="d">%s</td><td class="s">%s</td><td><a href="%s" target="_blank" rel="noopener">%s</a></td></tr>'
        % (_esc(r["date"]), _esc(r["source"]), _esc(r["url"]), _esc(r["title"])) for r in ign)
    ignored_html = ""
    if ign:
        ignored_html = ('<details class="ignored"><summary>Ignored — routine (%d): events, personnel, '
                        'statistics, blogs, operational notices</summary><table class="ign">%s</table></details>'
                        % (len(ign), ign_rows))

    dup_note = ""
    if st.get("duplicates"):
        dup_note = " · %d cross-source duplicate%s merged" % (st["duplicates"], "" if st["duplicates"] == 1 else "s")

    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GUM Regulatory Update Digest — %(as_of)s</title>
<style>%(css)s</style></head>
<body>
<header class="top"><div class="wrap">
  <div class="brand"><b>GUM</b> · Department of Efficiency · Regulatory Update Monitor <span>prototype v%(ver)s</span></div>
  <h1>Alert Digest</h1>
  <div class="meta">As of <b>%(as_of)s</b> · window <b>%(win_start)s → %(as_of)s</b> (%(days)s days) · generated %(gen)s</div>
</div></header>
<main class="wrap">
%(banner)s
<section class="kpis">%(kpis)s</section>
<section class="health">%(chips)s</section>
%(sections)s
%(ignored)s
<footer>
  Rules <code>%(rules)s</code> · run <code>%(run_at)s</code> · %(fetched)d items fetched from 4 regulators → %(inwin)d in window → %(uniq)d unique%(dup_note)s.
  Rules-first: every High and Medium is read by a person before any client communication; Low is optional reading.
</footer>
</main></body></html>""" % {
        "css": CSS, "as_of": _esc(_fmt_date_win(st["as_of"])), "win_start": _esc(_fmt_date_win(st["window_start"])),
        "days": st["window_days"], "gen": _esc(meta.get("run_at", "")), "banner": banner,
        "kpis": kpi_html, "chips": chips, "sections": "".join(sections), "ignored": ignored_html,
        "rules": _esc(meta.get("rules_version", "")), "run_at": _esc(meta.get("run_at", "")),
        "fetched": st.get("fetched_total", 0), "inwin": st.get("in_window_total", 0),
        "uniq": st.get("unique_in_window", 0), "dup_note": dup_note, "ver": _esc(meta.get("version", "")),
    }


CSV_COLS = ["id", "date", "source", "category", "impact", "score", "business_lines", "title", "url",
            "signals", "impact_reason", "summary", "action", "duplicate_of", "rules_version", "run_at"]


def write(result: dict, out_dir: Path) -> dict[str, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    jp = out_dir / "alerts.json"
    jp.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    paths["json"] = jp

    cp = out_dir / "alerts.csv"
    with cp.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(CSV_COLS)
        for r in result["items"]:
            w.writerow([r.get("id", ""), r.get("date", ""), r.get("source", ""), r.get("category", ""),
                        r.get("impact", ""), r.get("score", ""), "; ".join(r.get("business_lines") or []),
                        r.get("title", ""), r.get("url", ""), "; ".join(r.get("signals") or []),
                        r.get("impact_reason", ""), r.get("summary", ""), r.get("action", ""),
                        r.get("duplicate_of", "") or "", r.get("rules_version", ""), r.get("run_at", "")])
    paths["csv"] = cp

    hp = out_dir / "alerts_digest.html"
    hp.write_text(render_html(result), encoding="utf-8")
    paths["html"] = hp
    return paths
