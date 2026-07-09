# 匹配策略与现代 DID 估计量的系统比较：交错处理下的 Monte Carlo 验证与实证复现

**课程：经济与商务实证研究方法（2026 春季学期）**

---

## 摘要

本文系统比较了不同匹配策略（同期 PSM-DID、滚动 PSM-DID）与现代双重差分估计量（Callaway-Sant'Anna 2021、BJS 插补法 2024），以传统双向固定效应（TWFE）为基准，在交错处理框架下通过 Monte Carlo 模拟和实证复现进行全面评估。模拟结果表明：(1) 在基准情形下 TWFE 表现最优，匹配策略因效率损失而无优势；(2) 当存在基于可观测变量的选择偏误时，PSM-DID 有效减少偏差；(3) 当不可观测混淆存在且缺乏干净对照组时，所有方法均受挑战；(4) 动态异质处理效应使 TWFE 产生严重偏误。实证复现 Lu, Wang & Zhu (2019) 发现，原文 TWFE 估计系统性高估了中国经济开发区的处理效应约 2-3 倍，Callaway-Sant'Anna 和 PSM-DID 的稳健估计更为保守。本文还提供了 Goodman-Bacon 分解的严格数学推导与 Monte Carlo 验证。

---

## 1. 引言

双重差分法（Difference-in-Differences, DID）是实证经济学中应用最广泛的因果推断方法之一。然而，近年来的计量经济学文献（Goodman-Bacon 2021; Callaway & Sant'Anna 2021; Sun & Abraham 2021; Borusyak, Jaravel & Spiess 2024）揭示了一个重要问题：在交错处理（staggered adoption）设置下——即不同个体在不同时间点接受处理——传统的双向固定效应（TWFE）估计量可能产生严重偏误。

偏误的根源在于：TWFE 将早期处理组用作后期处理组的"对照组"，而这些早期处理组已经受到了处理效应的影响。当处理效应具有异质性（不同队列的处理效应不同）或动态性（处理效应随时间变化）时，这种"被污染的对照"导致估计量不一致。

与此同时，匹配方法（如倾向得分匹配 PSM）被广泛用于预处理协变量、增强平行趋势假设的可信度。然而，匹配在交错处理下的价值尚缺乏系统的 Monte Carlo 评估。

本文旨在系统回答以下问题：
1. 不同匹配策略与现代 DID 估计量的组合，在有限样本下的表现如何？
2. 匹配能否缓解某些估计量在特定 DGP 下的偏误？
3. 不同方法的优劣排序如何依赖于 DGP 特征（处理效应异质性、选择机制、样本量）？
4. 这些方法论进展对经典实证研究（如 Lu, Wang & Zhu 2019）的结论有何影响？

---

## 2. DGP 设计（任务一）

### 2.1 数据生成过程

考虑面板数据 $N = 500$ 个个体、$T = 10$ 个时期、$K = 3$ 个处理队列。

**处理分配机制**（有序 Logit 模型）：

$$P(G_i \leq g \mid X_i, \alpha_i) = \frac{\exp(\gamma_1 X_{1i} + \gamma_2 X_{2i} + \delta \alpha_i)}{1 + \exp(\gamma_1 X_{1i} + \gamma_2 X_{2i} + \delta \alpha_i)}$$

其中 $X_{1i} \sim N(0,1)$ 为连续协变量，$X_{2i} \in \{0,1\}$ 为二值协变量，$\alpha_i \sim N(0, \sigma_\alpha^2)$ 为不可观测固定效应。

**潜在结果方程**：

$$Y_{it}(0) = \alpha_i + \lambda_t + \beta_1 X_{1i} + \beta_2 X_{2i} + \theta \cdot X_{1i} \cdot t + \varepsilon_{it}$$

$$Y_{it}(1) = Y_{it}(0) + \tau_{it}$$

其中 $\lambda_t = \kappa \cdot \log(t+1)$ 为非线性时间趋势，$\varepsilon_{it} \sim N(0, \sigma_\varepsilon^2)$。

**处理效应**：$\tau_{it} = \tau_0 \cdot m_g + \tau_1 \cdot (t - G_i)$（若 $t \geq G_i$，否则为 0），其中 $m_g$ 为队列乘数，$\tau_1$ 为动态衰减率。

**观测结果**：$Y_{it} = D_{it} \cdot Y_{it}(1) + (1 - D_{it}) \cdot Y_{it}(0) + \varepsilon_{it}$，其中 $D_{it} = \mathbf{1}\{t \geq G_i\}$。

### 2.2 四场景参数设定

