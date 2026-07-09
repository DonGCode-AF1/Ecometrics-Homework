# 公共模块

本目录存放所有任务共享的工具函数、绘图主题和辅助代码。

## 目录结构

```
common/
├── README.md
├── utils/
│   ├── data_utils.R        # 数据清洗和转换工具
│   ├── panel_utils.R       # 面板数据处理工具
│   ├── stat_utils.R        # 统计函数（聚类标准误等）
│   └── sim_utils.R         # 模拟辅助函数
└── plots/
    ├── theme.R             # 统一 ggplot2 主题
    ├── palette.R           # 统一配色方案
    └── plot_helpers.R      # 常用绘图函数
```

## 使用方式

```r
# 从项目根目录运行
source("common/utils/panel_utils.R")
source("common/plots/theme.R")
```

或在各任务代码中：
```r
# 相对路径引用
source("../common/utils/panel_utils.R")
```

## 内容规划

### 数据处理工具 (`utils/`)

- `create_panel_balance_check()`：检查面板平衡性
- `summarize_treatment_timing()`：描述处理时序分布
- `compute_covariate_balance()`：计算标准化差值等平衡性指标
- `cluster_se()`：聚类稳健标准误
- `wild_bootstrap()`：野 Bootstrap 推断

### 可视化主题 (`plots/`)

- 统一的 `ggplot2` 主题，支持中文字体
- 期刊风格配色方案（黑白友好 + 彩色）
- 常用图表模板（事件研究图、平衡性检验图、热力图）

### 模拟工具 (`utils/`)

- `set_sim_seed()`：确保并行模拟中种子的独立性
- `progress_logger()`：统一的进度日志
- `safe_estimate()`：捕获估计错误并返回 NA 而非中断模拟
