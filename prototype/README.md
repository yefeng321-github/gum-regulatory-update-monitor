# GUM Regulatory Update Monitor — Prototype v0.2.0

Public-data prototype for the GUM Department of Efficiency take-home assignment.
**Python standard library only** — no `pip install`. `curl` (built into Windows 10+, macOS and most Linux images) is used as the HTTP transport when present; plain `urllib` is the fallback.

## Run it

```bash
cd prototype
python monitor.py --offline        # reproducible: uses data/snapshot.json (no network)
python monitor.py                  # live: fetches the four regulators, 90-day window ending today
python monitor.py --as-of 2026-12-22 --days 90
python backtest.py                 # accuracy vs the hand-labelled gold set (data/gold.csv)
python tests/test_pipeline.py      # 12 smoke tests
```

Typical run time: ~30 s live (four sources fetched in parallel), <1 s offline.

## What it does

| Step | Meaning |
|---|---|
| Collect | Four adapters, one per regulator — **4 / 4 covered** |

| Source | Public endpoint | What we read |
|---|---|---|
| **MPFA** | `POST /api/feature/pressrelease/data` (JSON) | Press releases, current + previous year (95 items) |
| **SFC** | 3 official RSS feeds + static policy-statements table | Circulars, consultations, press releases, policy statements (58 items) |
| **IA** | official RSS `rss_news_en.xml` (fallback `rss_news_sc.xml`) | Press releases 2015 → today (476 items) |
| **AMCM** | `GET /api/v1.0/cms/news` (JSON) | Press releases (`gap`) + notices (`notice`); 50-page size (200 items) |

| Step | Meaning |
|---|---|
| Window & de-duplicate | Keep items dated within `as_of − days`; merge cross-source duplicates by normalised headline (the 2 Dec 2026 joint HKMA/SFC/IA/MPFA notice appears under both MPFA and IA — MPFA is kept, IA is recorded in `also_sources`) |
| Classify | `regmon/rules.py`: deterministic keyword/score rules → **High / Medium / Low / Ignore** + business line(s) + reason + matched signals. Versioned `rules-2026.12.22-v0.2.0` |
| Summarise | `regmon/summarize.py`: plain-English **meaning** (impact sentence + business-line implication + action); Chinese-only AMCM titles are glossed via a term map. Rules-first, no LLM key needed |
| Output | `output/alerts.json`, `output/alerts.csv`, `output/alerts_digest.html` (open in a browser) |

### Output files

| File | Contents |
|---|---|
| `output/alerts_digest.html` | The sample alert digest — High / Medium / Low cards, ignored items collapsed, source-health chips and banner |
| `output/alerts.json` | Full items with `impact`, `score`, `signals`, `impact_reason`, `summary`, `action`, `business_lines`, `rules_version`, `run_at`, plus `stats.source_health` |
| `output/alerts.csv` | Spreadsheet view of the same items |
| `output/numbers.json` | Time-saved arithmetic (same numbers as `06_Time_Saved_Estimate`) |
| `output/backtest_metrics.json` · `output/backtest_report.md` | Backtest vs the gold set |
| `data/snapshot.json` | Raw fetch of all four sources (reproducible offline mode) |
| `data/gold.csv` | 62 hand-labelled items for the 90-day window |

## Audit metadata (this is what makes the label explainable)

Every item carries: `rules_version`, `run_at`, `score`, `signals` (which rule terms fired), `impact_reason`, `summary_method`, `source`, `date`, `url`.
`stats.source_health` records per source: `status` (`ok` / `partial` / `failed` / `empty`), `http`, `items_fetched`, `error`, `checked_at`, `page`.

## What it does NOT do (known limitations)

- **Headline-level classification.** The label is computed from the **title** only. A body-text reading pass is Phase 2.
- **SFC history on old pages.** The three SFC RSS feeds publish only the latest 5–7 items each; older SFC items are covered by the static policy-statements table. SFC deep links to apps.sfc.hk may themselves be JS-rendered.
- **One reviewer's labels.** Gold set is one person's judgement (62 items, 3 High) — calibration, not validation; see the PRD.
- **No email/Teams sending yet.** v0.2 produces the digest file; delivery is the next step (Phase 2).
- **IA HTML pages are still 403** (Cloudflare) — we read the public RSS they publish, not the HTML pages. No bypass of any challenge.
- **AMCM is Chinese-only** — English gloss is a term-map paraphrase, not an official translation.
- **No client or personal data** anywhere; public pages only.

## Reviewer clicks

- Run: `python monitor.py --offline` → open `output/alerts_digest.html`.
- Reproduce the backtest: `python backtest.py` → `output/backtest_metrics.json`.
- Try a failure path: edit `data/snapshot.json` (set any source's `health.status` to `"failed"`) and re-run `--offline`; the digest shows a red **Source health warning** banner naming the source.
