# 理论推导：交错处理下 TWFE 的偏误分解

> 参考：Goodman-Bacon (2021), *Journal of Econometrics*, 225(2), 254-277.

## 1. 符号定义

考虑面板数据 $N$ 个个体 $\times$ $T$ 个时期。

- **处理时点**：$G_i \in \{2, 3, \ldots, T\}$ 表示个体 $i$ 首次接受处理的时期；$G_i = \infty$ 表示从未接受处理
- **处理指示变量**：$D_{it} = \mathbf{1}\{t \geq G_i\}$
- **观测结果**：$Y_{it}$

考虑如下 TWFE 回归：

$$Y_{it} = \alpha_i + \lambda_t + \tau^{TWFE} \cdot D_{it} + \varepsilon_{it} \tag{1}$$

## 2. Goodman-Bacon 分解定理

**定理 (Goodman-Bacon, 2021)**：TWFE 估计量 $\hat{\tau}^{TWFE}$ 可以分解为所有可能的 $2 \times 2$ DID 比较的加权平均：

$$\hat{\tau}^{TWFE} = \sum_{k \neq \ell} w_{k\ell} \cdot \hat{\tau}^{2\times2}_{k\ell}$$

其中 $\hat{\tau}^{2\times2}_{k\ell}$ 比较两组 $k$ 和 $\ell$（处理时序不同的两个组别），$w_{k\ell}$ 为权重。

**关键结论**：部分权重 $w_{k\ell}$ 为**负**——当早期处理组被用作后期处理组的"对照组"时，这种比较产生负权重。

## 3. 严格推导

### 3.1 设定简化

假设有 $K = 2$ 个处理队列（$G = g_1, g_2$，且 $g_1 < g_2$）和一个从未处理组（$G = \infty$）。数据包含三个时期：$t = 1, 2, 3$。

处理时序：
- Cohort 1: $G = g_1 = 2$（在第 2 期接受处理）
- Cohort 2: $G = g_2 = 3$（在第 3 期接受处理）
- Never-treated: $G = \infty$

### 3.2 TWFE 估计量的组成

考虑 TWFE 回归 (1) 的 FWL（Frisch-Waugh-Lovell）定理形式。令 $\tilde{Y}_{it}$ 和 $\tilde{D}_{it}$ 分别为从个体和时期固定效应中"净化"后的残差。

$$\hat{\tau}^{TWFE} = \frac{\sum_{i,t} \tilde{D}_{it} \tilde{Y}_{it}}{\sum_{i,t} \tilde{D}_{it}^2}$$

其中：

$$\tilde{D}_{it} = D_{it} - \bar{D}_i - \bar{D}_t + \bar{D}$$

### 3.3 分解为 $2\times2$ DID

所有可比较的组对包括：

**(a) 早期处理 vs 从未处理** ($g_1$ vs never-treated)
比较窗口：$t \in \{1, 2\}$
$$\hat{\tau}_{g_1,N} = (\bar{Y}_{g_1,2} - \bar{Y}_{g_1,1}) - (\bar{Y}_{N,2} - \bar{Y}_{N,1})$$

权重：$w_{g_1,N} > 0$（正权重）

**(b) 晚期处理 vs 从未处理** ($g_2$ vs never-treated)
比较窗口：$t \in \{1, 2, 3\}$
$$\hat{\tau}_{g_2,N} = (\bar{Y}_{g_2,3} - \bar{Y}_{g_2, \leq 2}) - (\bar{Y}_{N,3} - \bar{Y}_{N, \leq 2})$$

权重：$w_{g_2,N} > 0$（正权重）

**(c) 早期处理 vs 晚期处理（$g_2$ 尚未处理时）** ($g_1$ vs $g_2$ in $t \in \{1, 2\}$)
比较窗口：$t \in \{1, 2\}$
$$\hat{\tau}_{g_1,g_2}^{early} = (\bar{Y}_{g_1,2} - \bar{Y}_{g_1,1}) - (\bar{Y}_{g_2,2} - \bar{Y}_{g_2,1})$$

权重：$w_{g_1,g_2}^{early} > 0$（正权重——此时 $g_2$ 尚未处理，作为有效对照组）

**(d) 晚期处理 vs 早期处理（$g_1$ 已处理后）** ($g_2$ vs $g_1$ in $t \in \{2, 3\}$)
比较窗口：$t \in \{2, 3\}$

$$\hat{\tau}_{g_2,g_1}^{late} = (\bar{Y}_{g_2,3} - \bar{Y}_{g_2,2}) - (\bar{Y}_{g_1,3} - \bar{Y}_{g_1,2})$$

**权重：$w_{g_2,g_1}^{late} < 0$（负权重！）**

### 3.4 负权重的来源

