# TODO — Morchella AI Scientist

> 优先级：P0 立即 / P1 本周 / P2 计划中。完成后打勾并在 daily_report 登记。

## P0 — 立即
- [x] 轻量科学栈已装：scipy 1.17.1 / scikit-learn 1.9.0 / xgboost 3.2.0 / shap 0.51.0
- [ ] torch / transformers 暂缓 —— **待数据规模确认后再决定是否上深度学习**
- [ ] 确认原始数据来源与格式（干燥动力学 / HS-SPME-GC-MS / LC-MS）—— **待用户提供**
- [x] 挥发物平台决策：无 GC-IMS → HS-SPME-GC-MS 替代（decision_volatile_platform）
- [x] 启动 Literature Agent，PubMed 首轮检索完成（16+ 篇题录）

## P1 — 本周
- [x] 文献矩阵 `literature/literature_matrix.md`（12 篇高相关）
- [x] 机会清单 `literature/opportunity_list.md`（O1–O4）
- [ ] 扩检索：Web of Science / Scopus / bioRxiv 补 PubMed 未覆盖的食品工程文献
- [ ] 精读 2 篇最近文献全文（Yi 2025、Li 2023）→ 回补矩阵 ⚠标注项
- [ ] Gap Discovery：凝练 1 个主攻空白 → PI 评审
- [ ] 配置 Zotero / Obsidian 同步

## P2 — 计划中
- [ ] Hypothesis Agent：主假设 + 机制模型（代谢通路→挥发物）
- [ ] Experiment Agent：反向实验设计 + 样本量
- [ ] 数据预处理流水线脚手架（scripts/preprocess_*.py）
- [ ] 模型基线脚手架（scripts/train_baseline.py — LR/RF/XGBoost）
- [ ] Figure Agent：5 图故事线草图

## 阻塞 / 待确认（需用户）
- [ ] **是否已有实测数据？** 还是需从头采集？（决定进「数据分析」还是继续「文献→假设」）
- [ ] 计算资源：本地 GPU / 远程（Modal/SSH）？（决定 torch 是否安装）
- [ ] Zotero 库路径 / Obsidian vault 路径
