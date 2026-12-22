# 回测与持续运行方案模板

覆盖两部分：Backtest（回测）与 Ongoing Plan（持续运行）。回测要诚实，运维要具体。

---

## 回测报告

```markdown
# Backtest Results

## Setup
- Window: <起止日期，如最近 3 个月>
- Volume: <采集条数，按源拆分>
- Baseline: <人工标注集，规模与标注方式>
- What "correct" means: <判定口径定义>

## Results
| Metric | Value | Notes |
|---|---|---|
| Precision (Relevant) | … | … |
| Recall — triage (宽口径) | … | 送到摘要/复核队列即算 |
| Recall — strict (严口径) | … | 正确判为相关才算 |
| Impact agreement (within one level) | … | … |
| Items caught / missed / wrong | … | … |

> 两个召回口径的差距要解释：差距大 = 看到了但判错了，是改进重点。

## Per-slice breakdown (don't hide behind one aggregate)
| Slice | n | Precision | Recall (triage / strict) | Note |
|---|---|---|---|---|
| <source A> | … | … | … | … |
| <source B> | 1 | … | … | insufficient sample → 该源规则**未受检验**，写明 |
| High | … | … | … | … |

> 任何 n < 5 的格子标注 "insufficient sample / rules untested on this slice"。单人单次标注写明 calibration；有第二标注者 + 一致性（如 Cohen's κ）或分歧清单更佳。

## Comparison with manual reading
<与人工阅读对比：catch 了多少、漏了多少、错判多少、节省多少时间>

## Failure cases
| Case | What happened | Why | Fix |
|---|---|---|---|
| … | missed / wrong | … | … |

## Honest limitations
<数据源缺口、标注主观性、时间窗口局限等>
```

---

## 持续运行方案

```markdown
# Ongoing Plan

## Check frequency
<多久检查一次；每天几次；各源节奏>

## Alert delivery
<各影响等级如何发送；渠道；时效；去重；升级；人工复核前置>

## Monitoring (is it still working?)
- Health check: <每源可用性、抓取成功率>
- Count reconciliation: <条数突变告警，如 MPFA 式 API 缺口>
- Quality audit: <每周抽检 N 条忽略项 / 固定 gold set>
- Operator alert: <源被封 / 失败时告警，不静默>

## Improvement over time
<复核反馈如何回流到规则与 prompt；多久迭代一次；如何衡量改进>

## Ownership
<谁运维、谁复核、谁调规则、升级路径>
```

---

## 交付前自检

- [ ] 有明确时间窗口与数据量
- [ ] 有人工 baseline，不自判自
- [ ] 报告 precision / recall，且区分 triage 与 strict 召回
- [ ] 解释两个召回口径的差距
- [ ] 与人工阅读做了对比
- [ ] 列出失败案例与修复
- [ ] 持续运行含频率、发送、监控、改进、归属
- [ ] 有源健康 / 条数核对 / 抽检机制
- [ ] 按源 / 按影响类拆分报告；样本 <5 的格注明"该源 / 该类规则未受检验"
- [ ] 标注者人数与方式写明（单人 → calibration；第二人 → 一致性 / 分歧清单）
- [ ] 如实列出局限
