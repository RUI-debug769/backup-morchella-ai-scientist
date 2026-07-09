# 06 — Model 工作流

## 目标
构建并评估风味品质动态预测模型，基线对照 → 高级模型。

## 输入
- `data/processed/` 特征矩阵（来自 05_data）
- 目标变量：风味品质指标 / 关键挥发物强度 / 含水率相关品质

## 动作
1. 数据划分（时间序列分割，防泄漏）
2. Baseline：Linear/Ridge/Lasso、RandomForest、XGBoost
3. Advanced：CNN、LSTM/GRU、Transformer（多模态融合）
4. 评估：R²、RMSE、MAE + 交叉验证
5. 诊断：过拟合、数据泄漏、泛化
6. 单模态 vs 多模态增益对比

## 调用 skill
`experiment-code`, `data-analysis`, `algorithm-design`；重算力 `remote-compute-modal`/`remote-compute-ssh`

## 产出（落盘）
- `models/<model>_<timestamp>/`（权重+配置）
- `analysis/model_metrics.md`（指标对照表）
- `figures/Figure4_model_performance.*`

## 交接 → 07_xai
将最优模型 + 特征重要性交 XAI Agent。
