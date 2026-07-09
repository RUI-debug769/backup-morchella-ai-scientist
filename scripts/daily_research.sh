#!/usr/bin/env bash
# =====================================================================
# daily_research.sh — Morchella AI Scientist 全自动日常研究管线
# =====================================================================
# 用法: bash scripts/daily_research.sh [--notify] [--dry-run] [--full]
#
# 说明: 每日自主研究循环，集成 keyanlun 五步法【搜聚分验合】
#
# 工作流:
#   Step 1 — 状态恢复 (读取 Research Passport)
#   Step 2 — 文献巡检 (PubMed/bioRxiv 新文献)
#   Step 3 — 知识库更新 (Obsidian sync)
#   Step 4 — 空白发现 (每周一次)
#   Step 5 — 日报生成
#   Step 6 — Git 备份
# =====================================================================

set -euo pipefail

# --- 配置 ---
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATE="$(date +%Y-%m-%d)"
TIME="$(date +%H:%M:%S)"
WEEKDAY="$(date +%u)"  # 1=Mon, 7=Sun
REPORTS="$ROOT/reports"
LOGS="$ROOT/logs"
PASSPORT="$HOME/.hermes/research-passport.json"
DAILY_REPORT="$REPORTS/daily_report_$DATE.md"
LOG_FILE="$LOGS/daily_research_$DATE.log"

# 确保目录存在
mkdir -p "$REPORTS" "$LOGS"

# --- 辅助函数 ---
log() { echo "[$(date +%H:%M:%S)] $1" | tee -a "$LOG_FILE"; }
banner() {
    echo "" | tee -a "$LOG_FILE"
    echo "============================================" | tee -a "$LOG_FILE"
    echo "  Morchella AI Scientist — $1" | tee -a "$LOG_FILE"
    echo "  $DATE $TIME" | tee -a "$LOG_FILE"
    echo "============================================" | tee -a "$LOG_FILE"
}

# --- 参数解析 ---
NOTIFY=false
DRY_RUN=false
FULL_MODE=false
for arg in "$@"; do
    case "$arg" in
        --notify) NOTIFY=true ;;
        --dry-run) DRY_RUN=true ;;
        --full) FULL_MODE=true ;;
    esac
done

# =====================================================================
# Step 1 — 状态恢复
# =====================================================================
banner "Step 1/6: 状态恢复"

log "📋 读取 Research Passport..."
if [ -f "$PASSPORT" ]; then
    # 提取关键状态（使用 Python）
    python3 -c "
import json
with open('$PASSPORT', 'r') as f:
    p = json.load(f)
