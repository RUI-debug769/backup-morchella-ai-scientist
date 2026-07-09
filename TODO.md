# TODO — Morchella AI Scientist v2.0

> 优先级：P0（阻塞） > P1（本周） > P2（两周内） > P3（远期）
> 更新：2026-07-09 | keyanlun 驱动

## P0 — 立即（阻塞后续工作）

- [x] ~~Agent 文件补全（Gap / Experiment / Data / XAI / Figure / Writer）~~ ✅ v2.0
- [x] ~~CLAUDE.md 升级（融入 keyanlun 七层模型+五步法）~~ ✅ v2.0
- [x] ~~文献自动化管线（literature_pipeline.py）~~ ✅ v2.0
- [x] ~~Research Passport 初始化~~ ✅ v2.0
- [x] ~~日常自动化管线（daily_research.sh）~~ ✅ v2.0
- [x] ~~轻量科学栈~~ ✅ scipy / sklearn / xgboost / shap 已装
- [ ] torch / transformers 暂缓 —— **待数据规模确认后再决定**
- [ ] **确认原始数据来源与格式**（干燥动力学 / HS-SPME-GC-MS / LC-MS）—— **待用户提供**
- [ ] **Zotero 集成**：确认 Zotero 数据目录 + Better BibTeX 配置
- [ ] **Obsidian vault 定位**：确认 vault 路径 + 首次同步测试

## P1 — 本周

- [x] 文献矩阵 `literature/literature_matrix.md`（12 篇高相关）
- [x] 机会清单 `literature/opportunity_list.md`（O1–O4）
- [x] v2.0 系统部署 ✅
- [ ] Gap Discovery 正式运行：生成 G01-G04 空白卡（`knowledge/Ideas/gap_*.md`）
- [ ] 精读 2 篇最相关文献全文（Yi 2025、Li 2023）→ 回补矩阵
- [ ] 扩检索：Web of Science / Scopus / bioRxiv 补 PubMed 未覆盖
- [ ] Hypothesis Agent：为主空白生成假设卡
- [ ] Idea Discovery 评分排序：选出 Top-1 Idea

## P2 — 两周内

- [ ] MVE 方案细化：Phase 1 先导实验操作流程
- [ ] 配置 Windows Task Scheduler 每日 02:00 触发 daily_research.sh
- [ ] 建立 GitHub 远程仓库：`backup-morchella-ai-scientist`
- [ ] 微信通知集成：日报完成后推送
- [ ] 知识图谱首次构建：概念间 [[双链]] 连接
- [ ] 数据预处理流水线脚手架（scripts/preprocess_*.py）
- [ ] 模型基线脚手架（scripts/train_baseline.py — LR/RF/XGBoost）
- [ ] Figure Agent：7 图故事线草图

## P3 — 远期

- [ ] 真实实验数据采集（Phase 1 MVE）
- [ ] ML 基线模型训练 + 评估
- [ ] XAI 机制解释
- [ ] 第一篇论文初稿
- [ ] 投稿 Food Chemistry / CEA

## 阻塞 / 待确认（需用户）

- [ ] **是否已有实测数据？** 还是需从头采集？（决定进「数据分析」还是继续「文献→假设」）
- [ ] 计算资源：本地 GPU / 远程（Modal/SSH）？（决定 torch 是否安装）
- [ ] Zotero 库路径 / Obsidian vault 路径

---

## keyanlun 下一步行动

```
当前层级：第2层（开题/找idea）
五步法：【搜】✅ →【聚】✅ →【分】🔄 →【验】⏳ →【合】⏳

下一步：
  1. 运行 Gap Discovery → 生成 G01-G04 空白卡
  2. 运行 Hypothesis → 为每个空白生成假设
  3. 运行 Idea Discovery → 评分排序选出 Top-1
  4. 进入【验】→ 设计 MVE 先导实验

命令入口：
  bash scripts/research_ai.sh classify   # 空白发现
  bash scripts/research_ai.sh hypothesis # 假设生成
  bash scripts/research_ai.sh idea       # 机会发现
  bash scripts/research_ai.sh validate   # MVE 验证
```
