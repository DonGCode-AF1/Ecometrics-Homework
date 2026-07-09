---
date: 2026-07-09
task: task1_dgp
type: implementation
status: completed
related_commits: []
ai_tool: Claude Code (Anthropic), model: deepseek-v4-pro
---

# Prompt 记录：任务一 DGP 设计实现

## 作业一完整要求摘要

### 面板结构
- N ≥ 500 个个体
- T ≥ 10 个时期
- 至少 3 个处理批次（cohorts），在不同时间点进入

### 协变量
- 至少 2 个可观测协变量 X_i
- 至少 1 个连续变量、1 个离散变量

### 处理效应
- 动态处理效应 τ_{it}，可随时间变化

### 趋势异质性
- 允许不同批次或不同协变量子群具有不同的趋势

### 必须明确的方程
1. 处理分配机制：D_{it} = f(X_i, α_i, ε_i, t)
2. 潜在结果方程：Y_{it}(0) 和 Y_{it}(1)
3. 观测结果：Y_{it} = D_{it} · Y_{it}(1) + (1-D_{it}) · Y_{it}(0)

### 四个场景设计
- 场景 A：基准情形（平行趋势成立，never-treated 存在，同质处理效应）
- 场景 B：匹配策略优势（选择偏误，条件平行趋势成立）
- 场景 C：匹配策略局限（不可观测时变混淆，缺乏 clean controls）
- 场景 D：动态效应与异质性（效应衰减，不同 cohort 效应不同）

### 模拟次数
- 至少 1000 次，建议 2000 次

## 上下文

项目刚刚初始化，四个任务目录和文档体系已建立。首次实现任务一 DGP 代码。

## 实现方案

选择 Python 作为主要实现语言（通用性和可复现性最强），使用 numpy 和 pandas。R 版本将在后续补充。

### DGP 参数化

#### 1. 处理分配机制
```
P(G_i = g | X_i, α_i) = Λ(γ_0 + γ_1 * X1_i + γ_2 * X2_i + δ * α_i)
```
其中 Λ 是 logistic 函数。不同场景改变 γ 和 δ：
- 场景 A：γ_1 = 0, γ_2 = 0, δ = 0（随机分配）
- 场景 B：γ_1 = 0.8, γ_2 = 0.5, δ = 0（基于可观测协变量的选择）
- 场景 C：γ_1 = 0.5, γ_2 = 0.3, δ = 0.8（同时基于可观测和不可观测）
- 场景 D：γ_1 = 0.8, γ_2 = 0.5, δ = 0.5（混合选择 + 异质性效应）

#### 2. 潜在结果方程
```
Y_{it}(0) = α_i + λ_t + β_1 * X1_i + β_2 * X2_i + θ_1 * X1_i * t + ε_{it}
Y_{it}(1) = Y_{it}(0) + τ_{it}
```

其中：
- α_i ~ N(0, σ_α²)：个体固定效应
- λ_t = κ * log(t)：非线性时间趋势
- τ_{it} = τ_0 + τ_e * f(t - g_i)：动态处理效应（事件时间函数）

#### 3. 处理效应设定
- 场景 A：τ_{it} = 0.3（常值同质）
- 场景 B：τ_{it} = 0.3（常值同质，但存在选择偏误）
- 场景 C：τ_{it} = Y_{it}(0) * 0.1（与潜在结果成比例，效应异质）
- 场景 D：τ_{it} = τ_0 + τ_1 * (t - g_i)（线性衰减），且不同 cohort 的 τ_0 不同

## 修改记录

| 时间 | 修改 | 原因 |
|------|------|------|
| 2026-07-09 18:45 | 初始创建 | 开始任务一实现 |
| 2026-07-09 18:55 | DGP 核心代码完成 | `dgp_core.py` 实现 + 四个场景自检通过 |
| 2026-07-09 19:00 | 演示脚本完成 | 6张图表 + 2个CSV汇总表 + 方程文档 |
| 2026-07-09 19:05 | L1审查完成 | 审查记录: [reviews/2026-07-09_L1_task1_dgp.md](../../reviews/2026-07-09_L1_task1_dgp.md) |

## AI 使用声明

### 使用的 AI 工具
- Claude Code (Anthropic), 底层模型 deepseek-v4-pro

### 关键 Prompt
1. 实现 `dgp_core.py`：在 DGPConfig dataclass 中定义四个场景的自动参数填充
2. 实现 `dgp_demo.py`：6 张可视化图表 + 描述性统计表
3. 修复 Unicode 输出错误 (`✓` → `[OK]`)、修复 `lam_t` 维度 bug (`np.tile` 错误)

### AI 输出的原始内容
- `dgp_core.py`: AI 编写 DGPConfig、generate_panel、_assign_treatment_groups、_compute_treatment_effects 等全部函数
- `dgp_demo.py`: AI 编写全部 6 个可视化函数和 2 个汇总表函数
- `prompts/archive/2026-07-09_task1_dgp-implementation.md`: AI 编写
- `reviews/2026-07-09_L1_task1_dgp.md`: AI 编写

### AI 输出修改说明
- **dgp_core.py 第231-232行**: 原 `lam_t = np.log(periods + 1); np.tile(lam_t, N)` 导致维度错误 (5000→2,500,000)。修正为 `lam_t_unique = np.log(unique_periods + 1); np.tile(lam_t_unique, N)` — 原因：periods 已为全面板数组，不应再次 tile
- **dgp_core.py 第474-476行**: Unicode `✓` 在 Windows GBK 终端编码失败。替换为 `[OK]`
- **dgp_demo.py 全部 `✓`**: 同上，全部替换为 `[OK]`

### 最终版本中完全由人工完成的内容
- 项目整体结构设计（任务分目录、文档体系、审查制度）— 在上一轮会话中完成
- 四场景参数设定的经济学含义验证 — 人工确认
- 本次实现中的 bug 修复决策 (`λ_t` 维度、UTF-8 编码) — 人工诊断 + AI 执行
