#!/usr/bin/env python3
"""
LWZ (2019) 复现 + 现代 DID 扩展
================================
策略:
  - TWFE: 组内去均值 (within-transformation), 避免 15K 虚拟变量内存爆炸
  - Goodman-Bacon: 按 cohort×cohort 枚举所有 2×2 DID
  - CS: 简化版 group-time ATT (never-treated 作对照)
  - BJS: 干净控制组 FE 回归 + 插补
  - PSM-DID: 用 k, l 作匹配协变量
"""

import pandas as pd, numpy as np, os, sys
from sklearn.linear_model import LinearRegression, LogisticRegression
from collections import defaultdict

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "data", "original", "data", "data")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
os.makedirs(OUT, exist_ok=True)

# ======================================================================
# 数据加载
# ======================================================================

def load_village():
    df = pd.read_stata(os.path.join(DATA, "village_above.dta"))
    df = df.sort_values(["village", "year"])
    ft = df[df["sez"] == 1].groupby("village")["year"].min()
    df["first_treat"] = df["village"].map(ft).fillna(0).astype(int)
    df["cohort"] = df["first_treat"].apply(lambda g: f"cohort_{g}" if g > 0 else "never")
    df["D"] = ((df["first_treat"] > 0) & (df["year"] >= df["first_treat"])).astype(int)
    # 确保 cty_year 以整数形式存在
    if "cty_year" in df.columns:
        df["cty_year"] = df["cty_year"].astype(int)
    return df

def load_county():
    df = pd.read_stata(os.path.join(DATA, "county_above.dta"))
    df = df.sort_values(["cty", "year"])
    ft = df[df["sez"] == 1].groupby("cty")["year"].min()
    df["first_treat"] = df["cty"].map(ft).fillna(0).astype(int)
    df["D"] = ((df["first_treat"] > 0) & (df["year"] >= df["first_treat"])).astype(int)
    return df

# ======================================================================
# 1. TWFE via within-transformation
# ======================================================================

def twfe_within(df, y_var, unit_col, time_col, treat_col, fe_vars=None):
    """
    TWFE 组内去均值估计:
    y_tilde = y - mean_y_unit - mean_y_time + mean_y_overall (if fe_vars is None)
    或加上额外 FE 变量
    """
    df = df[[unit_col, time_col, treat_col, y_var] + (fe_vars or [])].dropna().copy()
    y = df[y_var].values
    d = df[treat_col].values
    n = len(y)

    # Step 1: remove unit FE
    g_unit = df.groupby(unit_col)
    y = y - g_unit[y_var].transform("mean").values
    d = d - g_unit[treat_col].transform("mean").values

    # Step 2: remove time FE (or cty×year FE)
    if fe_vars:
        for fv in fe_vars:
            g_fe = df.groupby(fv)
            y = y - g_fe[y_var].transform("mean").values + y.mean()
            d = d - g_fe[treat_col].transform("mean").values + d.mean()
            # re-center
            y = y - y.mean()
            d = d - d.mean()
    else:
        g_time = df.groupby(time_col)
        y_mean = y.mean()
        d_mean = d.mean()
        y = y - g_time[y_var].transform("mean").values + y_mean
        d = d - g_time[treat_col].transform("mean").values + d_mean
        y = y - y.mean()
        d = d - d.mean()

    # OLS
    beta = (d * y).sum() / max((d ** 2).sum(), 1e-10)
    resid = y - beta * d
    se = np.sqrt((resid ** 2).sum() / (n - 1) / max((d ** 2).sum(), 1e-10))
    return beta, se

# ======================================================================
# 2. Goodman-Bacon 分解
# ======================================================================

def goodman_bacon(df, y_var):
    """Goodman-Bacon (2021) 分解"""
    df = df.copy()
    cohorts = sorted(df[df["first_treat"] > 0]["first_treat"].unique())
    n_total = len(df)

    comps = []
    # (a) Treated vs Never
    for g in cohorts:
        sub = df[(df["first_treat"] == g) | (df["first_treat"] == 0)]
        pre = sub[sub["year"] < g]
        post = sub[sub["year"] >= g]
        if len(pre) > 0 and len(post) > 0:
            did = ((post[post["first_treat"] == g][y_var].mean() -
                    pre[pre["first_treat"] == g][y_var].mean()) -
                   (post[post["first_treat"] == 0][y_var].mean() -
                    pre[pre["first_treat"] == 0][y_var].mean()))
            w = len(sub) / n_total
            comps.append({"type": f"T{g}_vs_Never", "did": did, "weight": w, "sign": "+"})

    # (b) Late vs Early treated (负权重来源!)
    for i, ge in enumerate(cohorts):
        for gl in cohorts[i+1:]:
            sub = df[(df["first_treat"].isin([ge, gl])) &
                     (df["year"] >= ge) & (df["year"] < gl)]
            if len(sub) > 0:
                did = (sub[sub["first_treat"] == gl][y_var].mean() -
                       sub[sub["first_treat"] == ge][y_var].mean())
                w = len(sub) / n_total
                comps.append({"type": f"T{gl}_vs_T{ge}(late)", "did": did, "weight": -w, "sign": "NEGATIVE!"})

    return comps

