#!/usr/bin/env bash
# =====================================================================
# research_ai.sh — Morchella AI Scientist v2.0 自动化工作流入口
# =====================================================================
# 用法: bash scripts/research_ai.sh <command>
#
# keyanlun 五步法命令:
#   search     — 【搜】文献检索
#   collect    — 【聚】知识组织
#   classify   — 【分】空白发现 + 分组
#   validate   — 【验】假设验证 + MVE
#   synthesize — 【合】图表 + 论文整合
#
# 传统 Agent 命令:
#   literature — 文献 Agent
#   gap        — 空白发现 Agent
#   hypothesis — 假设生成 Agent
#   experiment — 实验设计 Agent
#   data       — 数据分析 Agent
#   model      — ML 建模 Agent
#   xai        — 可解释 AI Agent
#   figure     — 图表 Agent
#   write      — 写作 Agent
#   review     — 审稿 Agent
#
# 管理命令:
#   daily      — 日常自动化管线
#   weekly     — 周报
#   passport   — 查看科研护照
#   status     — 项目状态总览
# =====================================================================

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENTS="$ROOT/agents"
REPORTS="$ROOT/reports"
DATE="$(date +%Y-%m-%d)"

banner() {
    echo ""
    echo "=============================================="
    echo "  Morchella AI Scientist v2.0 — $1"
    echo "  keyanlun 驱动 | $DATE"
    echo "=============================================="
}

show_agent_instruction() {
    local agent_file="$AGENTS/$1"
    if [ -f "$agent_file" ]; then
        echo ""
        echo "📄 加载 Agent: $agent_file"
        echo "---"
        head -50 "$agent_file"
        echo "..."
        echo "---"
        echo "📌 请按 Agent 定义的输出格式产出，完成后更新 Research Passport。"
    else
        echo "⚠ Agent 文件不存在: $agent_file"
        echo "  请先创建该 Agent 定义文件。"
    fi
}

