#!/usr/bin/env python3
"""
=============================================================================
任务一：交错处理 DGP 设计 — 演示与可视化脚本
=============================================================================
该脚本:
  1. 为四个场景 (A/B/C/D) 各生成一个示例数据集
  2. 输出描述性统计表
  3. 生成可视化图表:
     - 处理时序分布图
     - 各 cohort 的 Y 均值轨迹
     - 处理效应事件研究图
     - 协变量平衡性对比 (场景 B 特别展示)
  4. 将图表保存到 task1_dgp/output/figures/
=============================================================================
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 非交互后端
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os
import sys

# 确保可以导入同目录下的模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dgp_core import DGPConfig, generate_panel

# ============================================================================
# 0. 全局绘图设置
# ============================================================================

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["SimHei", "Microsoft YaHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "font.size": 10,
})

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
FIGURES_DIR = os.path.join(OUTPUT_DIR, "figures")
TABLES_DIR = os.path.join(OUTPUT_DIR, "tables")

os.makedirs(FIGURES_DIR, exist_ok=True)
os.makedirs(TABLES_DIR, exist_ok=True)

SCENARIO_COLORS = {"A": "#2166AC", "B": "#B2182B", "C": "#4DAF4A", "D": "#FF7F00"}
COHORT_PALETTE = ["#2166AC", "#B2182B", "#4DAF4A", "#FF7F00", "#984EA3"]

# ============================================================================
# 1. 生成数据
# ============================================================================

def main():
    print("=" * 60)
    print("任务一 DGP 演示: 生成示例数据 + 可视化")
    print("=" * 60)

    # ---- 1.1 为四个场景生成数据 ----
    datasets = {}
    configs = {}

    for scenario in ["A", "B", "C", "D"]:
        print(f"\n生成场景 {scenario} 数据...")
        cfg = DGPConfig(scenario=scenario, seed=42)
        configs[scenario] = cfg
        df = generate_panel(cfg)
        datasets[scenario] = df

    # ---- 1.2 描述性统计表 ----
    generate_descriptive_table(datasets, configs)

    # ---- 1.3 可视化 ----
    print("\n生成图表...")

    # 图 1: 处理时序分布 (Treatment Timing)
    fig1 = plot_treatment_timing(datasets)
    fig1.savefig(os.path.join(FIGURES_DIR, "fig1_treatment_timing.png"))
    plt.close(fig1)
    print("  [OK] 图1: 处理时序分布")

    # 图 2: 各场景各 cohort 的 Y 均值轨迹
    fig2 = plot_outcome_trajectories(datasets)
    fig2.savefig(os.path.join(FIGURES_DIR, "fig2_outcome_trajectories.png"))
    plt.close(fig2)
    print("  [OK] 图2: 结果变量均值轨迹")

    # 图 3: 事件研究图 (处理效应 vs 事件时间)
    fig3 = plot_event_study(datasets)
    fig3.savefig(os.path.join(FIGURES_DIR, "fig3_event_study.png"))
    plt.close(fig3)
    print("  [OK] 图3: 事件研究图 (真实处理效应)")

    # 图 4: 协变量平衡性对比 (场景 B)
    fig4 = plot_covariate_balance(datasets["B"])
    fig4.savefig(os.path.join(FIGURES_DIR, "fig4_covariate_balance_scenarioB.png"))
    plt.close(fig4)
    print("  [OK] 图4: 场景B协变量平衡性")

    # 图 5: 四场景处理效应异质性对比
    fig5 = plot_heterogeneity_comparison(datasets)
    fig5.savefig(os.path.join(FIGURES_DIR, "fig5_heterogeneity_comparison.png"))
    plt.close(fig5)
    print("  [OK] 图5: 四场景处理效应异质性对比")

    # 图 6: DGP 结构示意图 (场景 A 为例)
    fig6 = plot_dgp_structure(datasets["A"])
    fig6.savefig(os.path.join(FIGURES_DIR, "fig6_dgp_structure.png"))
    plt.close(fig6)
    print("  [OK] 图6: DGP 结构示意图")

    print(f"\n所有图表已保存至: {FIGURES_DIR}")
    print("=" * 60)


# ============================================================================
# 2. 描述性统计表
# ============================================================================

def generate_descriptive_table(datasets, configs):
    """生成描述性统计表并保存为 CSV"""
    rows = []
    for scenario in ["A", "B", "C", "D"]:
        df = datasets[scenario]
        cfg = configs[scenario]

        # 按时期汇总
        for period in sorted(df["period"].unique()):
            sub = df[df["period"] == period]
            rows.append({
                "场景": scenario,
                "时期": period,
                "处理比例": round(sub["D"].mean(), 4),
                "Y均值": round(sub["Y"].mean(), 4),
                "Y标准差": round(sub["Y"].std(), 4),
                "Y0均值": round(sub["Y0"].mean(), 4),
                "tau均值(处理期)": round(sub.loc[sub["D"] == 1, "tau_true"].mean() if sub["D"].sum() > 0 else 0, 4),
                "X1均值": round(sub["X1"].mean(), 4),
                "X2均值": round(sub["X2"].mean(), 4),
            })

    summary = pd.DataFrame(rows)
    summary.to_csv(os.path.join(TABLES_DIR, "descriptive_stats.csv"), index=False, encoding="utf-8-sig")

    # 场景级汇总
    scene_summary = []
    for scenario in ["A", "B", "C", "D"]:
        df = datasets[scenario]
        cfg = configs[scenario]
        n_treated = (df.groupby("id")["D"].max() == 1).sum()
        n_never = (df.groupby("id")["D"].max() == 0).sum()
        n_cohorts = df[df["G"] > 0]["G"].nunique()

        scene_summary.append({
            "场景": scenario,
            "个体数": cfg.N,
            "时期数": cfg.T,
            "处理队列数": n_cohorts,
            "处理个体数": n_treated,
            "从未处理个体数": n_never,
            "处理比例": round(df["D"].mean(), 4),
            "平均处理效应": round(df.loc[df["D"] == 1, "tau_true"].mean(), 4),
            "选择系数_X1": cfg.selection_gamma_x1,
            "选择系数_X2": cfg.selection_gamma_x2,
            "选择系数_alpha": cfg.selection_delta_alpha,
            "效应异质性": "是" if cfg.tau_het_across_cohorts else "否",
            "效应动态变化": "是" if cfg.tau_dynamic != 0 else "否",
        })

    scene_df = pd.DataFrame(scene_summary)
    scene_df.to_csv(os.path.join(TABLES_DIR, "scenario_summary.csv"), index=False, encoding="utf-8-sig")
    print("  [OK] 描述性统计表已保存")


# ============================================================================
# 3. 可视化函数
# ============================================================================

def plot_treatment_timing(datasets):
    """图1: 处理时序分布 — 展示各场景的 cohort 进入时间"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    axes = axes.flatten()

    for ax, (scenario, df) in zip(axes, datasets.items()):
        # 统计每个 (G, period) 的处理个体数
        treated = df[df["D"] == 1]
        timing = treated.groupby(["G", "period"]).size().unstack(fill_value=0)

        ax.set_title(f"场景 {scenario}", fontweight="bold", fontsize=12)
        if len(timing) > 0:
            im = ax.imshow(timing.values, aspect="auto", cmap="YlOrRd")
            ax.set_xticks(range(df["period"].nunique()))
            ax.set_xticklabels(sorted(df["period"].unique()), fontsize=7)
            ax.set_xlabel("时期")
            ax.set_ylabel("处理时点 G")
        ax.grid(False)

    fig.suptitle("图1: 各场景处理时序分布 (Treatment Timing)", fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


def plot_outcome_trajectories(datasets):
    """图2: 各场景各 cohort 的 Y 均值轨迹"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), sharex=True)
    axes = axes.flatten()

    for ax, (scenario, df) in zip(axes, datasets.items()):
        cohorts = sorted(df["cohort"].unique(), key=lambda c: (
            0 if c == "never-treated" else int(c.split("_")[1])
        ))

        for i, cohort in enumerate(cohorts):
            sub = df[df["cohort"] == cohort]
            y_mean = sub.groupby("period")["Y"].mean()

            is_never = "never-treated" in cohort
            linestyle = "--" if is_never else "-"
            linewidth = 1.5 if not is_never else 0.8
            alpha = 0.9 if not is_never else 0.5
            label = cohort

            ax.plot(y_mean.index, y_mean.values,
                    linestyle=linestyle, linewidth=linewidth, alpha=alpha,
                    color=COHORT_PALETTE[i % len(COHORT_PALETTE)],
                    marker="o" if not is_never else "None",
                    markersize=4 if not is_never else 0,
                    label=label)

        ax.set_title(f"场景 {scenario}", fontweight="bold", fontsize=12)
        ax.set_xlabel("时期")
        ax.set_ylabel("Y 均值")
        ax.legend(fontsize=7, loc="upper left", ncol=2)
        ax.grid(True, alpha=0.3)

    fig.suptitle("图2: 各场景各 Cohort 的结果变量均值轨迹", fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


def plot_event_study(datasets):
    """图3: 事件研究图 — 展示真实处理效应 vs 事件时间"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    for ax, (scenario, df) in zip(axes, datasets.items()):
        treated = df[df["G"] > 0]
        event_times = sorted(treated["event_time"].unique())
        event_times = [e for e in event_times if -5 <= e <= 8]  # 修剪窗口

        means, cis_low, cis_high = [], [], []
        for et in event_times:
            sub = treated[treated["event_time"] == et]
            tau_val = sub["tau_true"].mean()
            se_val = sub["tau_true"].std() / np.sqrt(len(sub))
            means.append(tau_val)
            cis_low.append(tau_val - 1.96 * se_val)
            cis_high.append(tau_val + 1.96 * se_val)

        ax.axvline(x=-0.5, color="red", linestyle="--", alpha=0.5, linewidth=1, label="处理时点")
        ax.axhline(y=0, color="gray", linestyle="-", alpha=0.3, linewidth=1)
        ax.errorbar(range(len(event_times)), means,
                    yerr=[np.array(means) - np.array(cis_low), np.array(cis_high) - np.array(means)],
                    fmt="o-", color=SCENARIO_COLORS[scenario], capsize=3, markersize=5, linewidth=1.5)
        ax.set_xticks(range(len(event_times)))
        ax.set_xticklabels([str(e) for e in event_times], fontsize=8, rotation=45)
        ax.set_title(f"场景 {scenario}", fontweight="bold", fontsize=12)
        ax.set_xlabel("事件时间 (t - G)")
        ax.set_ylabel("真实处理效应 τ")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    fig.suptitle("图3: 事件研究图 — 各场景真实处理效应 (τ_true by Event Time)",
                 fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


def plot_covariate_balance(df):
    """图4: 场景B协变量平衡性 — 展示处理组vs控制组的协变量差异"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # 4.1 X1分布: 处理组 vs 从未处理
    ax = axes[0, 0]
    never = df[df["cohort"] == "never-treated"].drop_duplicates("id")["X1"]
    treated = df[df["cohort"] != "never-treated"].drop_duplicates("id")["X1"]
    ax.hist(never, bins=30, alpha=0.5, label="Never-treated", color="#2166AC", density=True)
    ax.hist(treated, bins=30, alpha=0.5, label="Treated", color="#B2182B", density=True)
    ax.set_title("X1 (连续协变量) 分布对比", fontsize=11)
    ax.legend(fontsize=8)
    ax.set_xlabel("X1")

    # 4.2 X2分布
    ax = axes[0, 1]
    never_x2 = df[df["cohort"] == "never-treated"].drop_duplicates("id")["X2"]
    treated_x2 = df[df["cohort"] != "never-treated"].drop_duplicates("id")["X2"]
    x2_data = pd.DataFrame({
        "组别": ["从未处理"] * len(never_x2) + ["处理组"] * len(treated_x2),
        "X2": pd.concat([never_x2, treated_x2]).values,
    })
    for label, grp in x2_data.groupby("组别"):
        props = grp["X2"].value_counts(normalize=True).sort_index()
        ax.bar([f"{int(k)}" if props.index.name == "X2" else str(i) for i, k in enumerate(props.index)],
               props.values, alpha=0.7, label=label)
    ax.set_title("X2 (离散协变量) 分布对比", fontsize=11)
    ax.legend(fontsize=8)
    ax.set_xlabel("X2 = 1 的比例")
    ax.set_ylabel("比例")

    # 4.3 标准化差异 (Standardized Difference)
    ax = axes[1, 0]
    for period in [1, 5, 10]:
        sub = df[df["period"] == period]
        treated_sub = sub[sub["cohort"] != "never-treated"]
        never_sub = sub[sub["cohort"] == "never-treated"]

        std_diff_x1 = (treated_sub["X1"].mean() - never_sub["X1"].mean()) / \
                       np.sqrt((treated_sub["X1"].var() + never_sub["X1"].var()) / 2) if len(never_sub) > 0 else np.nan
        std_diff_x2 = (treated_sub["X2"].mean() - never_sub["X2"].mean()) / \
                       np.sqrt((treated_sub["X2"].var() + never_sub["X2"].var()) / 2) if len(never_sub) > 0 else np.nan

        ax.barh([f"X1 (t={period})", f"X2 (t={period})"], [std_diff_x1, std_diff_x2],
                color=[COHORT_PALETTE[period % 5], COHORT_PALETTE[(period + 1) % 5]], alpha=0.7)
    ax.axvline(x=0.1, color="red", linestyle="--", alpha=0.5, label="|0.1| 阈值")
    ax.axvline(x=-0.1, color="red", linestyle="--", alpha=0.5)
    ax.set_title("协变量标准化差异 (处理后 vs 从未处理)", fontsize=11)
    ax.legend(fontsize=8)

    # 4.4 倾向得分分布 (粗略)
    ax = axes[1, 1]
    X1_vals = df.drop_duplicates("id")["X1"].values
    X2_vals = df.drop_duplicates("id")["X2"].values
    alpha_vals = df.drop_duplicates("id")["alpha"].values
    # 用 logistic 函数近似倾向得分
    prop_score = 1.0 / (1.0 + np.exp(-(0.8 * X1_vals + 0.5 * X2_vals)))
    is_treated = df.drop_duplicates("id")["cohort"].values != "never-treated"
    ax.hist(prop_score[is_treated], bins=30, alpha=0.5, label="处理组", color="#B2182B", density=True)
    ax.hist(prop_score[~is_treated], bins=30, alpha=0.5, label="从未处理", color="#2166AC", density=True)
    ax.set_title("粗略倾向得分分布 (场景B)", fontsize=11)
    ax.legend(fontsize=8)
    ax.set_xlabel("倾向得分")
    ax.set_ylabel("密度")

    fig.suptitle("图4: 场景B 协变量平衡性诊断", fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


def plot_heterogeneity_comparison(datasets):
    """图5: 四场景处理效应异质性对比"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    for ax, (scenario, df) in zip(axes, datasets.items()):
        treated = df[df["D"] == 1]

        # 按 cohort 分组展示处理效应分布
        cohorts = sorted(treated["cohort"].unique(), key=lambda c: int(c.split("_")[1]) if "_" in c else 0)
        positions = []
        labels = []
        for i, cohort in enumerate(cohorts):
            tau_vals = treated[treated["cohort"] == cohort]["tau_true"].values
            pos = i + 1
            positions.append(pos)
            labels.append(cohort)
            bp = ax.boxplot([tau_vals], positions=[pos], widths=0.6,
                            patch_artist=True, showfliers=False,
                            boxprops=dict(facecolor=COHORT_PALETTE[i % len(COHORT_PALETTE)], alpha=0.7))

        ax.set_xticks(positions)
        ax.set_xticklabels(labels, fontsize=8, rotation=20)
        ax.set_title(f"场景 {scenario}", fontweight="bold", fontsize=12)
        ax.set_ylabel("处理效应 τ_true")
        ax.axhline(y=0, color="gray", linestyle="-", alpha=0.3)
        ax.grid(True, alpha=0.3, axis="y")

    fig.suptitle("图5: 四场景处理效应异质性对比 (按 Cohort 分组)",
                 fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


def plot_dgp_structure(df):
    """图6: DGP 结构示意图 — 分解 Y = Y0 + τ*D + ε"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 选取一个 treated 个体和一个 never-treated 个体
    treated_id = df[df["G"] > 0]["id"].iloc[0]
    never_id = df[df["G"] == 0]["id"].iloc[0]

    ids_to_plot = [treated_id, never_id]
    titles = ["处理个体 (Treated Unit)", "从未处理个体 (Never-treated Unit)"]

    for row, (uid, title) in enumerate(zip(ids_to_plot, titles)):
        sub = df[df["id"] == uid].sort_values("period")

        # 左侧：分解
        ax = axes[row, 0]
        ax.plot(sub["period"], sub["Y0"], "b-", linewidth=1.5, label="Y(0) 潜在结果", alpha=0.7)
        ax.plot(sub["period"], sub["Y"], "k-", linewidth=2, label="Y 观测结果")
        if (sub["D"] > 0).any():
            ax.plot(sub["period"], sub["Y1"], "r--", linewidth=1.5, label="Y(1) 潜在结果", alpha=0.7)
            treat_time = sub[sub["D"] == 1]["period"].min()
            ax.axvline(x=treat_time, color="green", linestyle="--", alpha=0.5, linewidth=1.5, label=f"处理时点 G={int(treat_time)}")
        ax.set_title(f"{title} — 潜在结果分解", fontsize=11)
        ax.set_xlabel("时期"); ax.set_ylabel("结果 Y")
        ax.legend(fontsize=7)
        ax.grid(True, alpha=0.3)

        # 右侧：处理效应 tau
        ax = axes[row, 1]
        ax.bar(sub["period"], sub["tau_true"], color="#B2182B", alpha=0.7, width=0.6)
        ax.axhline(y=0, color="gray", linestyle="-", alpha=0.3)
        ax.set_title(f"{title} — 真实处理效应 τ_true", fontsize=11)
        ax.set_xlabel("时期"); ax.set_ylabel("τ_true")
        ax.grid(True, alpha=0.3, axis="y")

    fig.suptitle("图6: DGP 结构示意图 — 潜在结果与处理效应分解",
                 fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig


# ============================================================================
# 4. DGP 方程文档输出
# ============================================================================

def generate_equation_doc():
    """生成 DGP 方程文档 (Markdown 格式)"""
    doc = r"""# 交错处理 DGP 方程文档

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
"""

    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "notes", "dgp_equation_doc.md"),
              "w", encoding="utf-8") as f:
        f.write(doc)
    print("  [OK] DGP 方程文档已保存至 task1_dgp/notes/dgp_equation_doc.md")


# ============================================================================
# 5. 运行
# ============================================================================

if __name__ == "__main__":
    generate_equation_doc()
    main()
