#!/usr/bin/env bash
# =====================================================================
# research_ai.sh — Morchella AI Scientist 自动化工作流入口
# 用法: bash scripts/research_ai.sh <command>
# 命令: literature | gap | experiment | model | write | review | weekly
# 说明: 每个命令打印对应阶段的 Agent 指令与产物约定，供 Claude Code 执行。
# =====================================================================

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENTS="$ROOT/agents"
REPORTS="$ROOT/reports"
DATE="$(date +%Y-%m-%d)"

banner() { echo "=============================================="; echo "  Morchella AI Scientist — $1"; echo "=============================================="; }

case "${1:-help}" in
  literature)
    banner "Literature Agent"
    echo "加载: $AGENTS/Literature_Agent.md"
    echo "任务: 多数据库检索 → 结构化抽取 → 文献矩阵/趋势/机会清单"
    echo "产出: knowledge/Papers/*.md, literature/literature_matrix.md"
    ;;
  gap)
    banner "Gap Discovery Agent"
    echo "加载: $AGENTS/Gap_Discovery_Agent.md"
    echo "任务: 从局限中识别研究空白 → 输出空白卡"
    echo "产出: knowledge/Ideas/gap_*.md"
    ;;
  experiment)
    banner "Experiment Agent"
    echo "加载: $AGENTS/Experiment_Agent.md"
    echo "任务: 从目标图反向设计实验"
    echo "产出: knowledge/Experiments/exp_*.md"
    ;;
  model)
    banner "ML Engineer Agent"
    echo "加载: $AGENTS/ML_Engineer_Agent.md"
    echo "任务: 基线 vs 高级模型对照 + 评估 + 诊断"
    echo "产出: models/*, analysis/model_metrics.md"
    ;;
  write)
    banner "Writer Agent"
    echo "加载: $AGENTS/Writer_Agent.md"
    echo "任务: 撰写 SCI 手稿分节 (IMRaD)"
    echo "产出: manuscript/*.md"
    ;;
  review)
    banner "Reviewer Agent"
    echo "加载: $AGENTS/Reviewer_Agent.md"
    echo "任务: 模拟 Food Chemistry 审稿 → 意见 + 修订建议"
    echo "产出: reports/review_$DATE.md"
    ;;
  weekly)
    banner "Weekly Report"
    echo "加载: $AGENTS/Project_Manager_Agent.md"
    echo "任务: 汇总本周进度 → 生成周报"
    echo "产出: $REPORTS/weekly_$DATE.md"
    ;;
  *)
    banner "Help"
    echo "用法: bash scripts/research_ai.sh <command>"
    echo "命令: literature | gap | experiment | model | write | review | weekly"
    ;;
esac