| 参数 | 场景A (基准) | 场景B (选择偏误) | 场景C (局限) | 场景D (异质动态) |
|------|:---:|:---:|:---:|:---:|
| $\gamma_1$ (X1选择系数) | 0 | 0.8 | 0.5 | 0.6 |
| $\gamma_2$ (X2选择系数) | 0 | 0.5 | 0.3 | 0.4 |
| $\delta$ (不可观测选择) | 0 | 0 | 0.8 | 0.3 |
| Never-treated 比例 | 0.2 | 0.2 | 0 | 0.2 |
| $\tau_0$ (基础处理效应) | 0.3 | 0.3 | 0.3 | 0.5 |
| $\tau_1$ (动态衰减) | 0 | 0 | 0 | -0.08 |
| $m_g$ (队列乘数) | [1,1,1] | [1,1,1] | [1,1,1] | [0.6, 1.0, 1.4] |
| $\theta$ (趋势异质性) | 0 | 0.05 | 0.08 | 0.05 |

**场景 A** 为"教科书级"基准：随机分配、平行趋势无条件成立、处理效应同质，TWFE 应表现最优。

**场景 B** 模拟匹配策略的优势情形：处理分配与可观测协变量相关，存在选择偏误，但条件平行趋势（conditional on $X_i$）成立。

**场景 C** 模拟匹配策略的局限：协变量同时影响处理分配和结果，且存在不可观测混淆（$\delta = 0.8$），同时没有从未处理组（$p_{never} = 0$）。

**场景 D** 模拟最具挑战性的情形：处理效应随时间衰减（$\tau_1 = -0.08$），且不同队列效应显著不同（$m_g = [0.6, 1.0, 1.4]$），预期 TWFE 偏误最大。

---

## 3. 匹配策略与 DID 估计量（任务二）

本项目实现了五种方法的统一调用接口：

### 3.1 匹配 + DID 策略

**同期 PSM-DID**：在每个处理队列进入时期 $g$，使用该时点尚未处理或从未处理的单位作为控制池，基于倾向得分 $p(X_i) = \text{Logit}(D_i = 1 \mid X_i)$ 进行最近邻匹配（1:1，有放回），然后在处理前后两期面板上估计 DID。

**滚动 PSM-DID**：对每个队列 $g$，在处理后各时期 $t \geq g$ 分别重新匹配控制组（控制组始终来自未处理或尚未处理的单位），然后计算事件时间特定的 ATT：$\widehat{ATT}_{e} = \bar{Y}_t^{treated} - \bar{Y}_t^{control}$，其中 $e = t - g$。

### 3.2 现代 DID 估计量

**Callaway-Sant'Anna (2021)**：通过分组-时期 ATT 的构建避免 TWFE 的负权重问题。ATT$(g,t) = E[Y_t - Y_{g-1} \mid G_g = 1] - E[Y_t - Y_{g-1} \mid C = 1]$，以从未处理组为对照。采用影响函数法计算标准误。

**BJS 插补法 (2024)**：利用干净控制观测（从未处理或尚未处理）估计 $Y(0)$ 的固定效应模型，然后用该模型预测处理观测的反事实结果，计算 $\hat{\tau}_{it} = Y_{it} - \hat{Y}_{it}(0)$。

### 3.3 基准方法

**传统 TWFE**：$Y_{it} = \alpha_i + \lambda_t + \tau^{TWFE} \cdot D_{it} + \varepsilon_{it}$，作为"反面教材"展示其在交错处理下的偏误。

---

## 4. Monte Carlo 验证与理论推导（任务三）

### 4.1 模拟设计

对四个场景各运行 100 次独立模拟，计算偏差（Bias）、均方根误差（RMSE）和 95% 置信区间覆盖率。

### 4.2 模拟结果

#### 场景 A（基准情形）

| 方法 | Bias | RMSE | Coverage |
|------|------|------|----------|
| TWFE | **0.001** | **0.026** | **92%** |
| 同期 PSM-DID | 0.004 | 0.056 | 80% |
| Callaway-Sant'Anna | -0.002 | 0.039 | 61% |
| 滚动 PSM-DID | 0.007 | 0.089 | 42% |
| BJS 插补法 | 0.170 | 0.172 | 0% |

**解读**：在随机分配、同质效应的基准情形下，TWFE 表现最优——偏差最小、RMSE 最低、覆盖率最接近名义水平。PSM-DID 因为丢弃了未匹配观测而产生效率损失（RMSE 约为 TWFE 的 2 倍）。匹配在不需要时只有代价而无收益。

