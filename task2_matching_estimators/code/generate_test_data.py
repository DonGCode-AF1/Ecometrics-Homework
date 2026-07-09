#!/usr/bin/env python3
"""
为 R 端任务二生成测试数据。
将 Python DGP 生成的数据导出为 CSV，供 R 脚本读取。
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                 "task1_dgp", "code"))
from dgp_core import DGPConfig, generate_panel

out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
os.makedirs(out_dir, exist_ok=True)

for scenario in ["A", "B", "C", "D"]:
    cfg = DGPConfig(scenario=scenario, seed=42)
    df = generate_panel(cfg)
    csv_path = os.path.join(out_dir, f"dgp_scenario_{scenario}.csv")
    df.to_csv(csv_path, index=False)
    n = len(df)
    print(f"Scenario {scenario}: {n} rows saved to {csv_path}")
    print(f"  N={df['id'].nunique()}, T={df['period'].nunique()}, D_mean={df['D'].mean():.3f}, tau_mean={df.loc[df['D']==1,'tau_true'].mean():.4f}")

print("\nDone. CSV files ready for R.")
