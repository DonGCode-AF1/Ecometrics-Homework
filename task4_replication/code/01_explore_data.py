#!/usr/bin/env python3
"""探索 LWZ (2019) 数据结构，理解变量与处理时序"""
import pandas as pd, numpy as np, os

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "data", "original", "data", "data")

# 先看 village_above (村庄级, 含 tfp, wage)
print("=" * 60)
print("1. village_above.dta")
print("=" * 60)
df = pd.read_stata(os.path.join(DATA, "village_above.dta"))
print(f"Shape: {df.shape}")
print(f"Columns ({len(df.columns)}):")
for c in df.columns[:30]:
    print(f"  {c}: {df[c].dtype}")
print(f"  ... (+{len(df.columns)-30} more)")

# 关键变量
key_vars = ["village", "cty", "year", "sez", "tfp", "wage", "k", "l", "y", "num"]
for v in key_vars:
    if v in df.columns:
        vals = df[v].dropna()
        print(f"\n  [{v}] dtype={df[v].dtype}, unique={df[v].nunique()}, min={vals.min()}, max={vals.max()}, mean={vals.mean():.3f}")

# 处理时序: sez 是 time-varying 吗?
if "sez" in df.columns and "village" in df.columns and "year" in df.columns:
    sez_change = df.groupby("village")["sez"].apply(lambda x: (x.diff() != 0).sum())
    villages_with_change = (sez_change > 0).sum()
    print(f"\n  SEZ status changes within village: {villages_with_change}/{df['village'].nunique()} villages")

    # 找 first treatment year
    df["treated_ever"] = df.groupby("village")["sez"].transform("max")
    treated_villages = df[df["treated_ever"] > 0]["village"].nunique()
    print(f"  Ever-treated villages: {treated_villages}/{df['village'].nunique()}")

    # Treatment timing distribution
    first_treat = df[df["sez"] > 0].groupby("village")["year"].min()
    if len(first_treat) > 0:
        print(f"\n  First treatment year distribution:")
        for yr, cnt in first_treat.value_counts().sort_index().items():
            print(f"    Year {int(yr)}: {cnt} villages")

# 再看 county_above
print("\n" + "=" * 60)
print("2. county_above.dta")
print("=" * 60)
df2 = pd.read_stata(os.path.join(DATA, "county_above.dta"))
print(f"Shape: {df2.shape}")
for c in df2.columns[:20]:
    print(f"  {c}: {df2[c].dtype}")
for v in ["cty", "year", "sez", "tfp", "wage"]:
    if v in df2.columns:
        print(f"\n  [{v}] unique={df2[v].nunique()}")

print("\nDone.")
