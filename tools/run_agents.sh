#!/usr/bin/env bash
# 依次让 Claude Code 无头运行 experimental/tasks/ 里的仿色任务；用法：tools/run_agents.sh hido liamwong kawauchi
# 先把 darktable MCP 通过 tools/trace_proxy.py 接入 Claude Code（见 tools/README.md）。
ROOT="$(cd "$(dirname "$0")/.." && pwd)/experimental"
for t in "$@"; do
  echo "=== $t $(date +%T)"
  CG_TASK="$t" claude -p "$(cat "$ROOT/tasks/$t/instruction.md")" \
    --allowedTools "mcp__darktable__render,mcp__darktable__module_schema,mcp__darktable__list_modules,mcp__darktable__image_stats,Read,Write" \
    --output-format text > "$ROOT/tasks/$t/agent_output.txt" 2>&1
  echo "=== $t done $(date +%T) exit=$?"
done
