# 实证经济学期末作业：匹配策略与现代 DID 估计量的系统比较

## 项目概述

本项目系统比较不同匹配策略（如 PSM、熵平衡、CEM 等）与现代双重差分（DID）估计量（如 CSDID、BJS、SA、Gardner、dCDH 等）在交错处理场景下的表现。通过 Monte Carlo 模拟和实证复现，评估各方法在不同数据生成过程下的识别精度、稳健性和适用条件。

## 项目结构

```
实证经济学期末作业/
├── README.md                          # 项目总说明（本文件）
├── .gitignore                         # Git 忽略规则
├── .gitmessage                        # Git 提交信息模板
│
├── docs/                              # 文档目录
│   ├── project_overview.md            # 项目总体设计与方法论
│   ├── task_specifications.md         # 四个任务的详细规范
│   └── changelog.md                   # 项目修改记录
│
├── prompts/                           # Prompt 记录（Git 追溯）
│   ├── README.md                      # Prompt 管理制度说明
│   └── archive/                       # 历史 prompt 存档
│       └── YYYY-MM-DD_taskX.md        # 按日期和任务编号归档
│
├── reviews/                           # 人工审查记录（Git 追溯）
│   ├── README.md                      # 审查制度说明
│   └── checklist.md                   # 逐项审查清单模板
│
├── backups/                           # 操作备份说明
│   └── README.md                      # 备份策略与恢复指南
│
├── task1_dgp/                         # 任务一：交错处理 DGP 设计
│   ├── README.md                      # 任务说明、理论背景与实现计划
│   ├── code/                          # 源代码（R/Python/Stata）
│   ├── output/                        # 输出结果（表格、图形）
│   └── notes/                         # 实验笔记与推导草稿
│
├── task2_matching_estimators/         # 任务二：匹配策略与估计量实现
│   ├── README.md
│   ├── code/
│   ├── output/
│   └── notes/
│
├── task3_monte_carlo/                 # 任务三：Monte Carlo 验证与理论推导
│   ├── README.md
│   ├── code/
│   ├── output/
│   └── notes/
│
├── task4_replication/                 # 任务四：实证论文复现或批判
│   ├── README.md
│   ├── code/
│   ├── output/
│   └── notes/
│
└── common/                            # 公共模块
    ├── README.md
    ├── utils/                         # 工具函数（DGP、估计量、可视化）
    └── plots/                         # 通用绘图主题与配色
```

## 四个任务概览

| 任务 | 名称 | 核心内容 |
|------|------|----------|
| 任务一 | 交错处理 DGP 设计 | 设计包含异质性处理效应的多期多组 DGP，覆盖不同处理时序、混淆程度和样本量 |
| 任务二 | 匹配策略与估计量实现 | 实现 PSM、CEM、熵平衡、协变量平衡倾向得分等匹配方法，以及 CSDID、BJS、SA、Gardner、dCDH 等现代 DID 估计量 |
| 任务三 | Monte Carlo 验证与理论推导 | 大规模模拟实验，比较各方法的偏差、RMSE、覆盖率和检验功效；推导匹配后 DID 的识别条件 |
| 任务四 | 实证论文复现或批判 | 选取经典 DID 实证论文，用本项目的匹配+DID 框架复现或重新评估其结论 |

## 技术栈

- **主要语言**：R / Python / Stata（根据任务需求选择）
- **版本控制**：Git
- **文档**：Markdown + LaTeX（数学公式）
- **可视化**：ggplot2 (R) / matplotlib+seaborn (Python)

## 使用指南

1. **克隆项目**：`git clone <repo-url>`
2. **初始化环境**：见各任务 README 中的依赖说明
3. **运行实验**：按任务顺序执行 `code/` 目录下的脚本
4. **提交修改**：遵循 `.gitmessage` 模板格式提交

## 版本记录

| 日期 | 版本 | 修改内容 |
|------|------|----------|
| 2026-07-09 | v0.1.0 | 初始化项目结构，建立 Git 追溯机制 |
