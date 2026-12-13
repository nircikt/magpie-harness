---
name: harness-perf-audit
description: DSH/Magpie 运行效能一键体检——跑 scripts/audit_usage.py 解析 usage.jsonl，输出重试浪费、上下文固定税（tools+system 体积）、非生成耗时占比、错误分布四项核心指标与目标线；配合人工检查 agent 预设的 subagent 开关与技能目录，产出优化前后对照。当用户说"系统慢/贵/不准/体检/性能/效率/优化效果验证"时使用。
whenToUse: 优化前后各跑一次作对照；怀疑重试风暴、上下文膨胀、超时中断增多时定位；需要给"优化了多少"提供实测数据。
---

# harness-perf-audit：一键效能体检

## 用法

```powershell
& "D:\DSH NEXT\Harness\dsh-home\dsh-runtimes\dsh-next-primary-runtime\dependencies\python\python.exe" `
  "<skill目录>\scripts\audit_usage.py" --json <工作区>\logs\perf-audit-<日期>.json
```

- `--days 7`：只统计最近 7 天（排除历史噪声）。
- `--json`：落盘存档，优化前后各一份即成对照。

## 四项核心指标与目标线

| # | 指标 | 健康线 | 超标含义 |
|---|---|---|---|
| 1 | 重试浪费（额外上游尝试/调用） | <5% | provider 不稳或重试策略过激，延迟成本双杀 |
| 2 | tools+system 中位体积 | ≤30KB | 工具/schema/注入膨胀，每请求固定税 |
| 3 | 非生成耗时占比 | 越低越好 | 时间耗在排队/TTFT/重试，不在出内容 |
| 4 | >1MB 巨型请求次数 | 0 | 图像内联未外置，是超时/中断高发根因 |

## 人工检查项（脚本之外）

1. **子智能体开关**：`Select-String .agent-presets\unrestricted\agent.cordis.yml -Pattern "tool-subagent"`——应为 `disabled: false`。
2. **技能目录**：`dsh-home\skills\*\SKILL.md`——6 行 stub = 死链风险；>500 行 = 触发时一次性大注入。
3. **插件登录重复**：node_modules 里 `browser-login|cdp-login|captcha` 文件数与行数。
4. **今日日志**：`chat-turn-limit: compacted` 次数、`no image token calculator` 次数（spill 失效）。

## 输出判读

- 重试率超标 → 先看"放大最严重的 provider"，治那几家（换源/调退避）。
- 上下文税超标 → 裁剪不用的 MCP 工具与技能注入。
- 巨型请求非 0 → 配 image token calculator 或图像外置。
- 每次只改一项，再跑本脚本对比归因。

## 历史基线（2026-12-08，67,642 次调用）

重试 29.2% · tools+system 中位 91KB≈22.7K tokens · 非生成耗时均值 74% · 巨型请求多（max 31.5MB）。见工作区 `AI-效率与准确度提升方案-2026-12-08.md`。