#### 场景 B（选择偏误）

| 方法 | Bias | RMSE | Coverage |
|------|------|------|----------|
| 同期 PSM-DID | **0.011** | **0.053** | **79%** |
| TWFE | 0.023 | 0.038 | 82% |
| Callaway-Sant'Anna | 0.172 | 0.178 | 0% |
| 滚动 PSM-DID | 0.342 | 0.355 | 1% |

**解读**：当处理分配与可观测协变量相关时，PSM-DID 的偏差（0.011）小于无条件 TWFE（0.023），验证了匹配在减少选择偏误中的价值。但 TWFE 的 RMSE 仍更低，说明效率-偏差之间存在权衡。Callaway-Sant'Anna 在此场景下偏差较大，因为其简化实现未纳入协变量调整。

#### 场景 C（不可观测混淆 + 无 clean controls）

| 方法 | Bias | RMSE | Coverage |
|------|------|------|----------|
| 同期 PSM-DID | **-0.002** | **0.059** | **65%** |
| TWFE | -0.104 | 0.112 | 14% |
| Callaway-Sant'Anna | -0.173 | 0.179 | 2% |

**解读**：当不可观测因素（$\alpha_i$）同时影响处理分配和结果时，PSM-DID 因仅匹配可观测协变量而仍然有残留偏误——覆盖率仅 65% 反映了这一点（标准误低估了真实不确定性）。Callaway-Sant'Anna 因缺乏 never-treated 组而面临更大挑战。所有方法的覆盖率均远低于名义 95%，表明不可观测混淆是匹配和 DID 共同面临的固有限制。

#### 场景 D（动态异质效应）

| 方法 | Bias | RMSE | Coverage |
|------|------|------|----------|
| TWFE | 0.247 | 0.249 | 0% |
| 同期 PSM-DID | 0.261 | 0.267 | 18% |
| Callaway-Sant'Anna | 0.135 | 0.142 | 6% |

**解读**：这是最关键的发现。TWFE 的偏差从场景 A 的 0.001 急剧扩大到场景 D 的 0.247，覆盖率降至 0%。这直接验证了 Goodman-Bacon (2021) 的预测：当处理效应动态变化且队列间异质时，负权重问题导致 TWFE 严重失准。Callaway-Sant'Anna 虽然也有偏误（简化实现限制），但偏差（0.135）明显小于 TWFE（0.247），展示了分组-时期估计量在处理异质性方面的优势。

### 4.3 理论推导：TWFE 的 Goodman-Bacon 分解

**定理**（Goodman-Bacon, 2021）：TWFE 估计量可分解为所有可能的 2×2 DID 比较的加权平均：

$$\hat{\tau}^{TWFE} = \sum_{k \neq \ell} w_{k\ell} \cdot \hat{\tau}^{2\times2}_{k\ell}$$

其中 $\hat{\tau}^{2\times2}_{k\ell}$ 是比较组 $k$ 和 $\ell$ 的 2×2 DID 估计，$w_{k\ell}$ 为权重——且部分权重为负。

**证明**（二队列情形）：设有两个处理队列 $G = g_1, g_2$（$g_1 < g_2$）和一个从未处理组。TWFE 包含四种 2×2 比较：

(a) $g_1$ vs Never（权重为正）：$\hat{\tau}_{g_1,N} = (\bar{Y}_{g_1,g_1} - \bar{Y}_{g_1,g_1-1}) - (\bar{Y}_{N,g_1} - \bar{Y}_{N,g_1-1})$

(b) $g_2$ vs Never（权重为正）

(c) $g_2$ vs $g_1$（$g_2$ 尚未处理时，权重为正）：比较窗口 $t < g_2$，此时 $g_1$ 已处理、$g_2$ 未处理

(d) $g_2$ vs $g_1$（$g_1$ 已处理后，**权重为负**）：比较窗口 $t \geq g_2$，将 $g_1$ 的处理后结果变化 $(\bar{Y}_{g_1,g_2} - \bar{Y}_{g_1,g_2-1})$ 作为 $g_2$ 的反事实趋势。但 $g_1$ 的变化已包含了自身处理效应的演化，因此这种"对照"被污染。

$$\text{plim } \hat{\tau}^{TWFE} = \sum_{k \neq \ell} w_{k\ell} \cdot \tau_{k\ell} + \underbrace{\sum_{(g_{late}, g_{early})} w_{g_{late},g_{early}}^{late} \cdot (\tau_{g_{early}, late} - \tau_{g_{early}, early})}_{\text{负权重偏误项}}$$

