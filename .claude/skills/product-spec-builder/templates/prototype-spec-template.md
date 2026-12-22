# 原型规格模板

用于规划与说明"可运行原型"。原型是硬得分项：必须真能跑、覆盖要求的数据源数量、有错误处理。

---

## 原型设计说明（随代码提交）

```markdown
# <Product Name> — Prototype

## What it does
<一句话：原型跑什么>

## Architecture
<采集 → 规则门 → AI 层 → 输出 → 人工复核 的模块划分>
| Module | File / Path | Responsibility |
|---|---|---|
| collect | … | … |
| rules | … | … |
| ai | … | … |
| output | … | … |
| review | … | … |

## Design principles (how this scores)
1. **Rules first, AI second**: <哪些用规则，哪些用 AI，为什么>
2. **Auditable**: <规则判定与最终判定如何双轨保留>
3. **Graceful fallback**: <无 key / 非法输出 / 源故障如何处理>
4. **Public data only**: <如何保证不碰非公开数据、不绕过鉴权>
5. **Observable failure**: <抓取失败 / schema 失败 / 返回 0 条如何落盘（stats.source_health）并在摘要页眉可见——不是只 print 到终端>

## Audit metadata (what every output item carries)
| Field | Where | Example |
|---|---|---|
| rules_version | 每条 item + stats | "rules-v0.1.3" |
| run_at | 每条 item / stats.generated_at | ISO 时间 |
| source & url | 每条 item | 原文链接 |
| reason | 每条 item | 规则 / AI 给的理由 |
| source_health | stats | per-source ok / failed / blocked + error |

## Data sources covered
| Source | Endpoint / page | Status | Notes |
|---|---|---|---|
| … | … | live / fallback / blocked | … |

<明确覆盖了几家 / 几个源，是否满足 brief 最低要求（如"至少 2 of 4">。对无法实时采集的源，说明替代方案与标注方式>

## How to run
<环境要求 + 依赖 + 一条命令跑通 + 各子命令说明>
```bash
pip install -r requirements.txt
python run.py collect --since ... --until ...
python run.py enrich --llm
python run.py digest
python run.py serve --port ...
```

## Test
<测试命令与覆盖点>

## Honest limitations
<如实列出：哪些源受限、哪些 API 有缺口、哪些是标注降级的。诚实扣分少于隐瞒>
```

---

## 代码结构参考

```
run.py                  CLI 入口
<module>/
  http.py               带重试的抓取器
  textutil.py           HTML→文本、日期处理
  sources/              每个数据源一个适配器
  taxonomy.py           规则层：相关性 / 业务线 / 影响 / 路由
  llm.py                AI 客户端 + 严格 JSON 校验 + 调用日志
  enrich.py             规则 / AI 合并、校验、复核标记
  digest.py             输出构建 + 渲染
  pipeline.py           采集编排
  backtest.py           回测对比与指标
  web.py                人工复核界面
tests/                  单元测试
data/                   数据（公开抓取 + 人工标注 + 日志）
```

---

## 交付前自检

- [ ] 一条命令能跑通端到端
- [ ] 覆盖brief要求的最少数据源数量
- [ ] 规则优先、AI 兜底
- [ ] 规则与 AI 判定双轨保留，可审计
- [ ] 无 key / 非法输出 / 源故障有降级，不静默失败
- [ ] 有人工复核界面
- [ ] 只用公开数据
- [ ] Honest limitations 如实列出
- [ ] "What it does / does not" 与 "Not built yet (Phase 2)" 清单写明
- [ ] 尽量零依赖 / 一条命令跑通；README 有 run 命令 + 输出文件表
- [ ] 受阻源（反爬 / JS 壳）如实标注，不假装覆盖
- [ ] README 有运行说明与提交链接（GitHub / Demo / 录屏，按 brief）
- [ ] 输出每条带 rules_version / run_at / source / url / reason（PRD 声称的字段都能在 JSON 里指到）
- [ ] 抓取失败 / 0 条 / schema 失败写入 stats.source_health，并在摘要页眉可见（不只 stderr）
- [ ] 有 --offline / 快照回退，评审无网络也能复现
- [ ] 提交链接是评审点得开的 URL（GitHub 公开库 / Demo / 2–3 分钟录屏三选一），不是本机路径
