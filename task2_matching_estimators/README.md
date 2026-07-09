# 任务二：匹配策略与估计量实现

## 目标

实现多种匹配策略和现代 DID 估计量，建立统一的调用接口，为 Monte Carlo 模拟提供基础。

## 匹配策略

### 1. 倾向得分匹配（PSM）

**核心步骤**：
1. 用 Logit/Probit 估计处理倾向得分：$\hat{p}(X_i) = P(D_i = 1 | X_i)$
2. 基于 $\hat{p}(X_i)$ 进行匹配（最近邻、半径、核）
3. 用匹配权重加权 DID 回归

**实现要点**：
- 匹配算法选择：最近邻（k-NN）、半径匹配（caliper）、核匹配（kernel）
- 是否放回（with/without replacement）
- 共同支撑条件（common support）修剪

### 2. 粗化精确匹配（CEM）

**核心步骤**：
1. 将连续协变量按用户指定的分箱策略离散化
2. 在离散化的协变量空间中进行精确匹配
3. 用 CEM 权重 $w_i$ 加权后续分析

### 3. 熵平衡（Entropy Balancing）

**核心步骤**：
1. 设定目标矩条件（如处理组的前二阶或三阶矩）
2. 通过最大熵方法求解控制组权重
3. 约束条件：权重非负、和为 1、加权矩等于目标矩

### 4. 协变量平衡倾向得分（CBPS）

**核心步骤**：
1. 在倾向得分估计中嵌入协变量平衡条件
2. 使用 GMM 或经验似然同时估计倾向得分参数和平衡权重

### 5. 逆概率加权（IPW）

$$\hat{\tau}_{IPW} = \frac{1}{N}\sum_i \left(\frac{D_i Y_i}{\hat{p}(X_i)} - \frac{(1-D_i)Y_i}{1-\hat{p}(X_i)}\right)$$

## 现代 DID 估计量

### 1. CSDID（Callaway & Sant'Anna, 2021）

- 分组-时期 ATT：$ATT(g, t)$
- 对照组选择："从未处理"或"尚未处理"（not-yet-treated）
- 聚合：按组、时期、事件时间加权

### 2. BJS（Borusyak, Jaravel & Spiess, 2024）

- 插补法（Imputation estimator）
- 仅用未处理观测（$D_{it} = 0$）估计因子模型或固定效应模型
- 用模型预测处理观测的反事实结果
- $\hat{\tau}_{it} = Y_{it} - \hat{Y}_{it}(0)$ for $D_{it} = 1$

### 3. SA（Sun & Abraham, 2021）

- 事件研究框架
- 以"最后处理组"或"从未处理组"为对照
- 估计 $CATT_{e,l}$：处理队列 $e$ 在相对时期 $l$ 的处理效应
- 用 IW 估计量聚合

### 4. Gardner（2022）

- 两阶段 DID（Two-stage DD）
- 第一阶段：$Y_{it} = \alpha_i + \lambda_t + \varepsilon_{it}$（仅用未处理样本）
- 第二阶段：$\tilde{Y}_{it} = \tau D_{it} + \nu_{it}$（$\tilde{Y}_{it}$ 为剔除固定效应后的残差）

### 5. dCDH（de Chaisemartin & D'Haultfoeuille, 2020）

- 聚焦处理状态切换
- $DID_+$ 和 $DID_-$ 估计量
- 估计瞬时处理效应

### 6. ETWFE（Wooldridge, 2021）

- 扩展 Mundlak 回归
- 将 TWFE 与队列-时期交互项结合
- 用线性模型估计异质性处理效应

## 统一接口设计

```r
# R 接口示例
estimate_att <- function(
  data,           # 面板数据框
  y_var,          # 结果变量名
  id_var,         # 个体标识
  time_var,       # 时期变量
  treat_var,      # 处理指示变量
  covariate_vars, # 协变量向量
  match_method,   # "none" | "psm" | "cem" | "eb" | "cbps" | "ipw"
  did_method,     # "csdid" | "bjs" | "sa" | "gardner" | "dcdh" | "etwfe"
  ...
)
```

## 文件结构

```
task2_matching_estimators/
├── README.md
├── code/
│   ├── matching/
│   │   ├── psm.R
│   │   ├── cem.R
│   │   ├── entropy_balance.R
│   │   ├── cbps.R
│   │   └── ipw.R
│   ├── estimators/
│   │   ├── csdid.R
│   │   ├── bjs.R
│   │   ├── sun_abraham.R
│   │   ├── gardner.R
│   │   ├── dcdh.R
│   │   └── etwfe.R
│   ├── interface.R        # 统一接口
│   └── test_cases.R       # 测试用例
├── output/
└── notes/
    └── estimator_notes.md
```

## 依赖

### R
- `MatchIt`：PSM、CEM
- `WeightIt`：熵平衡、CBPS、IPW
- `did`：CSDID
- `did2s`：Gardner 两阶段
- `didimputation`：BJS 插补法
- `fixest`：Sun & Abraham
- `DIDmultiplegt`：dCDH
- `etwfe`：Wooldridge

### Python
- `psmpy`：PSM
- `causalml`：多种匹配方法
- `linearmodels`：面板 DID
- 各方法可能需要自行实现

## 验收标准

- [ ] 所有匹配方法可独立运行并返回匹配后协变量平衡统计
- [ ] 所有 DID 估计量可独立运行并返回合理结果
- [ ] 统一接口可正确路由到具体方法
- [ ] 通过已知 DGP 的单元测试验证