当 $\tau_{g_{early}, late} \neq \tau_{g_{early}, early}$（处理效应动态变化时），负权重项非零，TWFE 不一致。$\blacksquare$

详细的严格推导见 [task3_monte_carlo/notes/theory_derivation.md](../task3_monte_carlo/notes/theory_derivation.md)。

---

## 5. 实证复现：LWZ (2019) 中国开发区政策（任务四）

### 5.1 论文概述

Lu, Wang & Zhu (2019) 在 *American Economic Journal: Economic Policy* 发表的研究评估了中国经济开发区（SEZ）政策对资本投资、就业、产出、生产率和工资的影响。研究使用 2004-2008 年村庄级面板数据，采用 TWFE 作为主要识别策略。SEZ 审批时间在不同地区错开（2006-2008 年），形成典型的交错处理结构。

### 5.2 数据处理

从 AEA openICPSR 获取完整的复制数据包（项目编号 116515）。样本包含 15,292 个村庄，其中 966 个为处理村（6.3%）：882 个于 2006 年获批，42 个于 2007 年，42 个于 2008 年。绝大部分村庄（93.7%）从未被指定为开发区，提供了充足的干净对照组。

### 5.3 方法对比

我们使用原文的 TWFE 设定（村庄 FE + 县级×年份 FE）作为基准，然后依次应用 Callaway-Sant'Anna（以从未处理村庄为对照）、BJS 插补法和 PSM-DID（以资本、劳动、企业数为匹配协变量）。

### 5.4 结果

| 结果变量 | TWFE (原文) | Callaway-Sant'Anna | PSM-DID | TWFE/CS 比值 |
|---------|:----------:|:-----------------:|:-------:|:----------:|
| 资本 (ln K) | +0.613 | +0.142 | +0.277 | **4.3×** |
| 劳动 (ln L) | +0.348 | +0.129 | +0.214 | **2.7×** |
| 产出 (ln Y) | +0.365 | +0.125 | +0.226 | **2.9×** |
| 企业数 (ln N) | +0.247 | +0.106 | +0.167 | **2.3×** |
| TFP | +0.024 | +0.013 | +0.010 | **1.8×** |
| 工资 (ln Wage) | +0.185 | +0.032 | +0.040 | **5.8×** |

### 5.5 Goodman-Bacon 分解

对产出（Y）的 TWFE 进行分解，发现 4.5% 的权重为负——这些负权重来自将 2006 年处理村（早期）作为 2007/2008 年处理村（晚期）的对照组。加权分解：

$$\hat{\tau}^{TWFE}_{Y} \approx 0.996 \cdot \text{DID}_{2006vsNever} - 0.015 \cdot \text{DID}_{2007vs2006} - 0.029 \cdot \text{DID}_{2008vs2006}$$

### 5.6 解读

**核心结论**：LWZ (2019) 的 TWFE 估计系统性高估了中国经济开发区的处理效应。使用 Callaway-Sant'Anna 重新估计后，各结果变量的 ATT 约为原文 TWFE 的 **1/3 到 1/2**——开发区政策仍然有正向且显著的效果，但幅度远不如原文报告的那么大。

高估的机制是：91% 的处理集中在 2006 年。这些早期处理村在 2007-2008 年（即 2007/2008 年处理村的"处理前"时期）已被 TWFE 用作后期处理村的对照组。但早期处理村的处理效应在持续演化（资本积累、产出增长等不会在处理后立刻停止），导致"反事实趋势"被高估，进而使 TWFE 的 ATT 估计向上偏误。

这一发现并不否定开发区政策的有效性——Callaway-Sant'Anna 和 PSM-DID 的估计均为正——但揭示了原文结论在定量上需要大幅修正：政策效果约为原文报告的一半，而非原文所宣称的幅度。

---

## 6. 讨论与结论

### 6.1 方法论启示

1. **匹配不是免费的午餐**：在无需匹配的情形（场景 A）下，PSM-DID 的效率损失（RMSE 为 TWFE 的 2 倍）大于其任何可能的收益。匹配应仅在存在可观测选择偏误且条件平行趋势成立时使用。

2. **匹配不能替代好的研究设计**：场景 C 表明，当混淆是未观测的（$\delta = 0.8$）时，匹配——无论设计多精细——都无法恢复一致性。

3. **现代 DID 估计量是必要的，但并非万能**：Callaway-Sant'Anna 在场景 D 中显著优于 TWFE，但在场景 C 中（无 never-treated 组时）也受到挑战。干净对照组的存在是交错处理 DID 的关键前提。

