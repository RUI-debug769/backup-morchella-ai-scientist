# Workflows — 阶段工作流总览 v2.0

本目录定义研究主链每个阶段的**输入 / 动作 / 产出 / 交接**，供 Agent 与 `scripts/research_ai.sh` 调用。

## 核心架构

```
                    Supervisor（全局调度）
                          |
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   【搜】【聚】        【分】【验】        【合】
```

## keyanlun 五步法 ↔ 工作流映射

| 五步法 | 阶段 | 工作流文件 | 主 Agent | 关键产出 |
|--------|------|-----------|---------|---------|
| — | 全局调度 | `00_supervisor.md` | Supervisor | 状态恢复 + 任务路由 |
| 【搜】 | 文献检索 | `01_literature.md` | Literature | 文献矩阵、机会清单 |
| 【聚】 | 知识组织 | `01_literature.md` | Literature | 结构化笔记 |
| 【分】 | 空白发现 | `02_gap.md` | Gap Discovery | 研究空白卡（G01-G0x） |
| 【分】→【验】 | 假设生成 | `03_hypothesis.md` | Hypothesis | 假设卡 + 机制 |
| 【分】→【验】 | 机会发现 | `03_hypothesis.md` | Idea Discovery | Top-N Idea 评分表 |
| 【验】 | 实验设计 | `04_experiment.md` | Experiment | MVE 方案 + Go/No-Go |
| 【验】 | 数据分析 | `05_data.md` | Data Scientist | EDA + 统计报告 |
| 【验】【合】 | ML 建模 | `06_model.md` | ML Engineer | 基线 vs 高级模型 |
| 【合】 | XAI 解释 | `07_xai.md` | XAI | 机制解释报告 |
| 【合.图】 | 图表 | `08_figure.md` | Figure | 7 张发表级图 |
| 【合.文】 | 写作 | `09_write.md` | Writer | 手稿分节 |
| 【合】 | 审稿 | `10_review.md` | Reviewer | 审稿意见 + 修订 |

## 阶段索引（传统管线）

| 阶段 | 工作流文件 | 主 Agent | 关键产出 |
|------|-----------|---------|---------|
| 全局调度 | `00_supervisor.md` | Supervisor | Agent 调度 + 状态追踪 |
| 文献 | `01_literature.md` | Literature | 文献矩阵、机会清单 |
| 空白 | `02_gap.md` | Gap Discovery | 研究空白卡 |
| 假设 | `03_hypothesis.md` | Hypothesis | 假设卡 + 机制 |
| 实验 | `04_experiment.md` | Experiment | 反向实验设计 |
| 数据 | `05_data.md` | Data Scientist | 清洗+EDA+特征 |
| 建模 | `06_model.md` | ML Engineer | 基线vs高级模型 |
| 解释 | `07_xai.md` | XAI | 机制解释报告 |
| 绘图 | `08_figure.md` | Figure | 7 张发表级图 |
| 写作 | `09_write.md` | Writer | 手稿分节 |
| 审稿 | `10_review.md` | Reviewer | 审稿意见+修订 |

## 交接原则

1. 每阶段产出须落盘到指定目录
2. Agent 间交接通过 `knowledge/Handoffs/` 传递
3. Supervisor 校验产出后方可进入下一阶段
4. Project Manager 在 `reports/daily_report.md` 登记进度
5. 每次交接更新 Research Passport（`~/.hermes/research-passport.json`）

## 自动化入口

```bash
# 完整日常管线
bash scripts/daily_research.sh

# 单步执行
bash scripts/research_ai.sh <command>

# 查看状态
bash scripts/research_ai.sh status
```
