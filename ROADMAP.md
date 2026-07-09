# ROADMAP — Morchella AI Scientist 研究路线图

> 主科学问题：干燥如何调控代谢转化与挥发性风味演化？AI 如何预测风味品质动态？
> 目标期刊：Food Chemistry / Computers and Electronics in Agriculture

---

## Phase 0 — 系统初始化 ✅
- [x] 搭建实验室目录与 12 Agent
- [x] CLAUDE.md 宪法 + 工作流 + 自动化脚本
- [ ] 补齐 Python 科学栈（scipy/sklearn/xgboost/shap/torch/transformers）
- [ ] 配置 Zotero / Obsidian MCP

## Phase 1 — 文献与空白（第 1–3 周）
- [x] 首轮文献矩阵（12 篇，PubMed 真实检索）— 待补 WoS/Scopus 至 ≥40 篇
- [x] 机会清单 O1–O4
- [x] PI 评审选定主攻空白（gap_multimodal_dynamic_flavor，判 GO）

## Phase 2 — 假设与实验设计（第 3–5 周）
- [x] 主假设 H1/H0 + 5 通路机制模型
- [x] 反向设计实验（因素/水平/采样/测量/重复/对照）
- [x] 样本量估算（72–108 组）
- [ ] 用户/导师评审实验方案 → 定稿

## Phase 3 — 数据采集与分析（第 5–10 周）
- [ ] 干燥动力学 + HS-SPME-GC-MS + LC-MS 数据入库 `data/raw`（无 GC-IMS，见 decision_volatile_platform）
- [ ] 预处理（基线校正/峰对齐/归一化）→ `data/processed`
- [ ] EDA + 多元统计（PCA/PLS-DA/火山图）
- **分层 MVE**：Tier-1（动力学+LC-MS+AI）先立住 → Tier-2 加 GC-MS 挥发物机制闭环

## Phase 4 — AI 建模（第 8–12 周）
- [ ] Baseline（LR/RF/XGBoost）
- [ ] Advanced（CNN/LSTM/Transformer 多模态融合）
- [ ] 评估 R²/RMSE/MAE + 泄漏/过拟合诊断
- [ ] 单模态 vs 多模态增益

## Phase 5 — 机制解释（第 11–13 周）
- [ ] SHAP + 相关网络
- [ ] 特征→化合物→通路映射
- [ ] 与假设闭环验证

## Phase 6 — 图表与写作（第 13–16 周）
- [ ] 5 张发表级图（framework/workflow/chemical/model/mechanism）
- [ ] IMRaD 手稿全文

## Phase 7 — 审稿与投稿（第 16–18 周）
- [ ] Reviewer Agent 内审 → 修订
- [ ] 引用校验 + 格式转换 + 投稿

---

## 决策排序（每次选型套用）
1. 科学创新性 → 2. 发表概率 → 3. 数据可得性 → 4. 可行性 → 5. 长期价值
