# 流程图模板（现状 vs 提案）

作业通常要求两张流程图：现状（Current）与提案（Proposed）。用 Mermaid 编写，可版本控制、可改。两张图风格一致，节点命名与 PRD 术语一致。

---

## 图一：Current Process（现状）

基于 brief 推断，须标注"inferred / 推断"。核心是暴露人工流程的耗时与遗漏风险。

```mermaid
flowchart TD
    A[Regulator publishes<br/>announcement] --> B[Staff visits regulator<br/>website manually]
    B --> C[Scans announcement list]
    C --> D{Open & read?}
    D -->|looks relevant| E[Decide if matters<br/>to business]
    D -->|routine| F[Skip]
    E -->|relevant| G[Forward by email / chat]
    E -->|unsure| H[Maybe ask a colleague]
    G --> I[Recipient reads & acts]
    F --> J[(Risk: missed update)]
    H --> J

    classDef risk fill:#ffe6e6,stroke:#c00;
    class J risk;
```

要点：画出"依赖人记得去看""同一条被多人读或无人读""遗漏风险"等现状痛点。

---

## 图二：Proposed Process（提案）

完整链路：采集 → 过滤 → 摘要 → 评级 → 告警 → 人工复核 → 分发。**必须画出人工检查节点**（这是高频得分点）。

```mermaid
flowchart TD
    S1[Source 1] --> COL
    S2[Source 2] --> COL
    S3[Source N] --> COL
    COL[Collect: scheduled fetch<br/>public pages / APIs] --> RULE{Rule gate:<br/>routine?}
    RULE -->|routine| ARCHIVE[(Archive, one-line reason)]
    RULE -->|candidate| AI[AI: plain-English summary<br/>+ tags + impact + reason]
    AI --> VALID{JSON schema<br/>+ source check}
    VALID -->|fail| HUMAN
    VALID -->|pass| RATE{Impact /<br/>confidence}
    RATE -->|High or low-confidence| HUMAN[Human review queue:<br/>approve / reject / escalate]
    RATE -->|Medium / Low| DIGEST[Digest]
    HUMAN -->|approved| DIGEST
    HUMAN -->|rejected| ARCHIVE
    DIGEST --> ALERT[Alert by impact:<br/>email / Teams / archive]
    ALERT --> U[Users]
    ALERT --> MON[Monitoring:<br/>health check + feedback loop]
    MON -.->|tune rules / prompts| RULE
    MON -.->|tune rules / prompts| AI

    classDef human fill:#fff4cc,stroke:#c90,stroke-width:2px;
    class HUMAN human;
```

要点：
- 人工节点用醒目样式（classDef human）。
- 标注规则优先、AI 兜底、校验失败转人工。
- 画出监控与反馈闭环（持续改进）。
- 与 PRD 的"用户 / 告警规则 / 人工检查"章节术语一致。

---

## 交付前自检

- [ ] 两张图都有，分别标注 Current / Proposed
- [ ] Current 图标注"推断"，暴露痛点
- [ ] Proposed 图含采集→过滤→摘要→评级→告警全链路
- [ ] Proposed 图有人工检查节点，且醒目
- [ ] Proposed 图有监控 / 反馈闭环
- [ ] 两图术语与 PRD 一致
- [ ] Mermaid 语法正确，可渲染
- [ ] Mermaid 源（.md / .mmd）随 PDF / PNG 一起交付，不只有位图（评审要能改、能版本化）
