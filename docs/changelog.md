# 项目修改记录（Changelog）

本文档记录项目所有实质性修改，与 Git 提交历史互补。Git 记录每次提交的技术细节，本文档记录修改的原因、决策背景和影响范围。

---

## [Unreleased]

### Added
- 初始化项目结构 (2026-07-09)
- **(task1_dgp)**: 完成 DGP 核心模块 `dgp_core.py`，实现四场景交错处理数据生成 (2026-07-09)
  - 场景 A: 基准情形（随机分配，平行趋势成立，never-treated 存在）
  - 场景 B: 匹配策略优势（基于可观测协变量的选择偏误）
  - 场景 C: 匹配策略局限（不可观测混淆，无 clean controls）
  - 场景 D: 动态效应与异质性（效应衰减，cohort 间异质）
- **(task1_dgp)**: 完成 DGP 演示脚本 `dgp_demo.py`，生成 6 张可视化图表 + 描述性统计表 (2026-07-09)
- **(task1_dgp)**: 生成 DGP 方程文档 `notes/dgp_equation_doc.md`（含完整 LaTeX 方程）(2026-07-09)
- **(prompts)**: 建立首次 prompt 记录 `prompts/archive/2026-07-09_task1_dgp-implementation.md` (2026-07-09)
- **(reviews)**: 建立首次审查记录 `reviews/2026-07-09_L1_task1_dgp.md`（L1 通过）(2026-07-09)

### Fixed
- **(task1_dgp)**: 修复 `dgp_core.py` 中 `λ_t` 维度错误 — `np.tile` 对已展开的 `periods` 数组重复展开
- **(task1_dgp)**: 修复 `✓` Unicode 字符在 Windows GBK 终端输出错误，替换为 `[OK]`

### Decision
- 选择 Python (numpy/pandas/matplotlib) 作为 DGP 实现语言，理由：跨平台可复现性最强，无需商业软件许可
- DGP 使用有序 Logit（rank-ordering）分配处理队列，确保处理时点单调性和倾向得分单调性
- 四个场景通过 `DGPConfig(scenario="A"/"B"/"C"/"D")` 自动预设，同时保留 `scenario="custom"` 手动调节能力

---

## 格式说明

每条记录包含：
- **日期**：修改日期
- **类型**：Added / Changed / Deprecated / Removed / Fixed / Security
- **范围**：受影响的任务模块或文件
- **描述**：修改内容和原因
- **决策**：为什么这样修改（对于非显而易见的修改）
- **相关 Issue/PR**：关联的任务讨论

---

## 模板

```markdown
## [日期] - 简要标题

### Added
- (taskX): 新增内容描述

### Changed
- (taskX): 修改内容描述 —— 原因：xxx

### Fixed
- (taskX): 修复内容描述

### Decision
- 决策背景与理由
```
