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
--low:#344054;--low-bg:#f2f4f7;--low-line:#d0d5dd;--ok:#067647;--okbg:#ecfdf3;--bad:#b42318;--badbg:#fef3f2;
--accent:#1d4ed8}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"PingFang HK","Noto Sans SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;font-feature-settings:"tnum" 0}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
header.top{background:#0f172a;color:#fff;padding:24px 0 18px}
.brand{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#94a3b8}
.brand b{color:#fff;letter-spacing:.02em}
header h1{margin:6px 0 4px;font-size:25px;letter-spacing:-.01em}
header .meta{color:#cbd5e1;font-size:13px}
header .meta b{color:#fff;font-weight:600}
main{padding:20px 0 40px}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:0 0 14px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:11px 12px 9px}
.kpi .n{font-size:21px;font-weight:700;line-height:1.1;font-variant-numeric:tabular-nums}
.kpi .l{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-top:3px}
.kpi.high .n{color:var(--high)} .kpi.med .n{color:var(--med)} .kpi.ok .n{color:var(--ok)}
.health{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.hchip{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 11px;font-size:12px}
.hchip b{font-weight:600}
.hchip.ok{border-color:#abefc6;background:var(--okbg);color:#067647}
.hchip.partial{border-color:#fede89;background:var(--med-bg);color:#93370d}
.hchip.bad{border-color:#fecdca;background:var(--badbg);color:var(--bad)}
.banner{border:1px solid var(--high-line);background:var(--high-bg);color:#912018;border-radius:10px;padding:12px 14px;margin:0 0 16px;font-size:13px}
.banner b{display:block;margin-bottom:2px}

/* ---- filter toolbar ---- */
.filterbar{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px 12px;margin:0 0 16px}
.fb-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.fb-top .title{font-size:14px;font-weight:700;margin-right:auto}
.fb-top .title small{font-weight:400;color:var(--muted);font-size:11.5px;margin-left:6px}
.quick{display:flex;gap:6px;flex-wrap:wrap}
.qbtn{border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 12px;font-size:12px;cursor:pointer;color:var(--ink2)}
.qbtn:hover{border-color:#93c5fd;background:#f8fbff}
.qbtn.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
.fgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 16px}
.fgroup{min-width:0}
.fgroup label{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin-bottom:5px;font-weight:600}
.pills{display:flex;gap:5px;flex-wrap:wrap}
.pill{border:1px solid var(--line);background:#fff;border-radius:7px;padding:4px 9px;font-size:11.5px;cursor:pointer;color:var(--ink2);user-select:none;white-space:nowrap}
.pill:hover{border-color:#93c5fd}
.pill.on{background:#eff6ff;border-color:#60a5fa;color:#1e40af;font-weight:600}
.pill.hi.on{background:var(--high-bg);border-color:var(--high);color:var(--high)}
.pill.me.on{background:var(--med-bg);border-color:var(--med);color:var(--med)}
.pill.lo.on{background:#f2f4f7;border-color:#98a2b3;color:#344054}
.pill.ig.on{background:#eef1f4;border-color:#98a2b3;color:#475467}
.frow{display:flex;gap:8px;align-items:center}
.frow input[type=date],.frow input[type=search]{width:100%;min-width:0;border:1px solid var(--line);border-radius:7px;padding:6px 9px;font-size:12px;font-family:inherit;color:var(--ink)}
.frow input[type=search]{flex:1}
.frow span{color:var(--muted);font-size:11px}
.reset{border:1px solid var(--line);background:#fff;border-radius:7px;padding:6px 11px;font-size:11.5px;cursor:pointer;color:var(--muted)}
.reset:hover{border-color:var(--high);color:var(--high)}
.resultline{display:flex;align-items:center;gap:10px;margin:14px 0 8px;font-size:12.5px;color:var(--muted)}
.resultline b{color:var(--ink);font-variant-numeric:tabular-nums}
.resultline .sort{margin-left:auto;display:flex;align-items:center;gap:6px}
.resultline select{border:1px solid var(--line);border-radius:7px;padding:5px 8px;font-size:12px;font-family:inherit;background:#fff;color:var(--ink)}

/* ---- table ---- */
.tablewrap{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
table.digest{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}
table.digest thead th{background:#f1f5f9;color:var(--ink2);text-align:left;padding:10px 12px;font-size:11px;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:2}
table.digest td{padding:11px 12px;border-bottom:1px solid var(--line);vertical-align:top}
table.digest tbody tr:last-child td{border-bottom:none}
table.digest tbody tr:hover{background:#fafbfc}
td.c-date{white-space:nowrap;color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums}
td.c-score{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;font-size:12px}
.src{display:inline-block;background:#111827;color:#fff;border-radius:4px;padding:1px 6px;font-size:10px;font-weight:600;letter-spacing:.03em;margin-bottom:5px}
.ttl{font-size:14px;line-height:1.4;margin:0 0 5px;font-weight:600;letter-spacing:-.005em}
.ttl a{color:var(--ink);text-decoration:none;border-bottom:1px solid #d0d5dd}
.ttl a:hover{color:var(--accent);border-color:var(--accent)}
.gloss{font-size:11.5px;color:#475467;font-style:italic;margin:0 0 5px;line-height:1.45}
.summary{margin:0 0 5px;color:#2f3a46;font-size:12.5px;line-height:1.5}
.why{margin:0 0 4px;color:#6b7280;font-size:11.5px;line-height:1.45}
.why .lbl{font-weight:600;color:#475467}
.act{margin:0 0 4px;font-size:11.5px;color:#1d2939;line-height:1.45}
.act .lbl{font-weight:600;color:var(--ink)}
.lines{display:flex;gap:4px;flex-wrap:wrap}
.chip{font-size:10.5px;border:1px solid var(--line);background:#f9fafb;border-radius:999px;padding:1px 8px;color:#344054;white-space:nowrap}
.chip.none{color:#98a2b3;background:transparent;border-style:dashed}
.badge{display:inline-block;color:#fff;border-radius:5px;padding:2px 9px;font-size:11px;font-weight:700;white-space:nowrap;letter-spacing:.01em}
.badge.High{background:var(--high)} .badge.Medium{background:var(--med)} .badge.Low{background:#475467} .badge.Ignore{background:#98a2b3}
.also{font-size:10.5px;color:var(--muted);margin-top:5px}
.empty{padding:40px;text-align:center;color:var(--muted)}
.audit{font-size:10.5px;color:#98a2b3;margin-top:6px;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:-.01em}
footer{margin-top:22px;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
footer code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;background:#eef1f4;border-radius:4px;padding:1px 5px}
@media(max-width:900px){
  .kpis{grid-template-columns:repeat(3,1fr)}
  .fgrid{grid-template-columns:repeat(2,1fr)}
  table.digest{min-width:820px}
  .tablewrap{overflow-x:auto}
}
@media print{
  body{background:#fff}
  .wrap{max-width:none;padding:0 8px}
  header.top{background:#fff;color:#111;padding:8px 0}
  .brand,header .meta{color:#555}
  .filterbar{display:none}
  .tablewrap{border:none}
  table.digest{font-size:10px;table-layout:auto}
  table.digest thead th{position:static}
  table.digest tr{break-inside:avoid}
}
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


def _row(r: dict) -> str:
    """One table row. Filter dimensions live in data-* attributes."""
    lines = r.get("business_lines") or []
    line_chips = "".join('<span class="chip">%s</span>' % _esc(l) for l in lines)
    if not line_chips:
        line_chips = '<span class="chip none">—</span>'
    line_key = "|".join(lines)
    gloss = ""
    if r.get("gloss"):
        gloss = '<p class="gloss">EN gloss (no official English title): %s</p>' % _esc(r["gloss"])
    also = ""
    if r.get("also_sources"):
        also = '<div class="also">also published by %s</div>' % _esc(", ".join(r["also_sources"]))
    act = ""
    if r.get("action"):
        act = '<p class="act"><span class="lbl">Action:</span> %s</p>' % _esc(r["action"])
    summary = ""
    if r.get("summary"):
        summary = '<p class="summary">%s</p>' % _esc(r["summary"])
    reason = ""
    if r.get("impact_reason"):
        reason = '<p class="why"><span class="lbl">%s</span></p>' % _esc(r["impact_reason"])
    audit = " · ".join(x for x in (
        "rules %s" % r.get("rules_version", "") if r.get("rules_version") else "",
        "run %s" % r.get("run_at", "") if r.get("run_at") else "",
        "score %s" % r.get("score", "") if r.get("score", "") != "" else "",
    ) if x)
    return ('<tr data-impact="%s" data-lines="%s" data-source="%s" data-date="%s" '
            'data-search="%s">'
            '<td class="c-date">%s</td>'
            '<td><span class="src">%s</span>'
            '<p class="ttl"><a href="%s" target="_blank" rel="noopener">%s</a></p>%s'
            '%s%s%s'
            '<p class="audit">%s</p></td>'
            '<td class="c-line"><div class="lines">%s</div>%s</td>'
            '<td class="c-imp"><span class="badge %s">%s</span></td>'
            '<td class="c-score">%s</td></tr>') % (
        _esc(r["impact"]), _esc(line_key), _esc(r["source"]), _esc(r["date"]),
        _esc(" ".join(str(x) for x in (r.get("title", ""), r.get("summary", ""),
                                       r.get("impact_reason", ""), r.get("gloss") or "",
                                       line_key)).lower()),
        _esc(r["date"]), _esc(r["source"]), _esc(r["url"]), _esc(r["title"]), gloss,
        summary, reason, act,
        _esc(audit), line_chips, also,
        _esc(r["impact"]), _esc(r["impact"]), _esc(r.get("score", "")))


FILTER_JS = """
(function(){
  var rows=[].slice.call(document.querySelectorAll('#digestBody tr'));
  var bar=document.getElementById('filterbar');
  function val(name){return (bar.querySelector('[data-filter="'+name+'"]')||{}).value||''}
  function active(name){
    return [].slice.call(bar.querySelectorAll('[data-filter="'+name+'"].on'))
             .map(function(b){return b.dataset.value||''});
  }
  function apply(){
    var imp=active('impact'), lines=active('line'), src=active('source');
    var from=val('from'), to=val('to'), q=val('q').trim().toLowerCase();
    var quick=bar.querySelector('.qbtn.on');
    var quickMode=quick?quick.dataset.mode:'all';
    var shown=0;
    rows.forEach(function(tr){
      var d=tr.dataset;
      var ok=true;
      if(imp.length && imp.indexOf(d.impact)<0) ok=false;
      if(ok && lines.length){
        var rl=(d.lines||'').split('|');
        if(!lines.some(function(l){return rl.indexOf(l)>=0})) ok=false;
      }
      if(ok && src.length && src.indexOf(d.source)<0) ok=false;
      if(ok && from && d.date<from) ok=false;
      if(ok && to && d.date>to) ok=false;
      if(ok && q && (d.search||'').indexOf(q)<0) ok=false;
      if(ok && quickMode==='actionable' && !(d.impact==='High'||d.impact==='Medium')) ok=false;
      if(ok && quickMode==='relevant' && d.impact==='Ignore') ok=false;
      tr.style.display=ok?'':'none';
      if(ok) shown++;
    });
    document.getElementById('shownCount').textContent=shown;
    document.getElementById('emptyState').style.display=shown?'none':'block';
  }
  bar.addEventListener('click',function(e){
    var t=e.target.closest('[data-filter],.qbtn,.reset');
    if(!t) return;
    if(t.classList.contains('reset')){
      bar.querySelectorAll('.pill,.qbtn').forEach(function(b){b.classList.remove('on')});
      bar.querySelector('.qbtn[data-mode="all"]').classList.add('on');
      bar.querySelectorAll('input').forEach(function(i){i.value=''});
      apply(); return;
    }
    if(t.classList.contains('qbtn')){
      bar.querySelectorAll('.qbtn').forEach(function(b){b.classList.remove('on')});
      t.classList.add('on'); apply(); return;
    }
    if(t.dataset.filter){
      t.classList.toggle('on'); apply(); return;
    }
  });
  bar.addEventListener('input',function(e){
    if(e.target.matches('input')) apply();
  });
  document.getElementById('sortBy').addEventListener('change',function(){
    var mode=this.value, body=document.getElementById('digestBody');
    var arr=rows.slice();
    arr.sort(function(a,b){
      if(mode==='date') return (b.dataset.date||'').localeCompare(a.dataset.date||'');
      if(mode==='score') return (parseInt(b.querySelector('.c-score').textContent)||0)-(parseInt(a.querySelector('.c-score').textContent)||0);
      var order={High:0,Medium:1,Low:2,Ignore:3};
      var d=(order[a.dataset.impact]-order[b.dataset.impact]);
      return d|| (b.dataset.date||'').localeCompare(a.dataset.date||'');
    });
    arr.forEach(function(tr){body.appendChild(tr)});
    apply();
  });
  apply();
})();
"""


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

    # Table view: unique items only (exclude the cross-source duplicate), impact order.
    order = {"High": 0, "Medium": 1, "Low": 2, "Ignore": 3}
    uniq_rows = [r for r in items if not r.get("duplicate_of")]
    uniq_rows.sort(key=lambda r: (order.get(r["impact"], 9), r["date"]), reverse=False)
    body_rows = "".join(_row(r) for r in uniq_rows)

    # Filter option sets derived from the data, so the toolbar stays in sync.
    all_lines = sorted({l for r in uniq_rows for l in (r.get("business_lines") or [])})
    all_src = sorted({r["source"] for r in uniq_rows})
    line_pills = "".join('<button type="button" class="pill" data-filter="line" data-value="%s">%s</button>'
                         % (_esc(l), _esc(l)) for l in all_lines)
    src_pills = "".join('<button type="button" class="pill" data-filter="source" data-value="%s">%s</button>'
                        % (_esc(s), _esc(s)) for s in all_src)
    impact_pills = "".join(
        '<button type="button" class="pill %s" data-filter="impact" data-value="%s">%s</button>'
        % (cls, _esc(name), _esc(name))
        for name, cls in (("High", "hi"), ("Medium", "me"), ("Low", "lo"), ("Ignore", "ig")))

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

<section class="filterbar" id="filterbar">
  <div class="fb-top">
    <div class="title">Filter updates <small>combine any filters · click a pill again to clear</small></div>
    <div class="quick">
      <button type="button" class="qbtn on" data-mode="all">All %(uniq)d</button>
      <button type="button" class="qbtn" data-mode="actionable">Actionable (H+M) %(actn)d</button>
      <button type="button" class="qbtn" data-mode="relevant">Relevant %(reln)d</button>
      <button class="reset" type="button">Reset</button>
    </div>
  </div>
  <div class="fgrid">
    <div class="fgroup"><label>Impact</label><div class="pills">%(impact_pills)s</div></div>
    <div class="fgroup"><label>Business line</label><div class="pills">%(line_pills)s</div></div>
    <div class="fgroup"><label>Source</label><div class="pills">%(src_pills)s</div></div>
    <div class="fgroup">
      <label>Date range · Keyword</label>
      <div class="frow"><input type="date" data-filter="from" aria-label="from date"><span>→</span><input type="date" data-filter="to" aria-label="to date"></div>
      <div class="frow" style="margin-top:6px"><input type="search" data-filter="q" placeholder="Search title / summary / reason…" aria-label="keyword"></div>
    </div>
  </div>
</section>

<div class="resultline">
  <span>Showing <b id="shownCount">%(uniq)d</b> of %(uniq)d updates</span>
  <span class="sort"><label for="sortBy">Sort</label>
    <select id="sortBy">
      <option value="impact">Impact (High → Ignore)</option>
      <option value="date">Date (newest first)</option>
      <option value="score">Score (highest first)</option>
    </select>
  </span>
</div>

<div class="tablewrap">
  <table class="digest">
    <colgroup><col style="width:96px"><col><col style="width:150px"><col style="width:90px"><col style="width:56px"></colgroup>
    <thead><tr><th>Date</th><th>Update · summary · impact reason</th><th>Business line</th><th>Impact</th><th style="text-align:right">Score</th></tr></thead>
    <tbody id="digestBody">%(body)s</tbody>
  </table>
  <div class="empty" id="emptyState" style="display:none">No updates match the current filters. Try clearing a filter.</div>
</div>

<footer>
  Rules <code>%(rules)s</code> · run <code>%(run_at)s</code> · %(fetched)d items fetched from 4 regulators → %(inwin)d in window → %(uniq)d unique%(dup_note)s.
  Rules-first: every High and Medium is read by a person before any client communication; Low is optional reading.
  Filters run entirely in this file — no network, no dependency.
</footer>
</main>
<script>%(js)s</script></body></html>""" % {
        "css": CSS, "js": FILTER_JS,
        "as_of": _esc(_fmt_date_win(st["as_of"])), "win_start": _esc(_fmt_date_win(st["window_start"])),
        "days": st["window_days"], "gen": _esc(meta.get("run_at", "")), "banner": banner,
        "kpis": kpi_html, "chips": chips, "body": body_rows,
        "impact_pills": impact_pills, "line_pills": line_pills, "src_pills": src_pills,
        "uniq": st.get("unique_in_window", 0),
        "actn": counts.get("High", 0) + counts.get("Medium", 0),
        "reln": st.get("relevant", 0),
        "rules": _esc(meta.get("rules_version", "")), "run_at": _esc(meta.get("run_at", "")),
        "fetched": st.get("fetched_total", 0), "inwin": st.get("in_window_total", 0),
        "dup_note": dup_note, "ver": _esc(meta.get("version", "")),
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
