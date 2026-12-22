# 提交包 README 模板（00_README_Submission_Pack）

用途：给评审的一页总索引——交付物→文件映射、关键数字、demo 时间轴、开放问题、邮件草稿、发送前检查。命名 `00_README_Submission_Pack.md`。

---

## 模板

```markdown
# <Company> — <Role> take-home: submission pack

Candidate: <Name> ｜ Completed: <date> ｜ Public data only ｜ ~<time> working session (logs included)

## What is in this pack (maps to the assignment's deliverables)
| # | Deliverable | File |
|---|---|---|
| 1 | PRD | `01_PRD_<...>.pdf` (<n> pages) |
| 2 | Flowcharts — current & proposed | `02_Flowcharts_<...>.pdf` |
| 3 | AI prompt log | `03_AI_Prompt_Log.docx` |
| 4 | Work-in-progress log (timestamped) | `04_WIP_Log.docx` |
| 5 | Assumptions list | `05_Assumptions_List.docx` |
| 6 | Prototype | `prototype/` — run `python <entry>` |
| 7 | Sample alert digest | `07_Sample_Alert_Digest.html` (+ `.json`, `.csv`) |
| 8 | Time-saved estimate | `06_Time_Saved_Estimate.docx` |
| — | Supporting | `08_numbers.json`, gold set, etc. |

## Key numbers (all reproducible from the prototype)
- Sources covered in v0.1: <…> ; <…> blocked → Phase 2, stated openly.
- <window>: <N> items in window (<source> <a>, <source> <b>)
- Impact split: High <h> / Medium <m> / Low <l>; backtest <x>/<y>, after <k> corrections (in logs).
- Time saved: <from> → <to> min/week (−<pct>%) ≈ <h> h/year (sensitivity table included).

## Where the reviewer can click
| Item | Link / file |
|---|---|
| Prototype repo | `<GitHub URL，公开可访问>` or `prototype/` in the ZIP |
| Demo / walkthrough | `<Demo URL 或 2–3 分钟录屏 URL>` |
| Sample digest | `07_Sample_Alert_Digest.html`（浏览器打开） |
| Submission ZIP | `<name>_<YYYYMMDD>.zip`（00_README 在外层） |

## The <20>-minute demo flow
1. **0:00–2:00** Problem & users
2. **2:00–5:00** As-Is → To-Be flowchart; where the human sits
3. **5:00–11:00** Live prototype; open the digest
4. **11:00–15:00** Backtest; show corrected errors
5. **15:00–18:00** Time saved; one sensitivity case
6. **18:00–20:00** Open questions

## Open questions I would ask before building the real version
1. …
2. …

## Email draft
**To:** <hr email>
**Subject:** <Role> assignment — <Name> — <Title>

> Dear <HR>,
>
> Thank you for the assignment. Please find attached my completed take-home for the <Role> role (<Title>), prepared using public data only.
>
> The pack contains … <一句话列出>.
> <覆盖缺口如实说明>.
>
> Kind regards,
> <Name>
```

---

## 发送前检查（Before you hit send）

- [ ] 交付物逐项对照 brief / 邮件清单，无缺项
- [ ] PRD 朗读一遍：语气是"候选人在提议"，不是"给公司的汇报"
- [ ] 示例摘要 HTML 在浏览器打开一次（评审最先点开的就是它）
- [ ] 邮件短；ZIP 承载深度
- [ ] deadline 前发送；deadline 未给 → 尽早发
- [ ] 文件命名带编号与日期，前后一致
- [ ] 申请 / 声明 / 证明文件（若邮件要求）逐项核对
- [ ] 链接在无痕窗口点得开（GitHub 公开 / Demo 可访问 / 录屏可播）；本机路径不算链接
- [ ] ZIP 已打并重新下载解压验证
- [ ] 五查门禁全过（声明—实现 / 数字 / 日志时间 / 链接可达 / 诚实披露）

---

## 交付前自检

- [ ] 00_README 覆盖：文件映射、关键数字、demo 时间轴、开放问题、邮件草稿、发送前检查
- [ ] 文件编号与实际文件一一对应
- [ ] 关键数字与 PRD / 时间估算 / numbers.json 一致
- [ ] demo 时间轴带分钟区间
- [ ] 邮件草稿收件人 / 主题 / 署名完整
