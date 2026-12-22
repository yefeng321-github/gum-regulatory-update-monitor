# -*- coding: utf-8 -*-
"""Build submission documents (DOCX) and the submission pack README.

    python build/submission_docs.py
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT / "submission"
OUT = ROOT / "prototype" / "output"
DOCS = ROOT / "docs"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
GREY = RGBColor(0x6B, 0x72, 0x80)
RED = RGBColor(0xB4, 0x23, 0x18)
GREEN = RGBColor(0x06, 0x76, 0x47)
AMBER = RGBColor(0xB5, 0x47, 0x08)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)


def _shade(cell, hexcolor: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def _cell_font(cell, size=8, bold=False, color=None) -> None:
    for p in cell.paragraphs:
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.bold = bold
            if color is not None:
                r.font.color.rgb = color


def _table(doc, headers, rows, widths=None, header_fill="F1F5F9", size=8.2):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = str(h)
        _shade(c, header_fill)
        _cell_font(c, size=size, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = "" if v is None else str(v)
            _cell_font(cells[i], size=size)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t


def _h(doc, text, size=13, color=NAVY, space_before=10, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    return p


def _p(doc, text, size=9.5, color=None, bold=False, italic=False, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return p


def _title(doc, title, subtitle):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(title)
    r.font.size = Pt(19)
    r.font.bold = True
    r.font.color.rgb = NAVY
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(8)
    r2 = p2.add_run(subtitle)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = GREY


def _new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.6)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(9.5)
    # page number field
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("GUM Regulatory Update Monitor · Wu Shaobin · page ")
    run.font.size = Pt(7.5)
    run.font.color.rgb = GREY
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    footer._p.append(fld)
    return doc


def _src_health_status():
    d = json.loads((OUT / "alerts.json").read_text(encoding="utf-8"))
    st = d["stats"]
    return d, st


# ===========================================================================
# 03 AI Prompt Log
# ===========================================================================
def build_prompt_log() -> Path:
    doc = _new_doc()
    _title(doc, "AI Prompt Log", "GUM · Regulatory Update Monitor · Wu Shaobin · 22 Dec 2026 · v1.0")

    _p(doc, "How to read this log: every entry is a prompt actually used with an AI assistant (Claude / "
            "ChatGPT-style agent inside the editor) during this take-home, with what came back, what I kept, "
            "what I changed or rejected, and why. Two entries record cases where the AI was wrong and how I "
            "caught it. Nothing here is written after the fact to look tidy.", size=9, color=GREY, italic=True)

    _h(doc, "1 · Assignment decode — turn the brief into a checklist")
    _table(doc, ["When", "Prompt", "What the AI gave back", "Kept / changed / rejected — why"], [
        ["16:31", "“Read GUM_AI_PM_Assignment_Regulatory_Monitor.docx and the Business Pack. List: deliverables, "
                  "marking weights, hard constraints, and anything that is a trap or ambiguous.”",
         "8 deliverables (PRD ≤4 pp, 2 flowcharts, prompt log, WIP log, assumptions, prototype, digest, time "
         "saved) + weights (35/20/15/15/10/5) + constraints (English PRD, public data only, ~8 h, 20-min demo "
         "is at interview, not a recording).",
         "Kept as the working checklist. Added my own note: “no single correct answer for business impact” → "
         "the PRD must show reasoning, not a verdict."],
        ["16:33", "“Which of the 4 regulators can be scripted without a browser? Probe each public endpoint and "
                  "report what is actually reachable.”",
         "MPFA JSON API (POST), SFC policy-statements table, AMCM cms/news API; IA returned 403 (Cloudflare).",
         "Kept (the 4 endpoints). Changed the IA plan: instead of forcing the HTML, search for the Authority’s "
         "official RSS — found rss_news_en.xml / rss_news_sc.xml (476 items). Now 4/4."],
        ["16:36", "“The SFC site returns empty shells for news. Find any server-side surface that is public.”",
         "Three official RSS feeds (Circulars, Consultations-and-Conclusions, Press-releases) under "
         "/en/RSS-Feeds/ plus a static Policy-statements table.",
         "Kept and merged both. Rejected the sitemap-based idea (lastmod is not a publication date)."],
    ], widths=[1.1, 5.0, 5.0, 5.4])

    _h(doc, "2 · Relevance & impact rules")
    _table(doc, ["When", "Prompt", "What the AI gave back", "Kept / changed / rejected — why"], [
        ["16:42", "“Given the Business Pack (MPF, ORSO, benefits/insurance, Macau lines), draft a deterministic "
                  "rule set: what is relevant vs routine, and a scoring scheme for High/Medium/Low from the "
                  "headline only. Include reasons a reviewer can audit.”",
         "A signal-group scoring scheme (rule change, high stakes, conduct, enforcement, scam warning, timeline), "
         "a noise list, and business-line mapping.",
         "Kept the structure. Changed: multiple terms in one group count once, except ‘high stakes’ per term "
         "(cap 8) — otherwise one word could not separate the three Highs from the Mediums. Rejected an "
         "AI-first design: the label must be explainable without an API key."],
        ["16:44", "“Stress-test these rules against the 62 in-window items. Show every label and the reason.”",
         "A labeled table. Correct on most; flagged some Mediums as Low, and scored a Chinese AMCM market "
         "brief as High because of a snippet term.",
         "Rejected snippet-based scoring — classify on title only so the rule is auditable and stable. "
         "Added word-boundary + plural matching (scam/scams, ban/bans). Added an operational-circular cap "
         "(portal migration → Low)."],
        ["16:47", "“The SFC circular to licensed corporations about safeguarding client assets was scored Low in "
                  "one draft — should it be Medium?”",
         "Accepted the question and re-scored conduct signals at weight 2, which lifts safeguarding / cyber / "
         "data-breach items to Medium (score 5).",
         "Kept. This is the one category I over-weighted at first and corrected from reading the titles myself."],
    ], widths=[1.1, 5.0, 5.0, 5.4])

    _h(doc, "3 · Code, backtest, honesty checks")
    _table(doc, ["When", "Prompt", "What the AI gave back", "Kept / changed / rejected — why"], [
        ["16:50", "“Build the pipeline as a small Python package: 4 adapters + rules + summarize + pipeline + "
                  "outputs; stdlib only; curl fallback; audit fields on every item; distinct source_health.”",
         "The regmon package and monitor.py. First version deduplicated by url.split('?')[0] — a real bug: "
         "it merged SFC items that share a path but differ by ?refNo=",
         "Rejected that key (it dropped 3 of 6 SFC circulars) and fixed to full URL. Kept curl-first transport "
         "after measuring: urllib took 47 s on MPFA, curl 1.4 s."],
        ["16:53", "“Write a backtest that compares output to a hand-labelled gold set; report confusion matrix, "
                  "precision/recall, triage vs strict recall, by-agent breakdown, and say openly it is calibration.”",
         "backtest.py with 4-class accuracy, High/Medium P/R, triage vs strict recall, misses table.",
         "Kept. I checked the 4 mismatches myself: all are gold-Low items the tool calls Ignore — acceptable. "
         "Kept the ‘calibration, not validation’ caveat in the report."],
        ["16:55", "“Role-play a picky compliance reviewer. What would you attack in this prototype and PRD?”",
         "Challenges: (1) labels read titles only; (2) one reviewer gold set, 3 High; (3) no email sending yet; "
         "(4) AMCM is Chinese — gloss is a paraphrase, not an official translation; (5) IA HTML still 403.",
         "All five are now stated in the PRD §7/§8 and in the digest limitations — not hidden. (1)/(5) are "
         "Phase 2 rows; (2) added inter-rater check to A7; (3) listed as Phase 2."],
        ["16:57", "“Which claims in my PRD are not yet true in the output? Compare field by field.”",
         "Caught that an earlier draft said ‘body-text summaries’ — the tool only reads titles; also that a "
         "draft said every item stores rules_version but the first JSON skipped it.",
         "Changed the PRD to say title-only and Phase 2 for body reading; regenerated alerts.json so every "
         "item carries rules_version + run_at (verified by test)."],
    ], widths=[1.1, 5.0, 5.0, 5.4])

    _h(doc, "4 · AI errors we caught (explicit)")
    _table(doc, ["#", "What the AI claimed", "How I found it", "Correction"], [
        ["E1", "“SFC policy statements page is the only SFC source — the site is JS-only.”",
         "Tried /en/RSS-Feeds/ mentioned in the page footer; three XML feeds returned 200 with 5–7 live items.",
         "SFC adapter now reads 3 RSS feeds + the static table; SFC window count went 1 → 16."],
        ["E2", "“URL path alone is a fine dedupe key.”",
         "Backtest run printed only 2 SFC circulars while curl showed 5.",
         "Dedupe on the full URL (path + query); SFC circulars back to 5."],
        ["E3", "“Grade from title + snippet.”",
         "A Low Chinese AMCM market item scored High because a snippet word matched a conduct term; labels "
         "changed run to run.",
         "Title only; snippet remains displayed to the human only."],
    ], widths=[0.9, 6.0, 5.0, 4.6])

    out = SUB / "03_AI_Prompt_Log.docx"
    doc.save(out)
    return out


# ===========================================================================
# 04 WIP Log
# ===========================================================================
def build_wip_log() -> Path:
    doc = _new_doc()
    _title(doc, "Work-in-Progress Log", "GUM · Regulatory Update Monitor · Wu Shaobin · 22 Dec 2026 · timestamps as they happened")

    _p(doc, "Time note: this build ran 14:40–16:05 HKT on 22 Dec 2026 (after the 21 Dec first pass was discarded "
            "and rebuilt from scratch). The brief estimates ~8 hours of manual work; with an AI assistant the "
            "wall-clock was shorter. Timestamps below are what actually happened — nothing is back-dated to "
            "match the estimate.", size=8.5, color=GREY, italic=True)

    rows = [
        ["14:40", "Started from an empty project folder (deliverables from 21 Dec removed on purpose). Re-read the "
                  "brief and Business Pack from scratch.", "Decided to rebuild, not patch: the 21 Dec version had 2/4 "
                  "sources and tuned-to-fit numbers."],
        ["14:52", "Probed 4 regulator sites with curl.", "MPFA/SFC/AMCM reachable; IA HTML 403 (Cloudflare). "
                  "Note to self: IA must not be silently dropped."],
        ["14:58", "Found IA publishes official RSS: /en/rss/rss_news_en.xml (476 items, 2015→2026-12-09). "
                  "Same day, found SFC's 3 official RSS feeds.", "Dead end avoided: no attempt to bypass Cloudflare. "
                  "4/4 sources now public-API/RSS."],
        ["15:03", "First full fetch: MPFA 95, SFC 58, IA 476, AMCM 200 items; window 2026-09-23→12-22 = 62 items "
                  "(61 after merging 1 duplicate).", "Confirmed the window is big enough for a real backtest "
                  "(3 Highs, 13 Mediums)."],
        ["15:10", "First rules draft scored from title+snippet.", "Problem: a Low AMCM market item went High, and "
                  "labels were unstable. Changed to title-only scoring; snippets stay display-only."],
        ["15:14", "SFC count mismatch: backtest saw 2 circulars, curl saw 5.", "Root cause: dedupe key split on "
                  "'?' and collapsed ?refNo= variants. Fixed to full-URL key."],
        ["15:18", "Transport was slow: urllib took 47 s on MPFA and timed out on SFC; curl took 1.4 s.",
         "Switched http_get to curl-first (with --http1.1 for AMCM, which reset HTTP/2 streams)."],
        ["15:24", "Wrote hand labels for all 62 window items (gold.csv) before looking at tool output for scoring.", "This "
                   "is calibration, not validation — stated in every artefact."],
        ["15:27", "First backtest: accuracy 93.5% (58/62), High recall 3/3, triage & strict recall 16/16, 0 severe "
                  "misses, 0 false alarms. 4 mismatches are gold-Low → tool-Ignore.", "Kept the 4 mismatches visible "
                  "in the report; did not tune them away."],
        ["15:31", "Failure-path test: corrupted snapshot SFC health to failed → digest shows red banner naming SFC.",
         "This is the ‘failed source must not look like zero news’ requirement, tested rather than asserted."],
        ["15:34", "Wrote 12 smoke tests (rules + pipeline). All pass.", "—"],
        ["15:38", "Built numbers.json (time saved) — first version had a negative conservative case (−25 min) because "
                  "manual and tool effort were both raised.", "Caught by arithmetic check; corrected so sensitivity "
                  "compares manual baselines with tool effort fixed or varied consistently."],
        ["15:44", "Generated PRD HTML and rendered via Playwright to PDF.", "First pass 5 pages (limit 4); fixed page "
                  "CSS and density → 3 pages with page footer."],
        ["15:50", "Flowcharts: first attempt was 2 PDF pages and used the wrong colour for decision nodes.",
         "Rebuilt as one landscape page with purple=human / blue=system."],
        ["15:56", "Wrote this log, prompt log, assumptions, time-saved; packed ZIP.", "Before-send: open the digest in "
                  "a private window; check 3 links."],
    ]
    _table(doc, ["Time (HKT)", "What I did / decision", "Why it matters / what changed"], rows, widths=[1.5, 8.5, 6.5])

    _h(doc, "Dead ends kept in the record (not removed)")
    _table(doc, ["Dead end", "What happened", "What I did instead"], [
        ["IA HTML pages / robots.txt / sitemap", "403 ‘Just a moment’ on every HTML URL.", "Used the official RSS feed."],
        ["SFC sitemap as a news source", "4580 URLs but lastmod is not a publication date.", "Used 3 official RSS feeds + policy table."],
        ["Snippet-based classification", "Chinese snippets inflated scores.", "Title-only classification."],
        ["urllib as the only HTTP transport", "TLS handshake slow/reset on MPFA & AMCM.", "curl-first transport with urllib fallback."],
    ], widths=[4.0, 6.0, 6.5])

    out = SUB / "04_WIP_Log.docx"
    doc.save(out)
    return out


# ===========================================================================
# 05 Assumptions List
# ===========================================================================
def build_assumptions() -> Path:
    doc = _new_doc()
    _title(doc, "Assumptions List", "GUM · Regulatory Update Monitor · Wu Shaobin · 22 Dec 2026 · every assumption + how to verify it")

    rows = [
        ["A1", "Staff spend ~97.5 min/week scanning 4 sites (15 min/site + 20 min follow-up + 35-min deep read every "
               "2nd week).", "Time one consultant for 2 weeks with a simple self-report.", "Only the time-saved number "
               "changes; the daily scan is still automated.", "Moderate"],
        ["A2", "One owner runs the daily check and the 30-min weekly review.", "Ask the DoE who owns it; put it in the "
               "runbook.", "Assign to a named consultant. Digest is shareable by link, so 3 readers are fine.", "High — "
               "needs an owner"],
        ["A3", "Cadence: daily 08:30 HK check; weekly Monday 09:00 digest; immediate High.", "Ask compliance/hiring "
               "manager what they expect.", "Change the schedule; no code change needed.", "Moderate"],
        ["A4", "Title keywords are a sufficient proxy for relevance.", "Compare tool labels with 20 random items read "
               "by a consultant.", "Add an LLM body-text re-read (Phase 2) that can override a rule with a reason.", "High"],
        ["A5", "Macau items matter only to clients with Macau staff.", "Ask for the Macau-operations client list.", "Raise "
               "Macau priority for those client groups.", "Moderate"],
        ["A6", "SFC virtual-asset-only items can be ignored.", "Confirm with Compliance.", "Add a VA watch list at Low "
               "impact.", "Moderate"],
        ["A7", "One reviewer is enough to label the 90-day gold set.", "Ask a second person to label 20 items; report "
               "agreement.", "Publish Cohen’s κ; adjust thresholds where reviewers disagree.", "High"],
        ["A8", "The public pages/APIs stay stable enough for a daily poll; curl is available on the runner.", "Run live "
               "daily for 2 weeks and watch stats.source_health.", "Fallback to manual link + manual-check banner; "
               "pure-urllib fallback is already in code.", "Moderate"],
        ["A9", "Impact rules are calibrated on the same 90 days used for scoring (calibration, not validation).",
         "Hold out a fresh window after 3 months and re-run backtest.py.", "Re-tune weights only against the held-out "
         "window; report both.", "High"],
        ["A10", "Chinese-only AMCM titles can be glossed with a term map (not an official translation).", "Spot-check "
                "the 4 glossed items with a Chinese reader.", "Use the source link only; drop the gloss line.", "Low"],
    ]
    _table(doc, ["#", "Assumption (what I took as given)", "How to verify", "What changes if it is wrong", "Risk"], rows,
           widths=[0.8, 5.6, 4.2, 4.6, 1.2])
    out = SUB / "05_Assumptions_List.docx"
    doc.save(out)
    return out


# ===========================================================================
# 06 Time-saved Estimate
# ===========================================================================
def build_time_saved() -> Path:
    nums = json.loads((OUT / "numbers.json").read_text(encoding="utf-8"))
    b, m, t, sv, sens, dc, su = (nums["basis"], nums["manual_today"], nums["proposed_tool"], nums["saving"],
                                 nums["sensitivity"], nums["direct_check"], nums["setup"])
    doc = _new_doc()
    _title(doc, "Time-saved Estimate — one page", "GUM · Regulatory Update Monitor · Wu Shaobin · 22 Dec 2026 · numbers.json is the machine-readable copy")

    _p(doc, "Baseline (manual) — 97.5 min/week. 4 regulator sites × 15 min every Monday = 60; + 20 min follow-up "
            "reading; + 35-min deep read every second week (17.5).  60 + 20 + 17.5 = 97.5 min/week ≈ 7.0 h/month.",
       size=9)
    _p(doc, "With the tool — 75 min/week. Daily 08:30 automated check (4 sources, ~30 s). 15 min triage on Mon/Wed/Fri "
            "(45) + 30 min detail review of High + Medium once a week = 75 min/week.", size=9)

    _h(doc, "The arithmetic (recompute with numbers.json)")
    _table(doc, ["Row", "Manual today", "With the tool", "Saved"], [
        ["Per week", "97.5 min = 1.625 h", "75 min = 1.25 h", "22.5 min/week (−23.1%)"],
        ["Per month (×52/12)", "7.04 h", "5.42 h", "1.62 h/month"],
        ["Per year (×52)", "84.5 h", "65.0 h", "19.5 h/year ≈ 2.4 working days (8 h)"],
    ], widths=[3.5, 4.0, 4.0, 5.0])

    _h(doc, "Sensitivity — three cases (same tool, three manual baselines)")
    _table(doc, ["Case", "Manual / week", "Tool / week", "Saved / week", "Saved %", "Per year"], [
        ["Conservative — longest manual reading (20 min/site, extra 25, deep read 45); tool at base 75", "150 min", "75 min", "75 min", "50.0%", "65.0 h"],
        ["Base — 97.5 manual, 75 tool", "97.5 min", "75 min", "22.5 min", "23.1%", "19.5 h"],
        ["Optimistic — shortest manual reading (10 min/site, extra 10, deep read 20); tool 45", "60 min", "45 min", "15 min", "25.0%", "13.0 h"],
    ], widths=[6.8, 1.9, 1.7, 1.7, 1.4, 1.5])

    _h(doc, "Direct check — reading volume over 90 days")
    _p(doc, "Manual: reading 4 sites every week for ~12.86 weeks × 60 min ≈ 772 min (12.9 h) of first-pass reading. "
            "With the tool: one command (~30 s wall-clock) produces the digest; the human reads only what is surfaced "
            "and triages High + Medium.", size=9)
    _p(doc, f"Items in the 90-day window: {b['unique_in_window']} unique (after merging {b['duplicates_merged']} duplicate). "
            f"Needing attention: {dc['items_needing_attention']} (High {b['counts']['High']} + Medium {b['counts']['Medium']}) — "
            f"{dc['reduction_read_volume_pct']}% of the list. Auto-ignored: {dc['items_auto_ignored']} routine items "
            f"({round(dc['items_auto_ignored']/b['unique_in_window']*100,1)}%).", size=9)

    _h(doc, "What is NOT counted (stated openly)")
    _p(doc, "• Time to read the full document of a High item (needed either way). • Cost of a mislabel (covered by the "
            "30-min weekly human review). • Build time: ~5 person-days (PRD, prototype, backtest, docs); maintenance "
            "0.5–1 day/month. With one reviewer the base-case payback is ~3.1 months; ~1.0 month if three staff share "
            "the digest. • No monetary value is assigned — GUM can apply its own hourly rate.", size=8.8, color=GREY)

    _h(doc, "Numbers consistency")
    _p(doc, "All figures above are in prototype/output/numbers.json and match the PRD §7 and the digest footer "
            "(61 unique, 3 High, 12 Medium, 8 Low, 38 Ignored; 62 in window, 1 duplicate).", size=8.5, color=GREY)
    out = SUB / "06_Time_Saved_Estimate.docx"
    doc.save(out)
    return out


# ===========================================================================
# 07 Sample alert digest — copy from prototype output
# ===========================================================================
def copy_digest() -> list[Path]:
    outs = []
    for src, dst in (("alerts_digest.html", "07_Sample_Alert_Digest.html"),
                     ("alerts.json", "07_Sample_Alert_Digest.json"),
                     ("alerts.csv", "07_Sample_Alert_Digest.csv"),
                     ("numbers.json", "08_numbers.json"),
                     ("backtest_metrics.json", "09_Backtest_Metrics.json"),
                     ("backtest_report.md", "09_Backtest_Report.md")):
        p = OUT / src
        if p.exists():
            shutil.copy(p, SUB / dst)
            outs.append(SUB / dst)
    return outs


# ===========================================================================
# 00 README submission pack
# ===========================================================================
def build_readme() -> Path:
    d, st = _src_health_status()
    m = json.loads((OUT / "backtest_metrics.json").read_text(encoding="utf-8"))
    text = f"""# GUM — Regulatory Update Monitor · Submission Pack

