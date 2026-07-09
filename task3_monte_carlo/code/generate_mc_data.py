#!/usr/bin/env python3
"""
任务三：生成 Monte Carlo 模拟数据
====================================
为四个场景各生成 n_sim 个独立数据集，保存为压缩 CSV 供 R 处理。
"""

import sys, os, time
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                 "task1_dgp", "code"))
from dgp_core import DGPConfig, generate_panel

N_SIM = 500  # 每个场景的模拟次数
SCENARIOS = ["A", "B", "C", "D"]
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
os.makedirs(OUT_DIR, exist_ok=True)

def main():
    for scenario in SCENARIOS:
        print(f"\n{'='*50}")
        print(f"场景 {scenario}: 生成 {N_SIM} 个模拟数据集...")
        print(f"{'='*50}")

        t0 = time.time()

        # 真值记录
        true_atts = []

        # 逐个生成并立即写入 (节省内存)
        csv_path = os.path.join(OUT_DIR, f"mc_data_{scenario}.csv.gz")

        first = True
        for sim in range(N_SIM):
            cfg = DGPConfig(scenario=scenario, seed=42 + sim * 1000)
            df = generate_panel(cfg)
            df["sim_id"] = sim

            # 记录真实 ATT
            att_true = df.loc[df["D"] == 1, "tau_true"].mean()
            true_atts.append(att_true)

            # 写入 CSV (第一个 sim 写 header, 后续追加)
            df.to_csv(csv_path, mode="w" if first else "a",
                      header=first, index=False,
                      compression={"method": "gzip", "compresslevel": 3})
            first = False

            if (sim + 1) % 100 == 0:
                elapsed = time.time() - t0
                print(f"  [{sim+1}/{N_SIM}] 已完成, elapsed={elapsed:.1f}s")

        elapsed = time.time() - t0
        # 保存真实 ATT
        att_df = pd.DataFrame({"sim_id": range(N_SIM), "att_true": true_atts})
        att_df.to_csv(os.path.join(OUT_DIR, f"mc_truth_{scenario}.csv"), index=False)

        print(f"  场景 {scenario} 完成: {N_SIM} 数据集, {elapsed:.1f}s")
        print(f"  真值 ATT 均值: {np.mean(true_atts):.4f}")

    print(f"\n{'='*50}")
    print("全部 MC 数据生成完成!")
    print(f"输出目录: {OUT_DIR}")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