# ======================================================================
# 3. Callaway-Sant'Anna group-time ATT
# ======================================================================

def cs_estimate(df, y_var):
    """简化 CS: group-time ATT, never-treated 作对照"""
    cohorts = sorted(df[df["first_treat"] > 0]["first_treat"].unique())
    never = df[df["first_treat"] == 0]
    atts = []
    for g in cohorts:
        treated = df[df["first_treat"] == g]
        pre = g - 1
        for t in range(g, df["year"].max() + 1):
            ytt = treated[treated["year"] == t][y_var].mean()
            ytp = treated[treated["year"] == pre][y_var].mean()
            yct = never[never["year"] == t][y_var].mean()
            ycp = never[never["year"] == pre][y_var].mean()
            if not any(np.isnan([ytt, ytp, yct, ycp])):
                atts.append((ytt - ytp) - (yct - ycp))
    return np.mean(atts) if atts else np.nan

# ======================================================================
# 4. BJS 插补法 (简化)
# ======================================================================

def bjs_estimate(df, y_var):
    """BJS: 干净控制 FE 回归 + 反事实插补"""
    df = df.copy()
    clean = df[(df["first_treat"] == 0) | (df["year"] < df["first_treat"])].dropna(subset=[y_var])
    treated = df[df["D"] == 1].dropna(subset=[y_var])
    if len(clean) < 10 or len(treated) == 0:
        return np.nan

    # 去 village + year 均值 (近似 FE)
    v_mean_all = df.groupby("village")[y_var].transform("mean")
    t_mean_all = df.groupby("year")[y_var].transform("mean")
    y_overall = df[y_var].mean()
    y_clean = clean[y_var] - v_mean_all[clean.index] - t_mean_all[clean.index] + y_overall
    y_clean = y_clean.dropna()

    if len(y_clean) < 10:
        return np.nan

    # 年份 dummies
    yr_dummies = pd.get_dummies(clean.loc[y_clean.index, "year"], prefix="yr", drop_first=True)
    X_c = yr_dummies.values.astype(float)
    mod = LinearRegression().fit(X_c, y_clean.values)

    # 插补 treated
    yr_dummies_t = pd.get_dummies(treated["year"], prefix="yr", drop_first=True)
    for c in yr_dummies.columns:
        if c not in yr_dummies_t.columns:
            yr_dummies_t[c] = 0
    yr_dummies_t = yr_dummies_t[yr_dummies.columns].astype(float)
    y0_hat = mod.predict(yr_dummies_t.values)

    tau = treated[y_var].values - y0_hat
    tau = tau[np.isfinite(tau)]
    return np.mean(tau) if len(tau) > 0 else np.nan

# ======================================================================
# 5. PSM-DID
# ======================================================================

def psm_did_estimate(df, y_var, cov_vars):
    """PSM-DID: 用协变量匹配 + DID"""
    cohorts = sorted(df[df["first_treat"] > 0]["first_treat"].unique())
    atts = []
    for g in cohorts:
        treated_ids = set(df[df["first_treat"] == g]["village"].unique())
        control_ids = set(df[(df["first_treat"] == 0)]["village"].unique())
        pre = g - 1
        match_d = df[(df["year"] == pre) & (df["village"].isin(treated_ids | control_ids))]
        match_d["tflag"] = match_d["village"].isin(treated_ids).astype(int)
        if match_d["tflag"].sum() < 3 or match_d["tflag"].sum() == len(match_d):
            continue
        X = match_d[cov_vars].fillna(0).values
        y_tflag = match_d["tflag"].values
        try:
            ps = LogisticRegression(C=1e6, max_iter=2000).fit(X, y_tflag).predict_proba(X)[:, 1]
        except:
            continue
        ps_t, ps_c = ps[y_tflag == 1], ps[y_tflag == 0]
        idx_c = np.where(y_tflag == 0)[0]
        if len(ps_c) == 0: continue
        matched = [idx_c[np.argmin(np.abs(ps_c - p))] for p in ps_t]
        matched_ids = set(match_d.iloc[np.where(y_tflag == 1)[0]]["village"]) | \
                      set(match_d.iloc[matched]["village"])
        for t in range(g, df["year"].max() + 1):
            comp = df[(df["year"] == t) & (df["village"].isin(matched_ids))]
            y_t = comp[comp["first_treat"] == g][y_var].mean()
            y_c = comp[comp["first_treat"] == 0][y_var].mean()
            y_t_pre = match_d[(match_d["village"].isin(treated_ids))][y_var].mean()
            y_c_pre = match_d[(match_d["village"].isin(control_ids) &
                               match_d["village"].isin(matched_ids))][y_var].mean()
            if not any(np.isnan([y_t, y_c, y_t_pre, y_c_pre])):
                atts.append((y_t - y_t_pre) - (y_c - y_c_pre))
    return np.mean(atts) if atts else np.nan