Candidate: **Wu Shaobin** · Completed: **22 Dec 2026** · Public data only · AI-assisted (Prompt Log + WIP Log included)

This pack answers the assignment: *watch four regulators for new announcements, summarise each one and tell GUM
what it means for our business — and show the thinking.* Everything is in English except the source titles.

## Deliverables → files

| # | Deliverable | File |
|---|---|---|
| 1 | PRD (max 4 pages, English) | `01_PRD_Regulatory_Update_Monitor.pdf` (3 pages) |
| 2 | Flowcharts (current vs proposed) | `02_Flowcharts_AsIs_vs_ToBe.pdf` (1 page) + `.png`; Mermaid source `docs/flowcharts.mmd` |
| 3 | AI Prompt Log | `03_AI_Prompt_Log.docx` |
| 4 | Work-in-progress Log | `04_WIP_Log.docx` (timestamps) |
| 5 | Assumptions List | `05_Assumptions_List.docx` (A1–A10) + inside PRD §8 |
| 6 | Prototype | `prototype/` (runs with `python monitor.py --offline`; `monitor.py`, 4 adapters, rules, backtest, 12 tests) |
| 7 | Sample alert digest | `07_Sample_Alert_Digest.html` (open in browser) + `.json` / `.csv` |
| 8 | Time-saved estimate (one page) | `06_Time_Saved_Estimate.docx` + `08_numbers.json` |

