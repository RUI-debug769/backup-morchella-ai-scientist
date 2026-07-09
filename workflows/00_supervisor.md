# 00 — Supervisor 全局调度工作流

## 目标
每次会话启动时自动执行，恢复研究上下文，分派任务，追踪产出。

## 调度架构

```
                    Supervisor Agent
                          |
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   【搜】【聚】        【分】【验】        【合】
        │                 │                 │
   Literature        Gap Discovery      Figure
   (文献检索)        Hypothesis         Writer
                     Experiment         Reviewer
                     Data Scientist     XAI
                     ML Engineer
                     Idea Discovery
                          │
                    Project Manager
                    (进度追踪 + 日报)
```

## 启动流程

### 每次会话开始时
```
1. 读取 Research Passport (~/.hermes/research-passport.json)
   → 当前层级 + 五步法进度 + 激活的 Agent

2. 读取最近日报 (reports/daily_report_*.md)
   → 昨日产出 + 待解决问题

3. 检查交接文档 (knowledge/Handoffs/)
   → 是否有未完成的 Agent 交接

4. 确定今日任务优先级
   → 激活对应 Agent
```

## Agent 调度矩阵

| 阶段 | 触发条件 | 激活 Agent | 产出要求 |
|------|---------|-----------|---------|
| 每日 | 每天自动 | Literature | 新文献检测 |
| 每周 | 周一 | Gap Discovery + Idea Discovery | 空白更新 + Top-3 Idea |
| 【分】完成 | Gap 卡 >= 4 | Hypothesis | 生成假设卡 |
| 【分】→【验】 | 假设卡 >= 2 | Experiment + PI | MVE 方案 |
| 数据就绪 | 实验数据采集完毕 | Data Scientist | EDA + 统计报告 |
| EDA 完成 | 数据预处理完毕 | ML Engineer | 模型训练 + 评估 |
| 模型就绪 | 模型训练完成 | XAI | SHAP 解释 + 机制洞察 |
| XAI 完成 | 机制洞察就绪 | Figure | 图表生成 |
| 图表就绪 | 7 张图完成 | Writer | 手稿撰写 |
| 初稿完成 | 手稿分节完成 | Reviewer | 模拟审稿 |
| 全部完成 | 审稿修改完成 | Project Manager | 投稿准备 |

## Token 预算管理

| 任务类型 | 估算 Token | Agent 数 |
|---------|-----------|---------|
| 日常巡检 | 5K-10K | 1 (Literature) |
| 空白发现 | 15K-25K | 2 (Gap + Idea) |
| MVE 设计 | 10K-15K | 2 (Experiment + PI) |
| 数据分析 | 20K-40K | 1-2 (Data + ML) |
| 图表生成 | 10K-20K | 1 (Figure) |
| 论文写作 | 30K-60K | 1 (Writer) |
| 完整管线 | 100K-200K | 全部 14 Agent |

## 质量门控

每个 Agent 产出必须通过以下检查才能交接：

```
□ 产出文件位于正确目录
□ 格式符合 Agent 规范
□ 引用/数据可溯源
□ 不确定性已标注
□ 与上游 Agent 产出一致
□ Supervisor 校验通过
```

## 交接文档位置
`knowledge/Handoffs/<上游Agent>_to_<下游Agent>_<日期>.md`
