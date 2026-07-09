# 任务三：Monte Carlo 验证与理论推导

## 目标

通过大规模 Monte Carlo 模拟，系统比较不同匹配策略与现代 DID 估计量的组合在不同 DGP 下的表现，并推导相关的理论性质。

## 实验设计

### 因子设计

| 因子 | 水平 |
|------|------|
| DGP 选择机制 | 随机、可观测选择、不可观测选择、混合 |
| 处理效应异质性 | 无、低、中、高 |
| 样本量 N | 200, 500, 1000, 5000 |
| 时期数 T | 5, 10, 20 |
| 匹配方法 | None, PSM, CEM, EB, CBPS, IPW |
| DID 估计量 | CSDID, BJS, SA, Gardner, dCDH, ETWFE |

### 模拟设置

- 每次配置重复 $R = 500$ 次（大规模实验用 $R = 200$ 以减少计算负担）
- 随机种子：可复现（种子值记录在输出中）
- 进度追踪：每 50 次迭代输出一次进度

## 评估指标

### 偏差（Bias）
$$\text{Bias} = \frac{1}{R}\sum_{r=1}^{R} (\hat{\tau}_r - \tau)$$

### 均方根误差（RMSE）
$$\text{RMSE} = \sqrt{\frac{1}{R}\sum_{r=1}^{R} (\hat{\tau}_r - \tau)^2}$$

### 覆盖率（Coverage Rate）
$$\text{Coverage} = \frac{1}{R}\sum_{r=1}^{R} \mathbf{1}\{\tau \in \text{CI}_{r, 0.95}\}$$

### 检验功效（Power）
$$\text{Power} = \frac{1}{R}\sum_{r=1}^{R} \mathbf{1}\{p_r < 0.05\}$$

### 计算时间

平均每次估计的计算时间（wall time）。

## 可视化计划

1. **性能热力图**：行=匹配方法，列=DID估计量，颜色=Bias/RMSE
2. **覆盖率柱状图**：每种方法组合的覆盖率及置信区间
3. **箱线图**：各方法的估计值分布
4. **雷达图**：多维度比较（Bias, RMSE, Coverage, Power, Speed）
5. **DGP敏感性曲线**：异质性程度 vs 方法性能
6. **样本量-性能曲线**：N 从 200 到 5000

## 理论推导方向

1. **匹配后 DID 的渐近性质**
   - 匹配第一步（倾向得分估计）的抽样误差如何传播到 DID 估计量
   - 双重稳健性质：何时匹配模型或结果模型之一正确设定即可

2. **匹配误差的偏误方向**
   - 匹配不完美（协变量不平衡残留）对 DID 估计偏误的符号和大小
   - 不同匹配方法偏向不同方向的理论解释

3. **异质性处理效应下的识别**
   - 在什么条件下匹配足以恢复平行趋势
   - 倾向得分的时变性（time-varying propensity scores）的影响

## 文件结构

```
task3_monte_carlo/
├── README.md
├── code/
│   ├── mc_master.R        # 主模拟控制脚本
│   ├── mc_runner.R        # 单次模拟运行器
│   ├── mc_aggregator.R    # 结果汇总
│   ├── mc_visualize.R     # 可视化
│   └── mc_config.R        # 实验配置
├── output/
│   ├── tables/            # 汇总统计表
│   ├── figures/           # 所有图表
│   └── raw/               # 原始模拟结果
└── notes/
    ├── theory_derivation.md    # 理论推导笔记
    ├── simulation_log.md       # 模拟运行日志
    └── result_interpretation.md # 结果解读
```

## 依赖

- 任务一（DGP 模块）
- 任务二（匹配和估计量模块）
- `parallel` / `future` (R) 或 `multiprocessing` (Python)（并行计算）
- `progressr` (R) 或 `tqdm` (Python)（进度条）

## 验收标准

- [ ] 全因子模拟可完整运行且无崩溃
- [ ] 所有评估指标计算正确
- [ ] 可视化图表清晰、标签完整
- [ ] 理论推导有明确的假设和结论
- [ ] 模拟结果与理论预测一致（或解释了差异）