case "${1:-help}" in
  # === keyanlun 五步法命令 ===
  search|sou)
    banner "【搜】文献检索"
    echo "keyanlun 定位: 五步法第1步"
    echo "任务: 多源检索 → 去重 → 结构化抽取"
    echo "产出: knowledge/Papers/*.md, literature/literature_matrix.md"
    echo ""
    echo "执行: python scripts/literature_pipeline.py --days 30 --max 50"
    echo "或: 加载 agents/Literature_Agent.md 手动检索"
    ;;

  collect|ju)
    banner "【聚】知识组织"
    echo "keyanlun 定位: 五步法第2步"
    echo "任务: 导入文献管理工具 → 去重 → 构建目标文献库"
    echo "产出: 完整的 knowledge/Papers/ + Zotero 同步"
    echo ""
    echo "执行: python scripts/obsidian_sync.py"
    ;;

  classify|fen)
    banner "【分】空白发现 + 分组"
    echo "keyanlun 定位: 五步法第3步 — 从文献分组中发现空白"
    show_agent_instruction "Gap_Discovery_Agent.md"
    ;;

  validate|yan)
    banner "【验】假设验证 + MVE"
    echo "keyanlun 定位: 五步法第4步 — 最小可行验证"
    echo "任务: 设计 MVE → 执行先导实验 → Go/No-Go 判断"
    show_agent_instruction "Experiment_Agent.md"
    ;;

  synthesize|he)
    banner "【合】图表 + 论文整合"
    echo "keyanlun 定位: 五步法第5步 — 合.图 + 合.文"
    echo "先运行合.图（Figure Agent）→ 再运行合.文（Writer Agent）"
    echo ""
    echo "执行顺序:"
    echo "  1. bash scripts/research_ai.sh figure"
    echo "  2. bash scripts/research_ai.sh write"
    ;;

  # === 传统 Agent 命令 ===
  literature|lit)
    banner "Literature Agent"
    show_agent_instruction "Literature_Agent.md"
    ;;

  gap)
    banner "Gap Discovery Agent"
    show_agent_instruction "Gap_Discovery_Agent.md"
    ;;

  hypothesis|hyp)
    banner "Hypothesis Agent"
    show_agent_instruction "Hypothesis_Agent.md"
    ;;

  experiment|exp)
    banner "Experiment Agent"
    show_agent_instruction "Experiment_Agent.md"
    ;;

  data|eda)
    banner "Data Scientist Agent"
    show_agent_instruction "DataScientist_Agent.md"
    ;;

  model|ml)
    banner "ML Engineer Agent"
    show_agent_instruction "ML_Engineer_Agent.md"
    ;;

  xai|explain)
    banner "XAI Agent"
    show_agent_instruction "XAI_Agent.md"
    ;;

  figure|fig)
    banner "Figure Agent"
    show_agent_instruction "Figure_Agent.md"
    ;;

  write|writer)
    banner "Writer Agent"
    show_agent_instruction "Writer_Agent.md"
    ;;

  review|rev)
    banner "Reviewer Agent"
    show_agent_instruction "Reviewer_Agent.md"
    ;;

  idea|discover)
    banner "Idea Discovery Agent"
    show_agent_instruction "Idea_Discovery_Agent.md"
    ;;

  # === 管理命令 ===
  daily)
    banner "日常自动化管线"
    echo "执行: bash scripts/daily_research.sh"
    echo ""
    bash "$ROOT/scripts/daily_research.sh" "${@:2}"
    ;;

  weekly)
    banner "Weekly Report"
    echo "加载: $AGENTS/Project_Manager_Agent.md"
    echo "任务: 汇总本周进度 → 生成周报"
    echo "产出: $REPORTS/weekly_$DATE.md"
    ;;

  passport|pass)
    banner "Research Passport 科研护照"
    python3 "$ROOT/scripts/passport_manager.py" --show 2>/dev/null || echo "⚠ 护照未初始化。运行: python scripts/passport_manager.py --init"
    ;;

  status|st)
    banner "项目状态总览"
    echo ""
    echo "📋 项目: Morchella AI Scientist v2.0"
    echo "📅 日期: $DATE"
    echo ""
    python3 "$ROOT/scripts/passport_manager.py" --show 2>/dev/null || echo "⚠ 护照未初始化"
    echo ""
    echo "📁 关键文件:"
    echo "   CLAUDE.md — 项目宪法"
    echo "   agents/   — $(ls "$AGENTS"/*.md 2>/dev/null | wc -l) 个 Agent"
    echo "   knowledge/Papers/ — $(find "$ROOT/knowledge/Papers" -name '*.md' 2>/dev/null | wc -l) 篇文献笔记"
    echo "   literature/ — $(find "$ROOT/literature" -name '*.md' 2>/dev/null | wc -l) 个文件"
    echo "   scripts/   — $(find "$ROOT/scripts" -name '*.py' -o -name '*.sh' 2>/dev/null | wc -l) 个脚本"
    ;;

  # === 帮助 ===
  help|*)
    banner "帮助"
    echo ""
    echo "🔬 Morchella AI Scientist v2.0 — keyanlun 五步法驱动"
    echo ""
    echo "=== keyanlun 五步法 ==="
    echo "  search      【搜】文献检索"
    echo "  collect     【聚】知识组织"
    echo "  classify    【分】空白发现 + 分组"
    echo "  validate    【验】假设验证 + MVE"
    echo "  synthesize  【合】图表 + 论文整合"
    echo ""
    echo "=== Agent 单步 ==="
    echo "  literature  文献 Agent"
    echo "  gap         空白发现"
    echo "  hypothesis  假设生成"
    echo "  idea        研究机会发现"
    echo "  experiment  实验设计"
    echo "  data        数据分析"
    echo "  model       ML 建模"
    echo "  xai         XAI 解释"
    echo "  figure      图表"
    echo "  write       论文写作"
    echo "  review      模拟审稿"
    echo ""
    echo "=== 管理 ==="
    echo "  daily       日常自动化管线"
    echo "  weekly      周报生成"
    echo "  passport    查看科研护照"
    echo "  status      项目状态总览"
    echo ""
    echo "=== 高级 ==="
    echo "  bash scripts/daily_research.sh        完整日常管线"
    echo "  bash scripts/daily_research.sh --full 完整模式（扩大检索）"
    echo "  python scripts/passport_manager.py --init  初始化护照"
    echo "  python scripts/literature_pipeline.py      文献获取"
    ;;
esac
