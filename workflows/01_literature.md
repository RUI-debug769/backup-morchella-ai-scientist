# 01 — Literature 工作流

## 目标
系统检索并结构化本项目相关文献，产出可迁移的机会清单。

## 输入
- 主题关键词：Morchella drying / flavor evolution / GC-IMS / LC-MS metabolomics / drying kinetics / interpretable AI food quality

## 动作
1. 多数据库检索（PubMed / WoS / Scopus / Scholar / bioRxiv）
2. 去重 + 精读
3. 对每篇抽取：研究问题/背景/空白/方法/数据集/创新/局限/迁移潜力
4. 构建文献矩阵、趋势图、机会清单

## 调用 skill
`scientific-literature-retrieval`, `literature-search`, `literature-review`, `deep-research`

## 产出（落盘）
- `knowledge/Papers/<citekey>.md`（逐篇）
- `literature/literature_matrix.md`
- `literature/trend_map.md`
- `literature/opportunity_list.md`

## 交接 → 02_gap
将 opportunity_list 交 Gap Discovery Agent。