比较 (d) 中，早期处理组 $g_1$ 在第 3 期的观测结果变化 $(\bar{Y}_{g_1,3} - \bar{Y}_{g_1,2})$ 被用作晚期处理组 $g_2$ 的"反事实趋势"。但关键在于：

- $g_1$ 在第 2 期已接受处理
- $\bar{Y}_{g_1,3} - \bar{Y}_{g_1,2}$ 包含 $g_1$ 自身处理效应的进一步变化
- 如果处理效应是动态的（随时间变化），这种"控制"是被污染的

数学上：

$$\bar{Y}_{g_1,t} = \bar{Y}_{g_1,t}(0) + \tau_{g_1, t-g_1}$$

当 $t \geq g_1$ 时，处理效应 $\tau_{g_1, t-g_1} \neq 0$，因此：

$$\hat{\tau}_{g_2,g_1}^{late} = \tau_{g_2,1} - (\tau_{g_1,2} - \tau_{g_1,1}) + \text{趋势差异}$$

负权重的出现是因为：在对处理变量 $\tilde{D}_{it}$ 进行 FWL 净化时，$g_2$ 的处理变量残差在 $t \in \{2, 3\}$ 时段与 $g_1$ 的处理变量残差负相关。

### 3.5 权重公式（一般情形）

在一般 $K$ 个队列的情形下，Goodman-Bacon 给出：

$$w_{k\ell} = \frac{n_k n_\ell \cdot \bar{D}_k (1 - \bar{D}_\ell) \cdot \text{Var}(D_{it} | i \in k \cup \ell)}{\sum_{i,t} \tilde{D}_{it}^2}$$

其中 $n_k$ 是队列 $k$ 的个体数，$\bar{D}_k$ 是队列 $k$ 的处理比例。

对早期-晚期比较 $(g_{\text{early}}, g_{\text{late}})$，当 $t \in (g_{\text{early}}, g_{\text{late}})$ 时，早期组已处理而晚期组尚未处理，使得权重的符号反转。

## 4. 定理：TWFE 的一致性与偏误方向

**命题**：若存在至少两个处理队列且处理效应异质（不同队列的处理效应不同），则：

$$\text{plim}_{N\to\infty} \hat{\tau}^{TWFE} \neq \text{ATT}$$

且偏误方向取决于异质性的结构：

- 若处理效应随时间衰减（$\tau_{g,t-g}$ 随 $t-g$ 递减），则 $\hat{\tau}^{TWFE}$ **低估**真实 ATT
- 若处理效应随时间增强，则 $\hat{\tau}^{TWFE}$ **高估**真实 ATT

**证明思路**（二队列情形）：

$$\text{plim } \hat{\tau}^{TWFE} = \underbrace{w_{g_1,N} \cdot \tau_{g_1} + w_{g_2,N} \cdot \tau_{g_2}}_{\text{正权重均值}} + \underbrace{w_{g_2,g_1}^{late} \cdot (\tau_{g_1,2} - \tau_{g_1,1})}_{\text{负权重项}}$$

负权重项 $w_{g_2,g_1}^{late} < 0$ 乘上处理效应变化 $(\tau_{g_1,2} - \tau_{g_1,1})$：
- 若效应衰减 ($\tau_{g_1,2} < \tau_{g_1,1}$)，该项为正 → 偏误方向取决于大小
- 若效应为常数，该项为零 → TWFE 一致

$\blacksquare$

## 5. 蒙特卡洛验证预测

根据上述推导，在我们的 DGP 四个场景中：

| 场景 | 预测 | 依据 |
|------|------|------|
| **A**（随机分配、同质效应） | TWFE ≈ 一致（偏差小） | 无不平衡、无异质性 → 负权重项趋近于零 |
| **B**（选择偏误、条件平行趋势） | TWFE 偏误由选择导致；PSM 应更优 | PSM 控制选择偏误 |
| **C**（不可观测混淆、无 clean controls） | 所有方法偏误增大；CS/BJS 无 clean controls 时也面临挑战 | 无 never-treated → CS 只能用 not-yet-treated |
| **D**（动态衰减效应+异质性） | **TWFE 偏误最大**；现代估计量应明显优于 TWFE | 效应衰减 + 异质性 → 负权重项最大 |

## 参考文献

1. Goodman-Bacon, A. (2021). Difference-in-differences with variation in treatment timing. *Journal of Econometrics*, 225(2), 254-277.
2. Callaway, B., & Sant'Anna, P. H. (2021). Difference-in-differences with multiple time periods. *Journal of Econometrics*, 225(2), 200-230.
3. de Chaisemartin, C., & D'Haultfoeuille, X. (2020). Two-Way Fixed Effects Estimators with Heterogeneous Treatment Effects. *American Economic Review*, 110(9), 2964-2996.