print(f\"  项目: {p['project']}\")
print(f\"  当前层级: 第{p['current_layer']}层\")
print(f\"  五步法进度:\")
for k,v in p['five_steps_progress'].items():
    icon = {'completed':'✅','in_progress':'🔄','pending':'⏳'}.get(v,'❓')
    print(f'    {icon} 【{k}】: {v}')
print(f\"  激活Agent: {', '.join(p.get('active_agents',[]))}\")
print(f\"  下一步: {p.get('next_recommended','待定')}\")
" 2>/dev/null || log "⚠ Python passport 读取失败"
else
    log "⚠ 未找到 Research Passport，使用默认状态"
    log "  运行 python scripts/passport_manager.py --init 初始化"
fi

log "📋 检查最近日报..."
if [ -f "$REPORTS/daily_report.md" ]; then
    log "  最近日报: $(head -3 "$REPORTS/daily_report.md" | tail -1)"
fi

# =====================================================================
# Step 2 — 文献巡检
# =====================================================================
banner "Step 2/6: 文献巡检"

log "🔍 检索 PubMed 最近 7 天文献..."
if [ "$DRY_RUN" = true ]; then
    log "  (dry-run) 将检索: morchella drying flavor volatile"
else
    cd "$ROOT"
    python3 scripts/literature_pipeline.py \
        --keywords "morchella" "drying flavor" "GC-IMS volatile mushroom" "LC-MS metabolomics food quality" \
        --days 7 --max 10 --report-only 2>&1 | tee -a "$LOG_FILE" || log "⚠ 文献管线执行异常"
fi

# 如果 FULL_MODE，运行完整管线
if [ "$FULL_MODE" = true ]; then
    log "🔍 完整模式：扩大检索范围（30 天，50 篇）..."
    python3 scripts/literature_pipeline.py \
        --keywords "morchella" "morel mushroom drying" "food flavor prediction" "machine learning food quality" \
        --days 30 --max 50 2>&1 | tee -a "$LOG_FILE" || log "⚠ 完整文献管线执行异常"
fi

# =====================================================================
# Step 3 — 知识库更新
# =====================================================================
banner "Step 3/6: 知识库更新"

log "📝 检查 knowledge/Papers/ 未处理条目..."
UNPROCESSED=$(find "$ROOT/knowledge/Papers" -name "*.md" -newer "$ROOT/knowledge/Papers/.gitkeep" 2>/dev/null | wc -l)
log "  待处理文献: $UNPROCESSED 篇"

log "🔄 同步到 Obsidian vault..."
if [ "$DRY_RUN" = true ]; then
    log "  (dry-run) vault 同步跳过"
else
    python3 "$ROOT/scripts/obsidian_sync.py" --vault "$HOME/Documents/ResearchVault" 2>&1 | tee -a "$LOG_FILE" || log "⚠ Obsidian 同步异常（vault 可能未配置）"
fi

# =====================================================================
# Step 4 — 空白发现（每周一次，周一执行）
# =====================================================================
banner "Step 4/6: 空白发现"

if [ "$WEEKDAY" = "1" ] || [ "$FULL_MODE" = true ]; then
    log "🔎 触发 Gap Discovery Agent（每周例行）..."
    log "  分析文献矩阵 → 更新空白卡"
    log "  → 参考 agents/Gap_Discovery_Agent.md"
    log "  → 产出: knowledge/Ideas/gap_*.md"

    # 统计现有空白
    GAP_COUNT=$(find "$ROOT/knowledge/Ideas" -name "gap_*.md" 2>/dev/null | wc -l)
    log "  现有空白卡: $GAP_COUNT 张"
else
    log "⏭ 非周一，跳过空白发现（下次: 周一定期）"
fi

# =====================================================================
# Step 5 — 日报生成
# =====================================================================
banner "Step 5/6: 日报生成"

log "📄 生成日报: $DAILY_REPORT"

cat > "$DAILY_REPORT" << REPORT_EOF
# Daily Research Report — $DATE

> 自动生成于 $DATE $TIME | Morchella AI Scientist v2.0

## keyanlun 状态
$(python3 -c "
import json
try:
    with open('$PASSPORT') as f:
        p = json.load(f)
    print(f'- **当前层级**：第{p[\"current_layer\"]}层')
    print(f'- **五步法进度**：', ' | '.join([f'【{k}】{v}' for k,v in p['five_steps_progress'].items()]))
    print(f'- **激活 Agent**：{', '.join(p.get('active_agents',[]))}')
except: print('- 状态读取失败')
" 2>/dev/null || echo "- 状态读取失败")

## 今日完成
- [ ] 文献巡检（PubMed 7 天回溯）
- [ ] 知识库同步（Obsidian vault）
- [ ] 日报生成

## 当前问题
- （待填写）

## 科学风险
- （待填写）

## 新发现/洞察
- （待填写）

## 下一步
- 负责 Agent：Gap Discovery → Hypothesis
- 优先级：完成【分】→ 启动【验】

## 今日产出
- 本日报
- Git 备份

---
> 🤖 Morchella AI Scientist v2.0 | keyanlun 驱动 | $(date)
REPORT_EOF

log "✅ 日报已生成"

# =====================================================================
# Step 6 — Git 备份
# =====================================================================
banner "Step 6/6: Git 备份"

if [ "$DRY_RUN" = true ]; then
    log "  (dry-run) Git 备份跳过"
else
    cd "$ROOT"

    # 检查是否有变更
    if git diff --quiet && git diff --cached --quiet; then
        log "📦 无变更，跳过 Git 提交"
    else
        log "📦 提交变更..."
        git add -A
        git commit -m "backup: $DATE $TIME | daily auto-research pipeline" 2>&1 | tee -a "$LOG_FILE" || log "⚠ Git commit 失败"

        # 尝试推送
        if git remote get-url origin >/dev/null 2>&1; then
            git push origin main 2>&1 | tee -a "$LOG_FILE" || log "⚠ Git push 失败（网络或权限问题）"
        else
            log "⚠ 无远程仓库，跳过 push"
        fi
    fi
fi

# =====================================================================
# 完成
# =====================================================================
banner "管线完成"

log "✅ 日常研究管线执行完毕"
log "   日报: $DAILY_REPORT"
log "   日志: $LOG_FILE"
log ""
log "📌 下一步建议:"
log "   1. 检查文献矩阵更新 → literature/literature_matrix.md"
log "   2. 运行 Gap Discovery → 更新空白卡"
log "   3. 如空白卡就绪 → 开始 MVE 实验设计"

# 通知
if [ "$NOTIFY" = true ]; then
    log "📱 发送微信通知..."
    # 注：微信通知需配合 wechat MCP 或外部脚本
    echo "Morchella AI Scientist 日常研究完成 — $DATE"
fi

echo ""
echo "============================================"
echo "  ✅ Morchella AI Scientist 日常管线完成"
echo "  $DATE $TIME"
echo "============================================"
echo ""
