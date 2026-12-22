# GUM — Regulatory Update Monitor · Submission Pack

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
- Backtest vs 62 hand-labelled items: **accuracy 93.5% (58/62)**, High recall **3/3**, High precision **3/3**, actionable triage recall **16/16**, actionable strict recall **16/16**, 0 severe misses, 0 false alarms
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
| GitHub repository | https://github.com/yefeng321-github/gum-regulatory-update-monitor |
| Sample digest (online, rendered) | https://yefeng321-github.github.io/gum-regulatory-update-monitor/submission/07_Sample_Alert_Digest.html |
| Sample digest (source, GitHub) | https://github.com/yefeng321-github/gum-regulatory-update-monitor/blob/main/submission/07_Sample_Alert_Digest.html |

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
- [ ] Links are filled in: GitHub repo + online digest (this README and the email).
- [x] GitHub Pages is live — the digest renders as a web page: `https://yefeng321-github.github.io/gum-regulatory-update-monitor/submission/07_Sample_Alert_Digest.html`.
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
> Repo: https://github.com/yefeng321-github/gum-regulatory-update-monitor · Sample digest (live web page): https://yefeng321-github.github.io/gum-regulatory-update-monitor/submission/07_Sample_Alert_Digest.html · ZIP: `GUM_Submission_WuShaobin_20261222.zip`
>
> Kind regards,
> Wu Shaobin
