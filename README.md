# GUM Regulatory Update Monitor — source package

Candidate: **Wu Shaobin** · 22 December 2026 · Public data only · Python standard library only

**What this is:** a working prototype that watches the four GUM regulators (MPFA, SFC, IA, AMCM), summarises each
announcement, tags the affected business line, rates impact High / Medium / Low with a reason, and produces an
alert digest — plus the PRD, flowcharts, prompt log, WIP log, assumptions, backtest and time-saved estimate.

## Quick start (no installs)

```bash
cd prototype
python monitor.py --offline      # reproducible: uses data/snapshot.json, ~1 s
python monitor.py                # live: fetches 4 regulators in parallel, ~30 s
python backtest.py               # 93.5% accuracy vs the 62-item gold set
python tests/test_pipeline.py    # 12 smoke tests
```

Open `prototype/output/alerts_digest.html` in a browser — that is the sample alert digest.
`prototype/README.md` documents what the tool does and does **not** do.

## Folder map

| Path | What is inside |
|---|---|
| `submission/` | The deliverables: 00 README, 01 PRD (PDF), 02 flowcharts (PDF/PNG), 03 prompt log, 04 WIP log, 05 assumptions, 06 time-saved, 07 digest, 08 numbers.json, 09 backtest |
| `prototype/` | `monitor.py`, `backtest.py`, `regmon/` package (4 adapters, rules, summarize, pipeline, outputs), `data/` (snapshot + gold set), `output/` (digest, JSON/CSV, numbers, backtest), `tests/` |
| `docs/` | Editable sources: `prd.html`, `flowcharts.html`, `flowcharts.mmd` |
| `build/` | Scripts that regenerate the PDFs and submission documents (`render_docs.py`, `submission_docs.py`) |

## Key facts

- **4/4 regulators covered**: MPFA press-release JSON API · SFC 3 official RSS feeds + policy-statements table · IA
  official RSS (`rss_news_en.xml`, fallback `rss_news_sc.xml`) · AMCM `cms/news` JSON API (press releases + notices).
- **90-day window (2026-09-23 → 2026-12-22)**: 829 items fetched → 62 in window → 61 unique (1 cross-source duplicate
  merged) → **3 High, 12 Medium, 8 Low, 38 Ignored**.
- **Backtest (62 hand-labelled items)**: 4-class accuracy 58/62 = 93.5%; High recall 3/3 = 100%; High precision
  3/3 = 100%; actionable triage recall 16/16; strict recall 16/16; 0 severe misses; 0 false alarms. Calibration, not
  validation — one labeler, same window used for tuning (stated in every artefact).
- **Time saved (base case)**: 97.5 → 75 min/week (−23.1%), 19.5 h/year; sensitivity 13–65 h/year.
- **Audit fields** on every item: `rules_version`, `run_at`, `score`, `signals`, `impact_reason`, `summary_method`.
- **Honest limits**: titles only (no body-text reading yet); no email/Teams sending yet; IA HTML pages are 403
  (public RSS used instead); AMCM is Chinese-only with a term-map gloss, not an official translation; one reviewer.

## Reproduce from scratch

```bash
cd prototype
python monitor.py            # refreshes data/snapshot.json only in --offline-less live mode (outputs always written)
python backtest.py
python tests/test_pipeline.py
```

Frozen snapshot: `prototype/data/snapshot.json` (the single live fetch used by `--offline` and the backtest).
`python monitor.py --offline` never touches the network.
