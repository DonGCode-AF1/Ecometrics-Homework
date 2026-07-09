# 项目总体设计与方法论

## 研究问题

在交错处理（staggered treatment adoption）的多期 DID 设置中，传统的双向固定效应（TWFE）估计量在有异质性处理效应时可能产生偏误。近年来涌现了大量替代估计量（CSDID、BJS、SA、Gardner、dCDH 等），而匹配方法（PSM、CEM、熵平衡等）常用于预处理协变量以增强平行趋势假设的可信度。

**核心研究问题**：
1. 不同匹配策略与不同现代 DID 估计量的组合，在有限样本下表现如何？
2. 匹配能否缓解某些估计量在特定 DGP 下的偏误？
3. 不同方法的优劣排序是否依赖于 DGP 特征（处理效应异质性程度、选择机制、样本量）？

## 方法论框架

### 数据生成过程（DGP）

考虑如下潜在结果框架：

- $N$ 个个体，$T$ 期
- 处理时点 $G_i \in \{0, 1, ..., T\}$（$G_i = 0$ 表示从未处理，$G_i > T$ 表示样本期后处理）
- 潜在结果：$Y_{it}(g)$，在时点 $t$ 若个体 $i$ 在处理时点 $g$ 接受处理的潜在结果
- 观测结果：$Y_{it} = Y_{it}(G_i)$

处理效应异质性来源：
1. 跨组异质性（不同处理队列的处理效应不同）
2. 跨时异质性（处理效应随时间演变）
3. 组内选择性（高/低潜在结果者更早接受处理）

### 匹配策略

| 方法 | 缩写 | 核心思想 |
|------|------|----------|
| 倾向得分匹配 | PSM | 基于 Logit/Probit 估计倾向得分，按最近邻或核匹配 |
| 粗化精确匹配 | CEM | 将连续协变量离散化后进行精确匹配 |
| 熵平衡 | EB | 通过最大熵权重使处理组和控制组的前处理矩匹配 |
| 协变量平衡倾向得分 | CBPS | 同时优化倾向得分估计和协变量平衡条件 |
| 逆概率加权 | IPW | 基于倾向得分的倒数进行加权 |

### 现代 DID 估计量

| 估计量 | 核心识别策略 |
|--------|-------------|
| CSDID (Callaway & Sant'Anna, 2021) | 分组-时期 ATT，以未处理或尚未处理者为对照组 |
| BJS (Borusyak, Jaravel & Spiess, 2024) | 插补法（Imputation），利用未处理观测估计反事实 |
| SA (Sun & Abraham, 2021) | 事件研究法，以最后处理组或从未处理组为对照 |
| Gardner (2022) | 两阶段 DID：先剔除组别和时期固定效应 |
| dCDH (de Chaisemartin & D'Haultfoeuille, 2020) | 即时处理效应估计，处理组切换比较 |
| Wooldridge (2021) | 扩展 Mundlak 回归（ETWFE） |

## 评估指标

- **偏差（Bias）**：$\mathbb{E}[\hat{\tau} - \tau]$
- **均方根误差（RMSE）**：$\sqrt{\mathbb{E}[(\hat{\tau} - \tau)^2]}$
- **覆盖率（Coverage）**：95% 置信区间包含真值的比例
- **检验功效（Power）**：拒绝零假设 $\tau = 0$ 的比例（当 $\tau \neq 0$ 时）
- **计算时间**

## 参考文献

1. Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-Differences with multiple time periods. *Journal of Econometrics*, 225(2), 200-230.
2. Borusyak, K., Jaravel, X., & Spiess, J. (2024). Revisiting Event Study Designs: Robust and Efficient Estimation. *Review of Economic Studies*, 91(2), 1089-1131.
3. Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in event studies with heterogeneous treatment effects. *Journal of Econometrics*, 225(2), 175-199.
4. Gardner, J. (2022). Two-stage differences in differences. *Working Paper*.
5. de Chaisemartin, C., & D'Haultfoeuille, X. (2020). Two-Way Fixed Effects Estimators with Heterogeneous Treatment Effects. *American Economic Review*, 110(9), 2964-2996.
6. Wooldridge, J. M. (2021). Two-Way Fixed Effects, the Two-Way Mundlak Regression, and Difference-in-Differences Estimators. *Working Paper*.
