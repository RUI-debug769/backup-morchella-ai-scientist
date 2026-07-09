# Workflows — 阶段工作流总览

本目录定义研究主链每个阶段的**输入 / 动作 / 产出 / 交接**，供 Agent 与 `scripts/research_ai.sh` 调用。

## 主链
```
literature → gap → hypothesis → experiment → data → model → xai → figure → write → review → publish
```

## 阶段索引
| 阶段 | 工作流文件 | 主 Agent | 关键产出 |
|------|-----------|---------|---------|
| 文献 | `01_literature.md` | Literature | 文献矩阵、机会清单 |
| 空白 | `02_gap.md` | Gap Discovery | 研究空白卡 |
| 假设 | `03_hypothesis.md` | Hypothesis | 假设卡 + 机制 |
| 实验 | `04_experiment.md` | Experiment | 反向实验设计 |
| 数据 | `05_data.md` | Data Scientist | 清洗+EDA+特征 |
| 建模 | `06_model.md` | ML Engineer | 基线vs高级模型 |
| 解释 | `07_xai.md` | XAI | 机制解释报告 |
| 绘图 | `08_figure.md` | Figure | 5 张发表级图 |
| 写作 | `09_write.md` | Writer | 手稿分节 |
| 审稿 | `10_review.md` | Reviewer | 审稿意见+修订 |

## 交接原则
每阶段产出须落盘到指定目录，并由 Project_Manager 在 `reports/daily_report.md` 登记，方能进入下一阶段。
