#!/usr/bin/env python3
"""
任务三：MC 结果聚合、统计分析与可视化
"""

import os, sys, glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["SimHei", "Microsoft YaHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
})

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
FIG_DIR = os.path.join(OUT_DIR, "figures")
TBL_DIR = os.path.join(OUT_DIR, "tables")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TBL_DIR, exist_ok=True)

METHOD_COLORS = {
    "same_period_psm": "#2166AC",
    "rolling_psm": "#B2182B",
    "callaway_santanna": "#4DAF4A",
    "bjs_imputation": "#FF7F00",
    "twfe": "#984EA3",
}
METHOD_LABELS = {
    "same_period_psm": "同期PSM-DID",
    "rolling_psm": "滚动PSM-DID",
    "callaway_santanna": "Callaway-Sant'Anna",
    "bjs_imputation": "BJS插补法",
    "twfe": "TWFE(基准)",
}
SCENARIO_COLORS = {"A": "#2166AC", "B": "#B2182B", "C": "#4DAF4A", "D": "#FF7F00"}

def load_results():
    """加载所有 MC 结果文件 (兼容 R 和 Python 格式)"""
    # 优先加载 Python 结果
    py_file = os.path.join(OUT_DIR, "mc_python_results.csv")
    if os.path.exists(py_file):
        df = pd.read_csv(py_file)
        print(f"加载 Python MC 结果: {len(df)} rows")
        return df
    # 否则尝试 R 生成的结果
    pattern = os.path.join(OUT_DIR, "mc_results_*.csv")
    files = glob.glob(pattern)
    if not files:
        raise FileNotFoundError(f"No MC results found in {OUT_DIR}")
    dfs = [pd.read_csv(f) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    print(f"加载了 {len(files)} 个 R 结果文件, {len(df)} 行")
    return df

def compute_metrics(df):
    """按 scenario × method 聚合评估指标"""
    df = df.copy()
    df["bias"] = df["att_est"] - df["att_true"]
    df["covered"] = (np.abs(df["bias"]) <= 1.96 * df["se_est"]).astype(float)

    summary = df.groupby(["scenario", "method"]).agg(
        n_sims=("att_est", "count"),
        n_valid=("att_est", lambda x: x.notna().sum()),
        att_true=("att_true", "mean"),
        att_est_mean=("att_est", "mean"),
        bias_mean=("bias", "mean"),
        bias_median=("bias", "median"),
        rmse=("bias", lambda x: np.sqrt((x**2).mean())),
        mae=("bias", lambda x: x.abs().mean()),
        mc_sd=("att_est", "std"),
        se_mean=("se_est", "mean"),
        se_median=("se_est", "median"),
        coverage=("covered", "mean"),
    ).reset_index()

    summary["coverage"] = summary["coverage"] * 100
    return summary

def plot_bias_rmse_heatmap(summary):
    """图1: Bias和RMSE热力图 — 行=场景, 列=方法"""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    scenarios = ["A", "B", "C", "D"]
    methods = ["same_period_psm", "rolling_psm", "callaway_santanna", "bjs_imputation", "twfe"]

    for ax_idx, metric in enumerate(["bias_mean", "rmse"]):
        ax = axes[ax_idx]
        data = summary.pivot_table(values=metric, index="scenario", columns="method", aggfunc="mean")
        data = data.reindex(index=scenarios, columns=methods)

        im = ax.imshow(data.values, cmap="RdBu_r" if metric == "bias_mean" else "YlOrRd", aspect="auto")

        # 标注数值
        for i in range(len(scenarios)):
            for j in range(len(methods)):
                val = data.values[i, j]
                if not np.isnan(val):
                    ax.text(j, i, f"{val:.3f}", ha="center", va="center",
                            fontsize=9, fontweight="bold",
                            color="white" if abs(val) > 0.1 else "black")

        ax.set_xticks(range(len(methods)))
        ax.set_xticklabels([METHOD_LABELS.get(m, m) for m in methods], rotation=45, ha="right", fontsize=9)
        ax.set_yticks(range(len(scenarios)))
        ax.set_yticklabels([f"场景 {s}" for s in scenarios], fontsize=10)
        ax.set_title("Bias (偏差)" if metric == "bias_mean" else "RMSE (均方根误差)", fontsize=13, fontweight="bold")
        plt.colorbar(im, ax=ax, shrink=0.8)

    fig.suptitle("图1: 各方法在各场景下的 Bias 与 RMSE", fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig1_bias_rmse_heatmap.png"))
    plt.close(fig)
    print("  [OK] 图1: Bias-RMSE 热力图")

def plot_coverage_bars(summary):
    """图2: 95%覆盖率柱状图"""
    fig, ax = plt.subplots(figsize=(14, 6))

    methods = ["same_period_psm", "rolling_psm", "callaway_santanna", "bjs_imputation", "twfe"]
    scenarios = ["A", "B", "C", "D"]

    x = np.arange(len(scenarios))
    width = 0.15
    for i, m in enumerate(methods):
        cov_vals = []
        for s in scenarios:
            row = summary[(summary["scenario"] == s) & (summary["method"] == m)]
            cov_vals.append(row["coverage"].values[0] if len(row) > 0 else np.nan)
        bars = ax.bar(x + i * width, cov_vals, width, label=METHOD_LABELS.get(m, m),
                      color=METHOD_COLORS.get(m, "#999"), alpha=0.85)
        for bar, val in zip(bars, cov_vals):
            if not np.isnan(val):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                        f"{val:.0f}%", ha="center", fontsize=8)

    ax.axhline(y=95, color="red", linestyle="--", linewidth=1, alpha=0.7, label="名义 95%")
    ax.set_xticks(x + width * 2)
    ax.set_xticklabels([f"场景 {s}" for s in scenarios], fontsize=11)
    ax.set_ylabel("Coverage (%)")
    ax.set_title("图2: 95% 置信区间覆盖率", fontsize=14, fontweight="bold")
    ax.legend(fontsize=8, ncol=3, loc="lower right")
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig2_coverage_bars.png"))
    plt.close(fig)
    print("  [OK] 图2: 覆盖率柱状图")

def plot_estimation_distribution(df):
    """图3: 估计值分布箱线图 (场景B和D为重点)"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.flatten()

    for ax_idx, scenario in enumerate(["A", "B", "C", "D"]):
        ax = axes[ax_idx]
        sub = df[df["scenario"] == scenario].copy()
        att_true = sub["att_true"].mean()

        methods_ordered = ["same_period_psm", "rolling_psm", "callaway_santanna", "bjs_imputation", "twfe"]
        data_for_box = [sub[sub["method"] == m]["att_est"].dropna().values for m in methods_ordered]
        labels = [METHOD_LABELS.get(m, m) for m in methods_ordered]

        bp = ax.boxplot(data_for_box, labels=labels, patch_artist=True, showfliers=False)
        for patch, m in zip(bp["boxes"], methods_ordered):
            patch.set_facecolor(METHOD_COLORS.get(m, "#999"))
            patch.set_alpha(0.7)

        ax.axhline(y=att_true, color="red", linestyle="--", linewidth=2, alpha=0.8, label=f"真值={att_true:.3f}")
        ax.set_title(f"场景 {scenario}", fontweight="bold", fontsize=12)
        ax.set_ylabel("ATT 估计值")
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3, axis="y")
        ax.tick_params(axis="x", rotation=45)

    fig.suptitle("图3: 各方法 ATT 估计值分布 (箱线图, 500次MC)", fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig3_estimation_distribution.png"))
    plt.close(fig)
    print("  [OK] 图3: 估计值分布箱线图")

def plot_twfe_decomposition_narrative(df):
    """图4: TWFE偏误分解 — 场景间对比"""
    fig, ax = plt.subplots(figsize=(10, 6))

    methods_ordered = ["same_period_psm", "rolling_psm", "callaway_santanna", "bjs_imputation", "twfe"]
    scenarios = ["A", "B", "C", "D"]

    bias_data = {}
    for s in scenarios:
        sub = df[df["scenario"] == s]
        biases = []
        for m in methods_ordered:
            msub = sub[sub["method"] == m]
            bias_val = (msub["att_est"] - msub["att_true"]).mean()
            biases.append(bias_val if not pd.isna(bias_val) else 0)
        bias_data[s] = biases

    x = np.arange(len(methods_ordered))
    width = 0.2
    for i, s in enumerate(scenarios):
        bars = ax.bar(x + i * width, bias_data[s], width,
                      label=f"场景 {s}", color=SCENARIO_COLORS[s], alpha=0.85)
        for bar, val in zip(bars, bias_data[s]):
            y_pos = bar.get_height() if bar.get_height() > 0 else bar.get_height() - 0.02
            ax.text(bar.get_x() + bar.get_width()/2, y_pos,
                    f"{val:+.3f}", ha="center", fontsize=7,
                    va="bottom" if bar.get_height() > 0 else "top")

    ax.axhline(y=0, color="black", linestyle="-", linewidth=0.8)
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels([METHOD_LABELS.get(m, m) for m in methods_ordered], rotation=45, ha="right", fontsize=10)
    ax.set_ylabel("Average Bias")
    ax.set_title("图4: 四场景偏差比较 — 哪些方法在哪些条件下失效?", fontsize=14, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig4_bias_comparison.png"))
    plt.close(fig)
    print("  [OK] 图4: 偏差对比图")

def plot_rmse_vs_bias_scatter(summary):
    """图5: Bias-RMSE散点图 — 每个点代表一个方法的场景表现"""
    fig, ax = plt.subplots(figsize=(10, 8))

    for m in summary["method"].unique():
        msub = summary[summary["method"] == m]
        ax.scatter(msub["bias_mean"].abs(), msub["rmse"],
                   s=120, color=METHOD_COLORS.get(m, "#999"),
                   label=METHOD_LABELS.get(m, m), alpha=0.8, edgecolors="black", linewidth=0.5)
        for _, row in msub.iterrows():
            ax.annotate(f"S{row['scenario']}", (abs(row["bias_mean"]) + 0.002, row["rmse"]),
                        fontsize=8, ha="left")

    ax.set_xlabel("|Bias| (绝对偏差)", fontsize=12)
    ax.set_ylabel("RMSE", fontsize=12)
    ax.set_title("图5: 偏误-方差权衡 (Bias-RMSE Space)", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)

    # 理想区域箭头
    ax.annotate("← 更优", xy=(0.02, 0.05), xycoords="axes fraction",
                fontsize=11, color="green", fontweight="bold")

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig5_bias_rmse_scatter.png"))
    plt.close(fig)
    print("  [OK] 图5: Bias-RMSE散点图")

def main():
    print("=" * 60)
    print("任务三: MC 结果聚合与可视化")
    print("=" * 60)

    df = load_results()
    summary = compute_metrics(df)

    # 保存汇总表
    summary.to_csv(os.path.join(TBL_DIR, "mc_summary_table.csv"), index=False)
    print(f"  汇总表已保存: {len(summary)} rows")

    # 打印关键结果
    print("\n--- 核心结果 ---")
    key_cols = ["scenario", "method", "bias_mean", "rmse", "coverage"]
    print(summary[key_cols].to_string(index=False))

    # 生成图表
    print("\n--- 生成图表 ---")
    plot_bias_rmse_heatmap(summary)
    plot_coverage_bars(summary)
    plot_estimation_distribution(df)
    plot_twfe_decomposition_narrative(df)
    plot_rmse_vs_bias_scatter(summary)

    print(f"\n全部图表已保存至: {FIG_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()
