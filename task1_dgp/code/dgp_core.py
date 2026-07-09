#!/usr/bin/env python3
"""
=============================================================================
任务一：交错处理 DGP 设计 — 核心模块
=============================================================================
课程：经济与商务实证研究方法 (2026 Spring)
作业：Assignment 1 — 交错处理、匹配策略与 Monte Carlo 验证

本模块实现一个灵活的交错处理数据生成过程（DGP），支持：
  - 多期面板 (N ≥ 500, T ≥ 10)
  - 多个处理批次 (≥ 3 cohorts) + never-treated 组
  - 可观测协变量 (连续 + 离散) 与不可观测固定效应
  - 动态处理效应（随时间异质性变化）
  - 四个预设场景 (A/B/C/D) 覆盖不同识别条件

使用方法:
    from dgp_core import DGPConfig, generate_panel
    data = generate_panel(DGPConfig(scenario="A"))
=============================================================================
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional, Dict, Tuple, List
import warnings

# ============================================================================
# 1. 参数配置类
# ============================================================================

@dataclass
class DGPConfig:
    """DGP 全局参数配置"""

    # ---- 面板维度 ----
    N: int = 500          # 个体数量
    T: int = 10           # 时期数量

    # ---- 处理分配 ----
    n_cohorts: int = 3                      # 处理批次数量
    p_never: float = 0.2                    # 从未处理组比例
    cohort_sizes: Optional[List[float]] = None  # 各 cohort 比例 (None 则均匀分配)
    treat_entry_times: Optional[List[int]] = None # 各 cohort 进入时间 (None 则自动均匀分配)

    # ---- 协变量 ----
    beta_x1: float = 0.5          # X1 (连续) 在结果方程中的系数
    beta_x2: float = -0.3         # X2 (离散) 在结果方程中的系数
    theta_trend: float = 0.05     # X1 与时间的交互效应 (趋势异质性)

    # ---- 不可观测异质性 ----
    sigma_alpha: float = 1.0      # 个体固定效应标准差
    sigma_eps: float = 0.5        # 异质误差标准差

    # ---- 时间效应 ----
    kappa_trend: float = 0.2      # 非线性时间趋势参数 λ_t = κ * log(t+1)

    # ---- 处理效应 ----
    tau_base: float = 0.3         # 基础处理效应
    tau_dynamic: float = -0.03    # 事件时间衰减率 (负值为递减)
    tau_het_across_cohorts: bool = False  # 不同 cohort 的效应是否不同
    tau_cohort_multipliers: Optional[List[float]] = None  # 各 cohort 处理效应乘数

    # ---- 选择机制 ----
    selection_gamma_x1: float = 0.0   # 分配方程中 X1 的系数
    selection_gamma_x2: float = 0.0   # 分配方程中 X2 的系数
    selection_delta_alpha: float = 0.0  # 分配方程中不可观测 α 的系数

    # ---- 场景预设 ----
    scenario: str = "custom"  # "A" | "B" | "C" | "D" | "custom"

    # ---- 随机种子 ----
    seed: int = 42

    def __post_init__(self):
        """根据 scenario 预设自动填充参数"""
        if self.scenario == "A":
            self._apply_scenario_a()
        elif self.scenario == "B":
            self._apply_scenario_b()
        elif self.scenario == "C":
            self._apply_scenario_c()
        elif self.scenario == "D":
            self._apply_scenario_d()

        # 自动计算 cohort 进入时间
        if self.treat_entry_times is None:
            gap = (self.T - 1) // (self.n_cohorts + 1)
            self.treat_entry_times = [gap * (k + 1) for k in range(self.n_cohorts)]
            # 确保所有 entry times 在有效范围 [2, T-1] 内
            self.treat_entry_times = [
                max(2, min(t, self.T - 2)) for t in self.treat_entry_times
            ]

        # 自动分配 cohort 比例
        if self.cohort_sizes is None:
            treated_share = (1.0 - self.p_never) / self.n_cohorts
            self.cohort_sizes = [treated_share] * self.n_cohorts

        # 默认 cohort 处理效应乘数
        if self.tau_cohort_multipliers is None:
            if self.tau_het_across_cohorts:
                self.tau_cohort_multipliers = [0.5, 1.0, 1.5]
            else:
                self.tau_cohort_multipliers = [1.0] * self.n_cohorts

    def _apply_scenario_a(self):
        """场景 A：基准情形 — 平行趋势成立，never-treated 存在，处理效应同质"""
        self.N = 500; self.T = 10; self.n_cohorts = 3; self.p_never = 0.2
        self.selection_gamma_x1 = 0.0
        self.selection_gamma_x2 = 0.0
        self.selection_delta_alpha = 0.0
        self.tau_base = 0.3
        self.tau_dynamic = 0.0
        self.tau_het_across_cohorts = False
        self.beta_x1 = 0.5; self.beta_x2 = -0.3; self.theta_trend = 0.0
        self.sigma_alpha = 1.0; self.sigma_eps = 0.5

    def _apply_scenario_b(self):
        """场景 B：匹配策略优势 — 基于可观测协变量的选择偏误"""
        self.N = 500; self.T = 10; self.n_cohorts = 3; self.p_never = 0.2
        self.selection_gamma_x1 = 0.8   # ← 强选择
        self.selection_gamma_x2 = 0.5
        self.selection_delta_alpha = 0.0 # 无可观测之外的混淆
        self.tau_base = 0.3
        self.tau_dynamic = 0.0
        self.tau_het_across_cohorts = False
        self.beta_x1 = 0.5; self.beta_x2 = -0.3; self.theta_trend = 0.05
        self.sigma_alpha = 1.0; self.sigma_eps = 0.5

    def _apply_scenario_c(self):
        """场景 C：匹配策略局限 — 不可观测时变混淆 + 缺乏 clean controls"""
        self.N = 500; self.T = 10; self.n_cohorts = 3; self.p_never = 0.0  # 无 never-treated!
        self.selection_gamma_x1 = 0.5
        self.selection_gamma_x2 = 0.3
        self.selection_delta_alpha = 0.8  # ← 强不可观测选择
        self.tau_base = 0.3
        self.tau_dynamic = 0.0
        self.tau_het_across_cohorts = False
        self.beta_x1 = 0.5; self.beta_x2 = -0.3; self.theta_trend = 0.08
        self.sigma_alpha = 1.5; self.sigma_eps = 0.5

    def _apply_scenario_d(self):
        """场景 D：动态效应与异质性 — 效应衰减 + 不同 cohort 效应不同"""
        self.N = 500; self.T = 10; self.n_cohorts = 3; self.p_never = 0.2
        self.selection_gamma_x1 = 0.6
        self.selection_gamma_x2 = 0.4
        self.selection_delta_alpha = 0.3
        self.tau_base = 0.5
        self.tau_dynamic = -0.08  # 效应衰减
        self.tau_het_across_cohorts = True
        self.tau_cohort_multipliers = [0.6, 1.0, 1.4]  # 不同 cohort 不同
        self.beta_x1 = 0.5; self.beta_x2 = -0.3; self.theta_trend = 0.05
        self.sigma_alpha = 1.0; self.sigma_eps = 0.5

    def to_dict(self) -> Dict:
        """导出所有参数为字典 (用于结果记录)"""
        return {
            "N": self.N, "T": self.T,
            "n_cohorts": self.n_cohorts, "p_never": self.p_never,
            "treat_entry_times": self.treat_entry_times,
            "cohort_sizes": self.cohort_sizes,
            "beta_x1": self.beta_x1, "beta_x2": self.beta_x2,
            "theta_trend": self.theta_trend,
            "sigma_alpha": self.sigma_alpha, "sigma_eps": self.sigma_eps,
            "kappa_trend": self.kappa_trend,
            "tau_base": self.tau_base, "tau_dynamic": self.tau_dynamic,
            "tau_het_across_cohorts": self.tau_het_across_cohorts,
            "tau_cohort_multipliers": self.tau_cohort_multipliers,
            "selection_gamma_x1": self.selection_gamma_x1,
            "selection_gamma_x2": self.selection_gamma_x2,
            "selection_delta_alpha": self.selection_delta_alpha,
            "scenario": self.scenario, "seed": self.seed,
        }


# ============================================================================
# 2. DGP 生成函数
# ============================================================================

def generate_panel(config: DGPConfig) -> pd.DataFrame:
    """
    生成交错处理面板数据。

    参数:
        config: DGPConfig 对象

    返回:
        pd.DataFrame, 包含列:
            id, period, Y0, Y1, Y, D, G, cohort, event_time,
            X1, X2, alpha, lambda_t, tau_true
    """
    rng = np.random.default_rng(config.seed)
    N = config.N
    T = config.T
    K = config.n_cohorts

    # ---- 2.1 生成个体层面的固定效应和协变量 ----
    alpha = rng.normal(0, config.sigma_alpha, size=N)   # 不可观测固定效应

    # X1: 连续协变量
    X1 = rng.normal(0, 1, size=N)
    # X2: 二值离散协变量
    X2 = (rng.uniform(0, 1, size=N) > 0.5).astype(float)

    # ---- 2.2 生成处理分配 (组别 G_i) ----
    G = _assign_treatment_groups(
        config, alpha, X1, X2, rng
    )

    # ---- 2.3 生成面板数据结构 ----
    # 创建个体-时期面板
    ids = np.repeat(np.arange(N), T)
    periods = np.tile(np.arange(1, T + 1), N)

    # 映射个体特征到面板
    alpha_i = np.repeat(alpha, T)
    X1_i = np.repeat(X1, T)
    X2_i = np.repeat(X2, T)
    G_i = np.repeat(G, T)

    # 处理指示变量 D_{it}
    D_it = (periods >= G_i).astype(float)
    D_it[G_i == 0] = 0.0  # never-treated

    # 事件时间: t - G_i (处理前为负, never-treated 为 -999)
    event_time = periods - G_i
    event_time[G_i == 0] = -999

    # ---- 2.4 生成时间效应 λ_t ----
    unique_periods = np.arange(1, T + 1)
    lam_t_unique = config.kappa_trend * np.log(unique_periods + 1)
    lam_t_full = np.tile(lam_t_unique, N)

    # ---- 2.5 生成潜在结果 Y_{it}(0) ----
    # 基准 Y(0) + 趋势异质性 (X1 * t)
    Y0 = (
        alpha_i
        + lam_t_full
        + config.beta_x1 * X1_i
        + config.beta_x2 * X2_i
        + config.theta_trend * X1_i * periods
    )

    # ---- 2.6 生成处理效应 τ_{it} ----
    tau_true = _compute_treatment_effects(
        config, G_i, periods, event_time, Y0, X1_i, rng
    )

    # ---- 2.7 生成异质误差与潜在结果 Y_{it}(1) ----
    eps = rng.normal(0, config.sigma_eps, size=N * T)
    Y1 = Y0 + tau_true

    # ---- 2.8 观测结果 ----
    Y = D_it * Y1 + (1 - D_it) * Y0 + eps

    # ---- 2.9 组装数据框 ----
    df = pd.DataFrame({
        "id": ids,
        "period": periods,
        "Y0": Y0,           # 潜在结果 (未处理)
        "Y1": Y1,           # 潜在结果 (已处理)
        "Y": Y,             # 观测结果
        "D": D_it,          # 处理指示变量
        "G": G_i,           # 首次处理时期 (0 = never-treated)
        "event_time": event_time,  # 事件时间
        "X1": X1_i,         # 连续协变量
        "X2": X2_i,         # 离散协变量
        "alpha": alpha_i,   # 个体固定效应
        "lambda_t": lam_t_full,  # 时期固定效应
        "tau_true": tau_true,    # 真实处理效应
        "eps": eps,          # 误差项
    })

    # 添加 cohort 标签
    cohort_labels = ["never-treated"] + [f"cohort_{k+1}" for k in range(K)]
    g_to_label = {0: "never-treated"}
    for k, g_val in enumerate(sorted(set(G[G > 0]))):
        g_to_label[g_val] = f"cohort_{k+1}"
    df["cohort"] = df["G"].map(g_to_label)

    return df


# ============================================================================
# 3. 辅助函数
# ============================================================================

def _assign_treatment_groups(
    config: DGPConfig,
    alpha: np.ndarray,
    X1: np.ndarray,
    X2: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """
    分配处理组别 G_i.

    使用有序 Logit 模型：每个个体属于某个 cohort 的概率取决于
    propensity_score = γ_1 * X1 + γ_2 * X2 + δ * α + noise.
    倾向得分越高的个体越早接受处理（G_i 越小）。
    """
    N = len(alpha)
    K = config.n_cohorts
    p_never = config.p_never

    # 计算选择倾向得分
    propensity = (
        config.selection_gamma_x1 * X1
        + config.selection_gamma_x2 * X2
        + config.selection_delta_alpha * alpha
        + rng.logistic(0, 1, size=N)  # 添加随机项使分配概率化
    )

    # 按倾向得分排序后分配
    order = np.argsort(propensity)[::-1]  # 降序

    G = np.zeros(N, dtype=int)  # 默认 never-treated

    if p_never > 0:
        n_never = int(N * p_never)
        n_treated = N - n_never
    else:
        n_never = 0
        n_treated = N

    # cohort entry times
    entry_times = sorted(config.treat_entry_times)

    # 按顺序分配
    cohort_sizes_n = [max(1, int(n_treated * s)) for s in config.cohort_sizes]
    # 调整使总和等于 n_treated
    diff = n_treated - sum(cohort_sizes_n)
    for i in range(abs(diff)):
        idx = i % len(cohort_sizes_n)
        cohort_sizes_n[idx] += 1 if diff > 0 else -1

    current_idx = 0
    for k in range(K):
        size_k = min(cohort_sizes_n[k], n_treated - current_idx)
        if size_k <= 0:
            break
        cohort_idx = order[current_idx:current_idx + size_k]
        G[cohort_idx] = entry_times[k]
        current_idx += size_k

    # 剩余个体为 never-treated
    if n_never > 0:
        never_idx = order[n_treated:]
        G[never_idx] = 0  # never-treated

    return G


def _compute_treatment_effects(
    config: DGPConfig,
    G_i: np.ndarray,
    periods: np.ndarray,
    event_time: np.ndarray,
    Y0: np.ndarray,
    X1_i: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """
    计算每个个体-时期组合的处理效应 τ_{it}.

    支持三种模式:
    1. 常值 (场景 A/B/C): τ = τ_base
    2. 事件时间线性变化 (场景 D): τ(e) = τ_base + τ_dynamic * e
    3. 异质性: 不同 cohort 的 τ 不同
    4. 与潜在结果成比例 (场景 C 可选): τ ∝ Y(0)
    """
    tau = np.zeros(len(G_i))

    treated_mask = G_i > 0
    treated = np.where(treated_mask)[0]
    ev = event_time[treated]  # e = t - g ≥ 0 when treated

    # 基本处理效应
    tau_base_vec = np.full_like(ev, config.tau_base, dtype=float)

    # 事件时间动态
    if config.tau_dynamic != 0:
        tau_base_vec = tau_base_vec + config.tau_dynamic * ev

    # Cohort 异质性乘数
    if config.tau_het_across_cohorts and config.tau_cohort_multipliers is not None:
        g_vals = G_i[treated]
        unique_g = sorted(set(g_vals[g_vals > 0]))
        for k_val, g_val in enumerate(unique_g):
            if k_val < len(config.tau_cohort_multipliers):
                mask_k = g_vals == g_val
                tau_base_vec[mask_k] *= config.tau_cohort_multipliers[k_val]

    # 场景 C：与 Y0 成比例
    if config.scenario == "C":
        tau_base_vec *= (1.0 + 0.5 * np.abs(Y0[treated]) / np.std(Y0))

    tau[treated] = tau_base_vec

    # 确保处理前无处理效应
    tau[(G_i > 0) & (event_time < 0)] = 0.0

    return tau


# ============================================================================
# 4. 批量生成与汇总
# ============================================================================

def generate_simulation_samples(
    config: DGPConfig,
    n_simulations: int = 1000,
    verbose: bool = True,
) -> List[pd.DataFrame]:
    """
    生成多个独立的模拟样本 (用于 Monte Carlo).

    参数:
        config: DGPConfig 对象
        n_simulations: 模拟次数
        verbose: 是否打印进度

    返回:
        List[pd.DataFrame], 每个元素为一个模拟数据集
    """
    samples = []
    for i in range(n_simulations):
        sim_config = DGPConfig(**{**config.to_dict(), "seed": config.seed + i * 1000})
        df = generate_panel(sim_config)
        df["sim_id"] = i
        samples.append(df)
        if verbose and (i + 1) % 200 == 0:
            print(f"  [DGP] 已完成 {i + 1}/{n_simulations} 次模拟...")
    return samples


# ============================================================================
# 5. 自检与验证
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("DGP 模块自检")
    print("=" * 60)

    for scenario in ["A", "B", "C", "D"]:
        print(f"\n{'─' * 40}")
        print(f"场景 {scenario}")
        print(f"{'─' * 40}")
        cfg = DGPConfig(scenario=scenario)
        df = generate_panel(cfg)

        n_units = df["id"].nunique()
        n_periods = df["period"].nunique()
        n_cohorts = df[df["G"] > 0]["G"].nunique()
        p_never = (df.groupby("id")["D"].max() == 0).mean()

        print(f"  个体数: {n_units}, 时期数: {n_periods}")
        print(f"  处理队列数: {n_cohorts}")
        print(f"  Never-treated 比例: {p_never:.3f}")
        print(f"  处理比例: {df['D'].mean():.3f}")
        print(f"  平均处理效应 (处理期): {df.loc[df['D']==1, 'tau_true'].mean():.4f}")
        print(f"  Y(0) 均值: {df['Y0'].mean():.3f}, 标准差: {df['Y0'].std():.3f}")
        print(f"  Y 均值: {df['Y'].mean():.3f}, 标准差: {df['Y'].std():.3f}")

        # 检查无预期效应
        pre_treat = df[(df["G"] > 0) & (df["event_time"] < 0) & (df["event_time"] > -999)]
        if len(pre_treat) > 0:
            assert (pre_treat["tau_true"] == 0).all(), \
                f"场景 {scenario}: 处理前出现非零处理效应!"

        print(f"  [OK] 无预期效应检验通过")
        print(f"  [OK] 配置参数: N={cfg.N}, T={cfg.T}, cohorts={cfg.n_cohorts}")

    print(f"\n{'=' * 60}")
    print("[OK] 所有场景 DGP 自检通过!")
    print("=" * 60)
