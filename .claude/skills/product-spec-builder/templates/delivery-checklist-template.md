# 交付清单模板（S7 打包核销）

用途：提交前逐项核销，防止缺项。这是"完整 > 精致"原则的落地点。

---

## 通用交付核对表

根据 brief / 邮件提取实际清单，逐项核销。以下为常见 AI PM 作业交付物：

| # | Deliverable | Format | Source | Status | Verified |
|---|---|---|---|---|---|
| 1 | PRD | PDF / Word，≤页数上限 | docs/ | ☐ | ☐ |
| 2 | Flowcharts (current & proposed) | Image / PDF | docs/ | ☐ | ☐ |
| 3 | AI Prompt Log | Any document | docs/ | ☐ | ☐ |
| 4 | Work-in-progress Log | Any doc，带时间戳 | logs/ | ☐ | ☐ |
| 5 | Assumptions List | PRD 内 / 单独 | docs/ | ☐ | ☐ |
| 6 | Prototype | Repo / Demo / 录屏 | repo/ | ☐ | ☐ |
| 7 | Sample Alert Digest | Screenshot / file | deliverables/ | ☐ | ☐ |
| 8 | Time-saved Estimate | One page，带计算 | docs/ | ☐ | ☐ |
| 9 | Backtest & Ongoing Plan | Document | docs/ | ☐ | ☐ |

**申请 / 证明类（如作业附带求职材料）：**

| # | Item | Status | Verified |
|---|---|---|---|
| A | Application Form（填写完整） | ☐ | ☐ |
| B | Declaration Form（填写并签署） | ☐ | ☐ |
| C | Supporting Documents（学历 / 成绩 / 推荐信 / 资格） | ☐ | ☐ |

---

## 提交前硬检查

- [ ] 交付物逐项对照 brief / 邮件清单，**无缺项**
- [ ] PRD 语言符合 brief（如英文），页数在上限内
- [ ] 原型链接可访问（GitHub / Demo / 录屏至少一个，按 brief）
- [ ] 所有 PDF 已生成且可打开
- [ ] 日志类文件带时间戳、非事后补写
- [ ] 邮件中额外要求（如证明文件、签署）已纳入
- [ ] deadline 前留足缓冲（至少提前数小时）
- [ ] 提交方式与收件人核对无误
- [ ] 提交链接是可点的 URL（GitHub 公开库 / Demo / 录屏三选一），不是本机路径
- [ ] 附件已打 ZIP、重新下载解压可打开（00_README 在最外层）

**五查门禁（任一不过 = 不提交）：**

| # | 检查 | 怎么查 | 过 |
|---|---|---|---|
| 1 | 声明—实现 | PRD 声称的字段 / 告警 / 链接，在输出 JSON 或代码里指得到；补不了就改 Phase 2 措辞 | ☐ |
| 2 | 数字一致 | PRD / README / Time-saved / numbers.json / alerts.json stats 交叉一致 | ☐ |
| 3 | 日志时间 | 时间戳跨度与声称工时同量级，或已注明 AI 并行压缩墙钟 | ☐ |
| 4 | 链接可达 | 无痕窗口点开每个 URL；ZIP 重新下载可打开 | ☐ |
| 5 | 诚实披露 | 全文无 "100% accurate / fully covered / real-time" 等完成时夸大 | ☐ |

---

## 演示脚本（后续 Demo 用）

作业若说明"正式 Demo 在后续面试"，无需提前录制完整视频，但要准备演示脚本：

```markdown
## Demo outline (20 min)
1. PRD overview — <2 min：一句话 + 关键决策>
2. Flowcharts — <3 min：现状痛点 → 提案链路 + 人工节点>
3. Prototype live — <8 min：现场跑采集→摘要→评级→告警>
4. Backtest results — <4 min：指标 + 失败案例 + 对比人工>
5. Thinking & open questions — <3 min：AI 判断 + 想问客户的问题>

## Points to emphasize
- <规则优先、可审计、人工兜底>
- <诚实指标与局限>

## Open questions for the company
1. …
2. …
```
