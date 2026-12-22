# Time-saved Estimate 模板

用途：量化"节省了多少时间"。评分官要求"clearly measured"——数字要有计算过程、可复现、不夸大。

---

## 结构

```markdown
# Time-saved Estimate

## Baseline (today, manual)
| Activity | Frequency | Time each | Per week | Basis |
|---|---|---|---|---|
| Check regulator sites | <如 3×/week> | <如 12 min> | <36 min> | <假设 / 观察> |
| Open plausible items | … | … | … | … |
| Read, verify, relay relevant items | … | … | … | … |
| **Total manual** | | | **<H1> min/week** | |

## With the tool
| Activity | Frequency | Time each | Per week | Basis |
|---|---|---|---|---|
| Review digests / queue | … | … | … | … |
| Review & edit High items | … | … | … | … |
| Tool upkeep (rules, failures) | … | … | … | … |
| **Total with tool** | | | **<H2> min/week** | |

## Savings
| Metric | Value |
|---|---|
| Minutes saved / week | H1 − H2 |
| Hours saved / month | (H1 − H2) × 4.33 / 60 |
| Tool cost (build + upkeep) | <一次性 + 持续> |
| Net | <说明> |

## Range (conservative / base / optimistic)
| Scenario | Hours saved / month | Key driver |
|---|---|---|
| Conservative | … | … |
| Base | … | … |
| Optimistic | … | … |

## Notes
- 每个数字的来源（假设 / 回测数据 / 观察）标注清楚。
- 计入工具本身的运维成本，不只算收益。
- 关联 assumptions（A1–A3）。
```

---

## 要点

1. **可复现**：给公式和口径，别人能照着算。
2. **诚实**：计入工具审核 / 修正 / 故障成本，不夸大。
3. **给区间**：单一数字不如保守 / 基准 / 乐观三档可信。
4. **标来源**：每个数字注明是假设、观察还是回测数据。
5. **关联假设**：关键假设指向 Assumptions List。

---

## 交付前自检

- [ ] 有人工现状基线与工具后对比
- [ ] 每个数字有计算过程与来源
- [ ] 计入了工具运维成本
- [ ] 给了区间（至少保守 / 基准 / 乐观）
- [ ] 关联 assumptions
- [ ] 结论不夸大，可被复核
- [ ] 算术落盘 `numbers.json`（机器可读、可复算），与文档数字一致
- [ ] 有"直接回测校验"：人工读整段窗口 vs 工具（对照一次）

---

## 直接校验 + numbers.json（参考项目做法）

- **直接校验**：把窗口内全部条目按人工读法估算分钟数（条数 × 每条分钟），对比"工具生成 + 人工复核"的分钟数，与每周模型互相印证；两处口径不同要写明。
- **numbers.json**：把 `assumptions` / `today` / `proposed` / `saving` 的每个中间值写入 JSON（见下），评审可复算；PRD / README / 文档引用同一来源，**数字必须一致**。

```json
{
  "assumptions": {"sites": 4, "checks_per_week": 2, "min_per_check": 8, "item_min": 15,
                  "items_per_quarter_observed": 16, "triage_min_per_week": 10,
                  "review_per_week": 2, "min_per_review": 8, "hm_consumed_per_quarter": 5,
                  "hm_min_each": 20, "tuning_min_per_month": 30, "workday_min": 480},
  "today": {"scan": 64, "read": 18.5, "triage": 10, "total": 92.5},
  "proposed": {"digest_review": 16, "hm_followup": 7.7, "rule_tuning": 6.9, "total": 30.6},
  "saving": {"min_per_week": 61.8, "pct": 66.9, "hours_per_year": 53.6,
             "workdays_per_year": 6.7, "hours_per_quarter": 13.4, "pct_of_day": 12.9}
}
```

（上面示例数字仅示范结构，按实际作业替换。）