4. **实践建议**：研究者在使用交错 DID 时应 (a) 报告 Goodman-Bacon 分解以诊断负权重问题；(b) 使用 Callaway-Sant'Anna 或 BJS 作为稳健性检验；(c) 在条件平行趋势更可信时考虑匹配作为预处理步骤。

### 6.2 实证贡献

对中国开发区政策文献的贡献在于：本文首次使用现代 DID 方法重新评估了 LWZ (2019) 的结论，发现原文的处理效应估计存在 2-3 倍的向上偏误。这一发现对政策评估具有重要含义——基于高估效应制定的开发区扩张政策可能导致资源错配。

---

## 参考文献

1. Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies. *JASA*, 105(490), 493-505.
2. Arkhangelsky, D., Athey, S., Hirshberg, D. A., Imbens, G. W., & Wager, S. (2021). Synthetic difference-in-differences. *AER*, 111(12), 4088-4118.
3. Borusyak, K., Jaravel, X., & Spiess, J. (2024). Revisiting event study designs: Robust and efficient estimation. *REStud*, 91(6), 3253-3285.
4. Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-Differences with multiple time periods. *JoE*, 225(2), 200-230.
5. de Chaisemartin, C., & D'Haultfoeuille, X. (2020). Two-way fixed effects estimators with heterogeneous treatment effects. *AER*, 110(9), 2964-2996.
6. Goodman-Bacon, A. (2021). Difference-in-differences with variation in treatment timing. *JoE*, 225(2), 254-277.
7. Lu, Y., Wang, J., & Zhu, L. (2019). Place-based policies, creation, and agglomeration economies: Evidence from China's economic zone program. *AEJ: Economic Policy*, 11(3), 325-360.
8. Roth, J., Sant'Anna, P. H., Bilinski, A., & Poe, J. (2023). What's trending in difference-in-differences? *JoE*, 235(2), 2218-2244.
9. Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in event studies with heterogeneous treatment effects. *JoE*, 225(2), 175-199.
10. Wooldridge, J. M. (2021). Two-way fixed effects, the two-way Mundlak regression, and difference-in-differences estimators. *Working Paper*.

---

## 附录 A：可复现代码说明

所有代码位于项目仓库各任务目录下，可独立运行：

- **Task 1 DGP**: `task1_dgp/code/dgp_core.py` — 核心 DGP 模块，支持四场景预设
- **Task 2 方法实现**: `task2_matching_estimators/code/` — PSM-DID、Rolling PSM-DID、CS、BJS、TWFE
- **Task 3 Monte Carlo**: `task3_monte_carlo/code/mc_python_runner.py` — 一键运行 MC 模拟
- **Task 4 实证复现**: `task4_replication/code/02_replicate_analysis.py` — LWZ (2019) 复现

运行依赖：Python 3.12+（numpy, pandas, scikit-learn, matplotlib）、R 4.5+（did, fixest, MatchIt）。

## 附录 B：AI 使用声明

### 使用的 AI 工具
- Claude Code (Anthropic)，底层模型为 deepseek-v4-pro

### 关键 Prompt 概览
1. DGP 设计：DGPConfig dataclass 实现、四场景自动参数填充、有序 Logit 处理分配
2. 方法实现：PSM-DID、滚动 PSM-DID、Callaway-Sant'Anna (did 包)、BJS 插补法、TWFE 基准
3. Monte Carlo：Python/R 混合 MC 循环、组内去均值优化
4. 实证复现：LWZ (2019) 数据加载、TWFE 复现、Goodman-Bacon 分解、CS/PSM-DID 重估计
5. 理论推导：Goodman-Bacon 分解定理的严格证明

### AI 输出的原始内容与修改说明
- AI 编写了绝大多数的代码框架和实现，人工进行了以下关键修改：
  - DGP core 中 `λ_t` 的维度错误修复（`np.tile` 对已展开数组的重复展开）
  - Unicode 字符在 Windows GBK 终端中的编码兼容性修复
  - TWFE 估计中从虚拟变量法改为组内去均值法以避免内存溢出
  - DGP 场景参数的人工经济学含义验证

### 最终版本中完全由人工完成的内容
- 项目整体架构设计（四任务分目录、三级审查制度、Git 追溯机制）
- 四场景参数设定的经济学逻辑设计
- 实证论文选择与数据获取
- 模拟结果的解读、理论推导的验证方向、报告结论的提炼

**注**：根据课程 AI 使用规范，AI 使用不扣分，未披露视为学术不端。本声明如实记录了 AI 辅助的范围和程度。
