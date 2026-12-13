---
name: twelve-factor-agents
description: 将 humanlayer/12-factor-agents 的 12 条可靠性原则落到 DSH；当 agent 任务成功率低、长任务跑偏、多智能体编排设计、上下文膨胀、验收缺失，或需要人工审批、暂停恢复、错误自愈、确定性工作流时使用。
whenToUse: 设计或诊断 agent 工作流、拆分 subagent、治理上下文与错误、加入人工介入或跨会话触发时；按需深读对应原文，不一次加载全部 12 篇。
---

# 12-Factor Agents → DSH 落地

先判断症状，再选 1–3 条执行；不要把整套原则机械叠加到简单任务。
原文根目录：`<workspace>/vendor/12-factor-agents/content/`。仅深读当前命中的文件。

## 12 条原则与具体动作

### 1. 自然语言 → 工具调用：把意图变成结构化参数
- DSH：把用户意图映射为真实工具及 schema；新流程先定义 `intent / arguments / result`，再交确定性 dispatcher，避免用散文驱动执行。
- 原文：`vendor/12-factor-agents/content/factor-01-natural-language-to-tool-calls.md`

### 2. Own your prompts：提示词是一等代码
- DSH：将稳定提示词、验收标准、少样本示例放入版本化文件或技能，依据失败样本迭代并做回归测试，不依赖黑盒 agent 封装。
- 原文：`vendor/12-factor-agents/content/factor-02-own-your-prompts.md`

### 3. Own your context window：主动设计输入
- DSH：用 `grep`/定点 `read` 替代整库灌入；将坑索引进 `KNOWN_ISSUES.md`，长会话提前调用 `dsh-compaction-basic`，保留目标、证据、决策与下一步。
- 原文：`vendor/12-factor-agents/content/factor-03-own-your-context-window.md`

### 4. 工具只是结构化输出：模型决策，代码执行
- DSH：让模型输出严格符合工具 schema 的意图，由确定性代码校验、执行、收集结果；结果只把必要字段回填上下文。
- 原文：`vendor/12-factor-agents/content/factor-04-tools-are-structured-outputs.md`

### 5. 统一执行状态与业务状态：一个可恢复真相源
- DSH：用 `todo_write` 跟踪短任务；长任务把步骤、状态、产物路径和验证证据写入同一份 Markdown/JSON，从它恢复，不维护互相打架的进度副本。
- 原文：`vendor/12-factor-agents/content/factor-05-unify-execution-state.md`

### 6. 简单 API 启动/暂停/恢复：工作流有明确控制面
- DSH：后台任务用 `job_list / job_output / job_kill` 管理；跨轮续跑用 `schedule_create` 并给出完整恢复 prompt，恢复点落盘后再暂停。
- 原文：`vendor/12-factor-agents/content/factor-06-launch-pause-resume.md`

### 7. 用工具联系人类：人工介入是结构化步骤
- DSH：关键分支调用 `ask_user_question`，只问阻塞项并给选项；记录问题、选择和时间，等待时保存状态，不以模型自言自语代替用户答复。
- 原文：`vendor/12-factor-agents/content/factor-07-contact-humans-with-tools.md`

### 8. Own your control flow：关键路径确定性接管
- DSH：高频失败任务改成确定性 DAG；显式编码步骤依赖、重试、审批、压缩、超时与退出条件，仅把开放判断留给模型。
- 原文：`vendor/12-factor-agents/content/factor-08-own-your-control-flow.md`

### 9. 压缩错误进上下文：给自愈信息，不给噪声
- DSH：错误压成「命令/操作 + exit code + 首个关键报错 + 已试方案 + 下一步」；同一方法最多约 3 次，随后换路或结构化升级。
- 原文：`vendor/12-factor-agents/content/factor-09-compact-errors.md`

### 10. 小而专注的 agent：拆分职责与上下文
- DSH：用 `subagent` 拆独立研究/实现/审查，brief 自包含并限定产物与写入范围；每支聚焦约 3–10 步，由主 agent 集成和验收。
- 原文：`vendor/12-factor-agents/content/factor-10-small-focused-agents.md`

### 11. 从任何地方触发：在事件所在地接上 agent
- DSH：定时/跨会话需求用 `schedule_create`，按语义选 `this_session / new_once / new`；其他渠道接匹配的 MCP/技能，输入统一为完整任务 prompt。
- 原文：`vendor/12-factor-agents/content/factor-11-trigger-from-anywhere.md`

### 12. 无状态 reducer：状态 + 事件 → 下一状态 + 意图
- DSH：长流程用 append-only JSONL 记录事件，以无会话内存的确定性脚本重放状态并产出下一结构化意图；执行结果再追加为事件。
- 原文：`vendor/12-factor-agents/content/factor-12-stateless-reducer.md`

## 按症状快速选则

- 成功率低：4 → 8 → 9；先结构化边界，再确定性接管，最后压缩错误自愈。
- 长任务跑偏：3 → 10 → 12；先减负，再拆焦点，最后显式状态重放。
- 多智能体编排：1 → 5 → 6 → 10；统一意图、状态、控制面与子任务边界。
- 上下文膨胀：2 → 3 → 9；短提示模板、按需检索、错误摘要。
- 验收缺失：1 → 4 → 8；在 DAG 末尾加入确定性测试与证据门槛。
- 需审批/等待/外部触发：6 → 7 → 11；保存恢复点，结构化询问，事件唤醒。

## 最小验收

交付前检查：每步有结构化输入输出；状态可恢复；错误有重试上限；子 agent 边界清楚；测试命令及输出已记录；上下文只含当前决策所需证据。
