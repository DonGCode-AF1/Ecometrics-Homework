#!/usr/bin/env python3
"""
任务三：Python MC 模拟 — 高效运行器
纯 Python 实现所有 5 种方法的简化版本 + DGP生成 + MC循环 + 聚合可视化
"""

import sys, os, time
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.neighbors import NearestNeighbors
from itertools import product

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                 "task1_dgp", "code"))
from dgp_core import DGPConfig, generate_panel

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
os.makedirs(OUT_DIR, exist_ok=True)

N_SIM = 100  # 每场景模拟次数
SCENARIOS = ["A", "B", "C", "D"]

# ======================================================================
# 简化版方法实现
# ======================================================================

def est_psm_did(df):
    """同期PSM-DID: 对每个cohort在entry时期做PSM"""
    cohorts = sorted(df[df["G"] > 0]["G"].unique())
    atts, ses = [], []
    for g in cohorts:
        treated = df[df["G"] == g]["id"].unique()
        control_pool = df[(df["G"] == 0) | (df["G"] > g)]["id"].unique()
        pre = g - 1
        match_d = df[(df["period"] == pre) & (df["id"].isin(list(treated) + list(control_pool)))]
        match_d["treat_flag"] = match_d["id"].isin(treated).astype(int)
        if match_d["treat_flag"].sum() < 2 or match_d["treat_flag"].sum() == len(match_d):
            continue
        X = match_d[["X1", "X2"]].values
        y = match_d["treat_flag"].values
        try:
            ps = LogisticRegression(C=1e6, max_iter=1000).fit(X, y).predict_proba(X)[:, 1]
        except:
            continue
        # nearest neighbor matching
        ps_t, ps_c = ps[y == 1], ps[y == 0]
        idx_t = np.where(y == 1)[0]
        idx_c = np.where(y == 0)[0]
        if len(ps_c) == 0:
            continue
        matched_c = []
        for psi in ps_t:
            nn = np.argmin(np.abs(ps_c - psi))
            matched_c.append(idx_c[nn])
        matched_idx = np.concatenate([idx_t, np.unique(matched_c)])
        # DID on matched
        did_d = df[(df["id"].isin(match_d.iloc[matched_idx]["id"])) & (df["period"].isin([pre, g]))]
        did_d["post"] = (did_d["period"] >= g).astype(int)
        did_d["treated"] = did_d["id"].isin(treated).astype(int)
        if did_d["treated"].sum() == 0 or did_d["treated"].sum() == len(did_d):
            continue
        X_did = did_d[["treated", "post"]].values
        X_did = np.column_stack([X_did, X_did[:, 0] * X_did[:, 1]])
        try:
            mod = LinearRegression().fit(X_did, did_d["Y"].values)
            atts.append(mod.coef_[2])  # interaction coef
        except:
            continue
    if len(atts) == 0:
        return np.nan, np.nan
    return np.mean(atts), np.std(atts) / np.sqrt(len(atts))

def est_rolling_psm(df):
    """滚动PSM-DID: 每个period重匹配"""
    periods = sorted(df["period"].unique())
    post_effects = []
    for t in periods:
        already = set(df[(df["G"] > 0) & (df["G"] <= t)]["id"].unique())
        not_yet = set(df[(df["G"] == 0) | (df["G"] > t)]["id"].unique())
        if len(already) < 3 or len(not_yet) < 3:
            continue
        pre = max(1, t - 1)
        match_d = df[(df["period"] == pre) & (df["id"].isin(list(already) + list(not_yet)))]
        match_d["treat_flag"] = match_d["id"].isin(already).astype(int)
        if match_d["treat_flag"].sum() == 0 or match_d["treat_flag"].sum() == len(match_d):
            continue
        X, y = match_d[["X1", "X2"]].values, match_d["treat_flag"].values
        try:
            ps = LogisticRegression(C=1e6, max_iter=1000).fit(X, y).predict_proba(X)[:, 1]
        except:
            continue
        ps_t = ps[y == 1]
        idx_c = np.where(y == 0)[0]
        if len(ps_t) == 0 or len(idx_c) == 0:
            continue
        matched = np.unique([idx_c[np.argmin(np.abs(ps[y == 0] - p))] for p in ps_t])
        matched_ids = set(match_d.iloc[np.where(y == 1)[0]]["id"]) | set(match_d.iloc[matched]["id"])
        # compare outcomes at period t
        comp = df[(df["period"] == t) & (df["id"].isin(matched_ids))]
        y_t = comp[comp["id"].isin(already)]["Y"].mean()
        y_c = comp[~comp["id"].isin(already)]["Y"].mean()
        if not np.isnan(y_t) and not np.isnan(y_c):
            post_effects.append(y_t - y_c)
    if len(post_effects) == 0:
        return np.nan, np.nan
    return np.mean(post_effects), np.std(post_effects) / np.sqrt(len(post_effects))

