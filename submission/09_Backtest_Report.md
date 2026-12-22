# Backtest — Regulatory Update Monitor v0.2.0

- Window: **2026-09-23 → 2026-12-22** (90 days)  ·  rules `rules-2026.12.22-v0.2.0`  ·  gold set: 62 hand-labelled items  ·  run 2026-12-22 15:30:56

## Headline

| Metric | Value |
|---|---|
| 4-class accuracy (High/Medium/Low/Ignore) | 58/62 = 93.5% |
| High recall (gold High → tool High) | 3/3 = 100% |
| High precision (tool High → gold High) | 3/3 = 100% |
| Actionable triage recall (gold H+M caught at any level) | 16/16 = 100% |
| Actionable strict recall (exact bucket) | 16/16 = 100% |
| Actionable precision (tool H+M → gold H+M) | 16/16 = 100% |
| Severe misses (gold High → tool lower) | 0 |
| False alarms (gold Ignore → tool H/M) | 0 |

## Confusion matrix (rows = gold, columns = tool)

| gold \ tool | High | Medium | Low | Ignore | total |
|---|---|---|---|---|---|
| **High** | 3 | 0 | 0 | 0 | 3 |
| **Medium** | 0 | 13 | 0 | 0 | 13 |
| **Low** | 0 | 0 | 8 | 4 | 12 |
| **Ignore** | 0 | 0 | 0 | 34 | 34 |

## By source

| Source | n | exact | gold H / M / L / Ign | correct H | correct M |
|---|---|---|---|---|---|
| MPFA | 15 | 15 | 2 / 3 / 0 / 10 | 2 | 3 |
| SFC | 16 | 14 | 0 / 6 / 5 / 5 | 0 | 6 |
| IA | 14 | 12 | 1 / 3 / 4 / 6 | 1 | 3 |
| AMCM | 17 | 17 | 0 / 1 / 3 / 13 | 0 | 1 |

## Mismatches (4)

| date | source | gold | tool | score | title |
|---|---|---|---|---|---|
| 2026-10-08 | SFC | Low | Ignore | 0 | Joint Statement on Financial Statements with Disclaimer of Opinion solely relating to Going Conc |
| 2026-10-12 | SFC | Low | Ignore | 0 | SFC proceeds to strengthen targeted tools to tackle IPO-related and other corporate misconduct |
| 2026-11-16 | IA | Low | Ignore | 0 | Insurance Authority grants new authorization to the Hong Kong Shipowners Mutual Assurance Associ |
| 2026-12-08 | IA | Low | Ignore | 0 | Insurance Authority publishes report of a thematic study on mental health and insurance in Hong  |

_Calibration, not validation: the same 90-day window was used to tune the keyword weights, and labels are one reviewer's judgement._
