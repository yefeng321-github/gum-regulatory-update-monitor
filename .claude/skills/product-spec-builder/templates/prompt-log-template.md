# AI Prompt Log 模板

用途：证明"你如何判断 AI 输出好坏"。评分官看的是迭代与判断，不是"你用了 AI"。**边做边记，事后补写会被看出**。

---

## 日志结构

```markdown
# AI Prompt Log

## Overview
- Tool / model used: <模型、端点，密钥脱敏>
- Total calls: <次数>
- Purpose of AI use: <AI 在本任务中承担什么>
- How output was checked: <校验方式概览>

## Prompt entries

### Entry 1 — <目的，如"摘要一条 MPFA 公告">
- **Time:** <时间戳>
- **Stage:** <S2 PRD / S4 原型 / S5 回测…>
- **Prompt:** <完整提示词，密钥脱敏>
- **AI returned:** <原始输出>
- **Decision:** <保留 / 修改 / 拒绝>
- **Why:** <判断理由——为什么好 / 哪里不对>
- **Change vs last:** <相比上一版改了什么、为什么>

### Entry 2 — …
<同上>

## Iteration summary
| # | What changed | Why | Effect |
|---|---|---|---|
| prompt v1→v2 | … | … | … |

## Rejected outputs
<被拒绝的典型输出与原因——证明你不是照单全收>
```

---

## 记录字段说明

| 字段 | 必填 | 说明 |
|---|---|---|
| Time | ✅ | 时间戳，证明实时记录 |
| Stage | ✅ | 属于哪个阶段 |
| Prompt | ✅ | 完整，可脱敏密钥 |
| AI returned | ✅ | 原始输出，不修饰 |
| Decision | ✅ | 保留 / 修改 / 拒绝 |
| Why | ✅ | 判断理由——核心得分点 |
| Change vs last | 建议 | 迭代痕迹 |

---

## 交付前自检

- [ ] 每条调用有时间戳
- [ ] 有完整 prompt 与原始返回
- [ ] 有"保留 / 修改 / 拒绝"的判断及理由
- [ ] 有迭代痕迹（v1→v2…）
- [ ] 有被拒绝的输出示例
- [ ] 记录了 AI 的错判与你的纠正过程（"AI 判断"分最硬证据）
- [ ] 有一条「反方自检」：让 AI 扮演挑剔的评审，列出质疑并处理
- [ ] 密钥已脱敏
- [ ] 覆盖主要 AI 使用场景，不只是象征性一两条
- [ ] 时间跨度与 brief 声称的工时同量级；若 AI 并行压缩了墙钟，在 Overview 如实注明（如 "wall-clock ~2h, AI-parallelised; equivalent manual ~8h"）

---

## 必含的两个特殊条目

### 反方自检条目（推荐，最能挖出盲点）

| 字段 | 内容 |
|---|---|
| Prompt | "Act as a sceptical <公司> Compliance reviewer. What would you challenge in this PRD and prototype? List the gaps in order of risk." |
| AI returned | <按风险排序的质疑清单> |
| Decision | 成立的 → 转成 Risk / Phase 2 / 缓解；不成立的 → 给理由拒绝 |
| Why | 为什么这么取舍 |

### AI 错判纠正条目

| 字段 | 内容 |
|---|---|
| What AI got wrong | <错判 / 不可用的输出，原文> |
| How I caught it | <人工通读 / 规则校验 / 回测暴露> |
| What I changed | <改了什么、重跑结果> |
| Why it matters | <说明为什么不能照单全收> |
