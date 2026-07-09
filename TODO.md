# TODO — Morchella AI Scientist

> 优先级：P0 立即 / P1 本周 / P2 计划中。完成后打勾并在 daily_report 登记。

## P0 — 立即
- [ ] 补齐 Python 科学栈：`pip install scipy scikit-learn xgboost shap torch transformers`
- [ ] 确认原始数据来源与格式（干燥动力学 / GC-IMS / LC-MS）
- [ ] 启动 Literature Agent，检索核心文献（目标 ≥40 篇）

## P1 — 本周
- [ ] 建立文献矩阵 `literature/literature_matrix.md`
- [ ] 配置 Zotero 与 Obsidian（知识图谱同步）
- [ ] Gap Discovery：产出 2–3 个候选研究空白 → PI 评审

## P2 — 计划中
- [ ] Hypothesis Agent：主假设 + 机制模型
- [ ] Experiment Agent：反向实验设计 + 样本量
- [ ] 数据预处理流水线脚手架（scripts/preprocess_*.py）
- [ ] 模型基线脚手架（scripts/train_baseline.py）
- [ ] Figure Agent：5 图故事线草图

## 阻塞 / 待确认
- [ ] 是否已有实测数据？还是需从头采集？（影响 Phase 3 排期）
- [ ] 计算资源：本地 GPU / 远程（Modal/SSH）？
- [ ] Zotero 库路径 / Obsidian vault 路径