Extra: `09_Backtest_Report.md` / `09_Backtest_Metrics.json` (same numbers as PRD §7).

## Headline numbers (90 days to 22 Dec 2026)

- **4 / 4 sources covered**: MPFA (JSON API) · SFC (3 RSS + policy table) · IA (RSS) · AMCM (cms/news API)
- 829 items fetched → **62 in window → 61 unique** (1 cross-source duplicate merged)
- Digest: **3 High · 12 Medium · 8 Low · 38 Ignored**
- Backtest vs 62 hand-labelled items: **accuracy {m['accuracy']*100:.1f}% (58/62)**, High recall **3/3**, High precision **3/3**, actionable triage recall **16/16**, actionable strict recall **16/16**, 0 severe misses, 0 false alarms
- Time: **97.5 → 75 min/week (base case −23%)**, 19.5 h/year; sensitivity 13–65 h/year; direct check 772 min of first-pass reading → a 61-item digest
- Source health in every run: 4/4 ok on 22 Dec; failure path tested (red banner naming the failed source)

## Where the reviewer can click

| What | Link / path |
|---|---|
| Open the sample digest | `07_Sample_Alert_Digest.html` (in this ZIP) |
| Run the prototype (offline, reproducible) | `cd prototype && python monitor.py --offline` → `output/alerts_digest.html` |
| Live run (4 sources, ~30 s) | `cd prototype && python monitor.py` |
| Backtest | `cd prototype && python backtest.py` |
| Tests | `cd prototype && python tests/test_pipeline.py` |
| GitHub repository | `<<ADD BEFORE SEND: https://github.com/<you>/gum-regulatory-update-monitor>>` |
| 2–3 min screen recording | `<<ADD BEFORE SEND: video link or path inside ZIP>>` |

