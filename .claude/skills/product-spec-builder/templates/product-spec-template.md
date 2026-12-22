# PRD / Product Spec 输出模板

本模板用于生成作业要求的 PRD（Product Requirements Document）。**语言以作业 brief 为准**（如 GUM 要求英文，则全文英文）。结构对齐评分点，逐章填实，不留空话。

---

## 使用规则

- 文件名：`<Product-Name>-PRD.md`，PDF 版同名 `.pdf`。
- 页数：遵守 brief 上限（GUM 案例 ≤4 页），超页优先压缩描述性文字，不删规则 / 数字 / 人工检查节点。
- 规则 / 分级 / 路由一律用表格。
- 每个判断给理由和例子；数字给计算过程。
- 信息缺失标 `【待确认】` 并列入开放问题，不编造。

---

## 模板骨架

```markdown
# <Product Name> — Product Requirements Document

**Company / Team:** … · **Version:** … · **Date:** … · **Status:** … · **Owner:** …

## 0. One-liner
<一句话：这是什么工具，给谁，解决什么问题，核心机制，人工如何介入>

## 1. Users and the current process
**Today's process (inferred).** <今天怎么做的，基于什么推断>
**Estimated effort.** <耗时估算，带计算口径，指向 assumptions>
| User | What they need | How the tool serves them |
|---|---|---|
| … | … | … |

**Job to be done.** <"当 X 发生时，我要在 Y 时间内知道 Z，并带来源，以便信任">

## 2. Scope
**In scope (v1):** …
**Out of scope (v1):** …

## 3. Sources — what we watch and why
| Source | Pages watched | Why it matters | How we collect it |
|---|---|---|---|
| … | … | … | … |

<说明为什么不盯某些页面（噪声来源），以及第二阶段扩展计划>

## 4. Relevance — what counts and what is ignored
| Label | Rule | Examples |
|---|---|---|
| Relevant / Watch / Ignore | … | … |

<说明规则先过滤、AI 只看候选；过滤理由留存；回测会测误杀>

## 5. Summary format
- **Summary — <字数> words:** <必含要素>
- **Why it matters — ≤<字数> words:** …
- **Recommended actions — 0–<N> steps:** …
- **Tags:** …
- **Style:** <语言、术语、禁止事项>
- **Routine items:** <一句话处理>

## 6. Impact rules
**Business line.**
| Business line | Primary triggers |
|---|---|
| … | … |

**Urgency.**
| Rating | Definition | Typical triggers |
|---|---|---|
| High / Medium / Low | … | … |

<每条评级带理由；confidence 与 impact 分开；低置信/高影响转人工>

## 7. Alert rules
| Impact | Who is told | How | How fast |
|---|---|---|---|
| … | … | … | … |

<去重、升级、未复核提醒机制>

## 8. Success measures, risks and human checks
**Success measures.** <覆盖度、precision/recall、时效、效率、信任，带目标值>
**Risks and mitigations.**
| Risk | Mitigation |
|---|---|
| … | … |

**Where a person checks the output:** <明确列出人在哪几步复核>

## 9. Key assumptions
<逐条列 A1…An，每条给验证方法，完整版见 Assumptions List>

## 10. Open questions for <Company>
1. …
2. …
```

---

## 完整示例骨架（GUM，英文）

```markdown
## 1. Users and the current process
Today's process (inferred): staff visit four regulator sites by hand, scan lists,
open plausible items, decide relevance, forward by email/chat. Nothing is logged.
Estimated effort: ~10 announcements/week, ~30 actionable; base case ~1–1.5 h/week
(see assumptions A1–A3).
| User | What they need | How the tool serves them |
|---|---|---|
| Consultants | Know what changed and what to tell clients | Daily digest; same-day High alert |
| Compliance | Certainty GUM meets obligations; sign-off | Review queue; High items pre-approval |

## 6. Impact rules
| Business line | Primary triggers |
|---|---|
| MPF | MPFA scheme/contribution/trustee/eMPF items |
| ORSO | Explicit ORSO references |
| Insurance & Benefits | IA publications, benefits, insurance |
| Macau | All AMCM items; HK items mentioning Macau |
| Rating | Definition | Typical triggers |
| High | Act within ~1–2 months | Consultation, rule amendment, fee change |
| Medium | Worth relaying | Platform changes, reminders, scam alerts |
| Low | Informational | Policy blogs, guidance with no deadline |
```

---

## 写作要点（交付前自检）

1. 一句话能说清工具是什么。
2. 用户与当前流程有耗时估算，且可追溯。
3. 数据源说明"为什么盯它、为什么不盯别的"。
4. 相关性判据配正反例，规则先于 AI。
5. 摘要格式有字数、必填字段、风格约束。
6. 影响规则分业务线和紧急度，每条带理由。
7. 告警规则含对象、方式、时效、去重、升级。
8. 成功指标量化，风险有缓解，明确人工检查节点。
9. 假设可验证，开放问题具体。
10. 语言符合 brief 要求。
11. 语气是「候选人在提议」（candidate proposing），不是「给公司的汇报」——尤其开头与问题背景章节。
12. PRD 里的假设编号（A1…）能对上 Assumptions List，数字能对上 Time-saved / numbers.json。
13. 声明—实现对照：PRD 写"每条保留 rules version / timestamp""抓取失败会告警"之类，逐条能在原型输出或代码里指出位置；做不到的改写成 Phase 2 措辞（见 reference §12）。
14. 失败可观测：PRD 描述的告警 / 健康检查在输出（stats / 摘要页眉）看得见，不是只写在代码注释里。
