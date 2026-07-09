# 任务一：交错处理的 DGP 设计

## 目标

设计并实现灵活的交错处理数据生成过程（Data Generating Process, DGP），支持系统性地变化关键参数以评估不同方法的性能。

## 理论背景

### 潜在结果框架

考虑面板数据 $(i = 1, ..., N; t = 1, ..., T)$：

- 处理时点：$G_i \in \mathcal{G} \subseteq \{2, ..., T, \infty\}$
  - $G_i = \infty$：从未处理（never-treated）
  - $G_i = t$：个体 $i$ 在时期 $t$ 首次接受处理
- 处理指示变量：$D_{it} = \mathbf{1}\{t \geq G_i\}$
- 潜在结果：$Y_{it}(g)$ 表示若个体 $i$ 在处理时点 $g$ 接受处理的潜在结果
- 观测结果：$Y_{it} = Y_{it}(G_i)$

### 结果方程

$$Y_{it}(0) = \alpha_i + \lambda_t + X_{it}\beta + \varepsilon_{it}$$

$$Y_{it}(g) = Y_{it}(0) + \tau_{it}(g)$$

其中 $\tau_{it}(g)$ 是处理效应，支持以下形式：
- **静态同质**：$\tau_{it}(g) = \tau$
- **静态异质**（按组）：$\tau_{it}(g) = \tau_g$
- **动态同质**（事件时间）：$\tau_{it}(g) = \tau_{e}$，其中 $e = t - g$
- **动态异质**：$\tau_{it}(g) = \tau_{e,g}$ 或 $\tau_{it}(g) = \tau_e \cdot f(X_i)$

### 处理分配机制

$$P(G_i = g | X_i, \alpha_i) = f(\gamma X_i + \delta \alpha_i)$$

- $\delta = 0$：仅基于可观测变量的选择
- $\gamma = 0$：仅基于不可观测固定效应的选择
- 两者均非零：混合选择

## 实现计划

### DGP 参数空间

| 参数 | 说明 | 默认值 |
|------|------|--------|
| N | 个体数 | 500 |
| T | 时期数 | 10 |
| K | 处理队列数 | 3 |
| p_never | 从未处理组比例 | 0.2 |
| sigma_alpha | 个体固定效应标准差 | 1 |
| sigma_eps | 误差项标准差 | 0.5 |
| beta | 协变量系数 | [0.5, -0.3] |
| tau_base | 基础处理效应 | 0.3 |
| het_level | 异质性水平 | medium |
| selection | 选择机制类型 | observable |

### 输出内容

1. DGP 实现函数
2. 参数敏感性分析脚本
3. 示例数据集的描述性统计
4. 可视化：处理时序分布、协变量平衡性检验

## 文件结构

```
task1_dgp/
├── README.md           # 本文件
├── code/
│   ├── dgp_core.R      # 核心 DGP 函数
│   ├── dgp_config.R    # 参数配置
│   └── dgp_demo.R      # 演示与可视化
├── output/
│   ├── figures/        # 图表输出
│   └── tables/         # 表格输出
└── notes/
    ├── dgp_derivation.md    # DGP 推导笔记
    └── parameter_notes.md   # 参数选择理由
```

## 依赖

### R
- `data.table` / `dplyr`：数据处理
- `ggplot2`：可视化
- `fixest`：固定效应

### Python
- `pandas` + `numpy`：数据处理
- `matplotlib` + `seaborn`：可视化
- `linearmodels`：面板数据模型

## 验收标准

- [ ] DGP 可以复现文献中常见的交错处理设置
- [ ] 所有参数均可独立调节
- [ ] 生成的数据通过合理性检查（如处理前无处理效应）
- [ ] 代码有完整文档和示例