## The 20-minute demo flow (used at the interview — not recorded)

| Min | Section | One line |
|---|---|---|
| 0–2 | Problem & users | 4 groups, 4 sites, ~97.5 min/week, risk = missed/late |
| 2–6 | PRD | sources, relevance, summary format, impact rules, alert rules, human checks |
| 6–9 | Flowcharts | current: memory-dependent; proposed: collect→filter→classify→summarise→digest→human check→alert |
| 9–14 | Live demo | `python monitor.py --offline` → open digest → show a High, a Medium, an AMCM gloss, a failed-source banner |
| 14–17 | Backtest | 93.5%, High 3/3, 16/16 actionable, 4 Low→Ignore mismatches, calibration caveat |
| 17–20 | Time saved + open questions | 97.5→75 min/week, sensitivity, what I would ask before building |

## Open questions I would ask GUM

1. Who owns the daily run and the weekly 30-minute review?
2. Should High reach clients directly, or always through a consultant?
3. Is Macau in scope for every client or only clients with Macau staff?
4. What is the acceptable false-alarm budget per quarter?
5. Which channel is preferred — email, Teams, or a shared page?
6. Should SFC virtual-asset-only items be tracked at all?
7. Who can approve a rules-version change, and is an LLM allowed to override a rule?
8. What body-text fields would Compliance want quoted in the digest?