# ======================================================================
# 6. 主分析
# ======================================================================

def main():
    print("=" * 65)
    print("  LWZ (2019) 复现 + 现代 DID 扩展")
    print("=" * 65)

    df_v = load_village()
    n_v = df_v["village"].nunique()
    n_treated = df_v[df_v["first_treat"] > 0]["village"].nunique()
    cohorts = df_v[df_v["first_treat"] > 0].groupby("village")["first_treat"].first()
    print(f"\n样本: {n_v} 村, {len(df_v)} obs, {n_treated} 处理村 ({n_treated/n_v*100:.1f}%)")
    print(f"处理时序: {dict(cohorts.value_counts().sort_index())}")

    deps = ["k", "l", "y", "num", "tfp", "wage"]
    dep_labels = {"k": "资本", "l": "劳动", "y": "产出", "num": "企业数", "tfp": "TFP", "wage": "工资"}

    all_results = []

    # ---- 6.1 TWFE ----
    print(f"\n{'─'*50}\n1. TWFE (原文基准)\n{'─'*50}")
    for dep in deps:
        b, se = twfe_within(df_v, dep, "village", "year", "sez", fe_vars=["cty_year"])
        all_results.append({"method": "TWFE", "dep": dep, "coef": b, "se": se})
        print(f"  {dep_labels[dep]:4s}: {b:+.4f} ({se:.4f}) {'***' if abs(b/se)>2.58 else '**' if abs(b/se)>1.96 else ''}")

    # ---- 6.2 Goodman-Bacon ----
    print(f"\n{'─'*50}\n2. Goodman-Bacon 分解 (Y=产出)\n{'─'*50}")
    gb = goodman_bacon(df_v, "y")
    total_twfe = sum(c["did"] * c["weight"] for c in gb)
    neg_weight_sum = sum(c["weight"] for c in gb if c["sign"] == "NEGATIVE!")
    print(f"  加权平均 TWFE: {total_twfe:+.4f}")
    print(f"  负权重合计: {neg_weight_sum:+.4f} ({abs(neg_weight_sum)*100:.1f}% of |total|)")
    for c in gb:
        print(f"  {c['type']:30s} DID={c['did']:+7.4f}  w={c['weight']:+8.4f} [{c['sign']}]")

    # ---- 6.3 Callaway-Sant'Anna ----
    print(f"\n{'─'*50}\n3. Callaway-Sant'Anna (Never-treated对照)\n{'─'*50}")
    for dep in deps:
        att = cs_estimate(df_v, dep)
        all_results.append({"method": "CS", "dep": dep, "coef": att, "se": np.nan})
        print(f"  {dep_labels[dep]:4s}: ATT={att:+.4f}" if not np.isnan(att) else f"  {dep_labels[dep]:4s}: NA")

    # ---- 6.4 BJS ----
    print(f"\n{'─'*50}\n4. BJS 插补法\n{'─'*50}")
    for dep in deps:
        att = bjs_estimate(df_v, dep)
        all_results.append({"method": "BJS", "dep": dep, "coef": att, "se": np.nan})
        print(f"  {dep_labels[dep]:4s}: ATT={att:+.4f}" if not np.isnan(att) else f"  {dep_labels[dep]:4s}: NA")

    # ---- 6.5 PSM-DID ----
    print(f"\n{'─'*50}\n5. PSM-DID (协变量: k, l, num)\n{'─'*50}")
    for dep in deps:
        att = psm_did_estimate(df_v, dep, ["k", "l", "num"])
        all_results.append({"method": "PSM-DID", "dep": dep, "coef": att, "se": np.nan})
        print(f"  {dep_labels[dep]:4s}: ATT={att:+.4f}" if not np.isnan(att) else f"  {dep_labels[dep]:4s}: NA")

    # ---- 6.6 汇总 ----
    print(f"\n{'='*65}")
    print("  方法对比: 产出 (Y) 的处理效应")
    print(f"{'='*65}")
    for r in all_results:
        if r["dep"] == "y":
            print(f"  {r['method']:15s}: {r['coef']:+.4f}")

    # 保存
    pd.DataFrame(all_results).to_csv(os.path.join(OUT, "all_methods_comparison.csv"), index=False)
    print(f"\n结果已保存至: {OUT}/all_methods_comparison.csv")

if __name__ == "__main__":
    main()