def est_cs_simple(df):
    """简化Callaway-Sant'Anna: group-time ATT, 用never-treated做对照"""
    cohorts = sorted(df[df["G"] > 0]["G"].unique())
    never_ids = set(df[df["G"] == 0]["id"].unique())
    if len(never_ids) < 5:
        # fallback: not-yet-treated
        never_ids = set()
    atts = []
    for g in cohorts:
        treated = set(df[df["G"] == g]["id"].unique())
        pre = g - 1
        control = never_ids if len(never_ids) >= 5 else set(df[(df["G"] == 0) | (df["G"] > g)]["id"].unique())
        for t in range(g, df["period"].max() + 1):
            y_t_pre_t = df[(df["id"].isin(treated)) & (df["period"] == t)]["Y"].mean()
            y_t_pre_g = df[(df["id"].isin(treated)) & (df["period"] == pre)]["Y"].mean()
            y_c_pre_t = df[(df["id"].isin(control)) & (df["period"] == t)]["Y"].mean()
            y_c_pre_g = df[(df["id"].isin(control)) & (df["period"] == pre)]["Y"].mean()
            if not any(np.isnan([y_t_pre_t, y_t_pre_g, y_c_pre_t, y_c_pre_g])):
                atts.append((y_t_pre_t - y_t_pre_g) - (y_c_pre_t - y_c_pre_g))
    if len(atts) == 0:
        return np.nan, np.nan
    return np.mean(atts), np.std(atts) / np.sqrt(len(atts))

def est_bjs_simple(df):
    """简化BJS插补法: 用干净控制估计Y(0)模型, 插补处理观测"""
    clean = df[(df["G"] == 0) | (df["period"] < df["G"])]
    treated_obs = df[df["D"] == 1]
    if len(clean) < 20 or len(treated_obs) == 0:
        return np.nan, np.nan
    # 去均值近似FE
    clean_agg = clean.groupby("id").agg(Y_mean=("Y", "mean"), X1_mean=("X1", "mean"),
                                         X2_mean=("X2", "mean")).reset_index()
    treated_agg = treated_obs.groupby("id").agg(X1_mean=("X1", "mean"),
                                                  X2_mean=("X2", "mean")).reset_index()
    X_c = clean_agg[["X1_mean", "X2_mean"]].values
    y_c = clean_agg["Y_mean"].values
    mod = LinearRegression().fit(X_c, y_c)
    # 插补
    tau_hats = []
    for _, row in treated_obs.iterrows():
        y0_hat = mod.predict([[row["X1"], row["X2"]]])[0]
        tau_hats.append(row["Y"] - y0_hat)
    tau_hats = np.array(tau_hats)
    tau_hats = tau_hats[np.isfinite(tau_hats)]
    if len(tau_hats) == 0:
        return np.nan, np.nan
    return np.mean(tau_hats), np.std(tau_hats) / np.sqrt(len(tau_hats))

def est_twfe_simple(df):
    """简化TWFE: 组内去均值 (within-transformation)"""
    # 计算各维度均值
    y_mean = df["Y"].mean()
    d_mean = df["D"].mean()
    df_temp = df.copy()
    df_temp["y_id"] = df.groupby("id")["Y"].transform("mean")
    df_temp["y_t"] = df.groupby("period")["Y"].transform("mean")
    df_temp["d_id"] = df.groupby("id")["D"].transform("mean")
    df_temp["d_t"] = df.groupby("period")["D"].transform("mean")
    # 去均值
    y_tilde = df_temp["Y"] - df_temp["y_id"] - df_temp["y_t"] + y_mean
    d_tilde = df_temp["D"] - df_temp["d_id"] - df_temp["d_t"] + d_mean
    # OLS
    beta = (d_tilde * y_tilde).sum() / max((d_tilde ** 2).sum(), 1e-10)
    resid = y_tilde - beta * d_tilde
    n = len(y_tilde)
    se = np.sqrt((resid ** 2).sum() / (n - 1) / max((d_tilde ** 2).sum(), 1e-10))
    return beta, se

# ======================================================================
# MC 主循环
# ======================================================================

METHODS = {
    "same_period_psm": est_psm_did,
    "rolling_psm": est_rolling_psm,
    "callaway_santanna": est_cs_simple,
    "bjs_imputation": est_bjs_simple,
    "twfe": est_twfe_simple,
}

def run_mc():
    all_results = []
    for scenario in SCENARIOS:
        print(f"\n{'='*50}")
        print(f"场景 {scenario}: {N_SIM} sims")
        print(f"{'='*50}")
        t0 = time.time()
        for sim in range(N_SIM):
            cfg = DGPConfig(scenario=scenario, seed=42 + sim * 1000)
            df = generate_panel(cfg)
            att_true = df.loc[df["D"] == 1, "tau_true"].mean()
            for m_name, m_fn in METHODS.items():
                att_est, se_est = m_fn(df)
                all_results.append({
                    "scenario": scenario, "sim_id": sim, "method": m_name,
                    "att_est": att_est, "se_est": se_est, "att_true": att_true
                })
            if (sim + 1) % 10 == 0 or sim == 0:
                elapsed = time.time() - t0
                sys.stdout.write(f"\r  [{sim+1}/{N_SIM}] {elapsed:.0f}s")
                sys.stdout.flush()
        elapsed = time.time() - t0
        print(f"  完成: {elapsed:.0f}s")

    results_df = pd.DataFrame(all_results)
    results_df.to_csv(os.path.join(OUT_DIR, "mc_python_results.csv"), index=False)
    print(f"\n结果已保存: {len(results_df)} rows")
    return results_df

if __name__ == "__main__":
    df = run_mc()
