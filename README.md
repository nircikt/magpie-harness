# magpie-harness-skills

DeepSeek Harness / magpie 平台运行与长任务纪律技能合集。

## 技能

- `skills/install-dsh-image-gen/`
- `skills/mission-control/`
- `skills/harness-perf-audit/`
- `skills/hindsight-coding-agent/`
- `skills/hindsight-coding-agent-setup/`
- `skills/twelve-factor-agents/`

## 安装到 DSH / magpie

```powershell
git clone https://github.com/nircikt/magpie-harness-skills.git
cd magpie-harness-skills
Get-ChildItem skills -Directory | ForEach-Object { Copy-Item -Recurse $_.FullName <DSH_HOME>\skills\ }
```
