# 交错处理 DGP 方程文档

## 1. 处理分配机制

每个个体 $i$ 首次接受处理的时期 $G_i$ 由以下有序 Logit 模型决定：

$$ \eta_i = \gamma_1 X_{1i} + \gamma_2 X_{2i} + \delta \alpha_i + \nu_i, \quad \nu_i \sim \text{Logistic}(0,1) $$

$$ P(G_i \leq g \mid X_i, \alpha_i) = \frac{\exp(\eta_i - c_g)}{1 + \exp(\eta_i - c_g)} $$

其中 $c_g$ 为切割点，$\eta_i$ 越高，$G_i$ 越小（越早接受处理）。

## 2. 潜在结果方程

### 未处理潜在结果 $Y_{it}(0)$

$$ Y_{it}(0) = \alpha_i + \lambda_t + \beta_1 X_{1i} + \beta_2 X_{2i} + \theta \cdot X_{1i} \cdot t + \varepsilon_{it} $$

其中：
- $\alpha_i \sim N(0, \sigma_\alpha^2)$ — 个体固定效应
- $\lambda_t = \kappa \cdot \log(t+1)$ — 非线性时间趋势
- $\varepsilon_{it} \sim N(0, \sigma_\varepsilon^2)$ — 异质误差

### 处理潜在结果 $Y_{it}(1)$

$$ Y_{it}(1) = Y_{it}(0) + \tau_{it} $$

### 观测结果 $Y_{it}$

$$ Y_{it} = D_{it} \cdot Y_{it}(1) + (1 - D_{it}) \cdot Y_{it}(0) + \varepsilon_{it} $$

$$ D_{it} = \mathbf{1}\{t \geq G_i\} $$

## 3. 处理效应方程

$$ \tau_{it} = \begin{cases} 0 & \text{if } t < G_i \\ \tau_0 \cdot m_g + \tau_1 \cdot (t - G_i) & \text{if } t \geq G_i \end{cases} $$

其中：
- $\tau_0$ — 基础处理效应
- $m_g$ — cohort $g$ 的效应乘数 ($m_g \neq m_{g'}$ 表示组间异质性)
- $\tau_1$ — 事件时间线性变化率 ($\tau_1 < 0$ 表示效应衰减)
- 场景 C 特例: $\tau_{it} \propto Y_{it}(0)$

## 4. 四场景参数设定

| 参数 | 场景A (基准) | 场景B (选择偏误) | 场景C (局限) | 场景D (异质动态) |
|------|------------|---------------|------------|----------------|
| $\gamma_1$ (X1选择系数) | 0 | 0.8 | 0.5 | 0.6 |
| $\gamma_2$ (X2选择系数) | 0 | 0.5 | 0.3 | 0.4 |
| $\delta$ (alpha选择系数) | 0 | 0 | 0.8 | 0.3 |
| p_never | 0.2 | 0.2 | 0 | 0.2 |
| $\tau_0$ | 0.3 | 0.3 | 0.3 | 0.5 |
| $\tau_1$ (动态) | 0 | 0 | 0 | -0.08 |
| $m_g$ (异质) | [1,1,1] | [1,1,1] | [1,1,1] | [0.6,1.0,1.4] |
| $\theta$ (趋势异质) | 0 | 0.05 | 0.08 | 0.05 |
| $\sigma_\alpha$ | 1.0 | 1.0 | 1.5 | 1.0 |