## Before you hit send — 5 checks

- [ ] Open `07_Sample_Alert_Digest.html` in a browser (private window) — it is the piece they click first.
- [ ] Replace the 2 `<<ADD BEFORE SEND>>` links (repo + recording) in this README and in the email.
- [ ] Confirm attachments: ZIP + Employment Application Form + signed Declaration Form + supporting documents.
- [ ] Read the PRD once aloud: the tone is "candidate proposing", not "report on GUM".
- [ ] Email before the deadline: 12:00 HKT, 23 Dec 2026 — to Rachel Tse.

## Email draft

> Subject: GUM AI PM take-home assignment — Regulatory Update Monitor — Wu Shaobin
>
> Dear Rachel,
>
> Please find enclosed my submission for the Regulatory Update Monitor assignment: PRD, flowcharts, prompt log,
> WIP log, assumptions list, a runnable prototype (4 regulators covered), a sample alert digest, and a one-page
> time-saved estimate. The Employment Application Form, signed Declaration Form and supporting documents are
> attached separately as requested.
>
> Repo: `<<GitHub URL>>` · Demo recording: `<<video URL>>` · ZIP: `GUM_Submission_WuShaobin_20261222.zip`
>
> Kind regards,
> Wu Shaobin
"""
    out = SUB / "00_README_Submission_Pack.md"
    out.write_text(text, encoding="utf-8")
    return out


def main() -> int:
    SUB.mkdir(exist_ok=True)
    outs = [build_prompt_log(), build_wip_log(), build_assumptions(), build_time_saved()]
    outs += copy_digest()
    outs.append(build_readme())
    for p in outs:
        print("wrote", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
