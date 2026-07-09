# Prompt 管理制度

## 目的

本目录用于记录和追溯向 AI（Claude Code）发出的所有关键 prompt，确保：
1. **可复现性**：任何实验结果可追溯到具体的 prompt 输入
2. **版本控制**：prompt 的修改和迭代纳入 Git 管理
3. **审计追溯**：理解每个实验决策的来龙去脉

## 文件命名规范

```
prompts/archive/YYYY-MM-DD_taskX_brief-description.md
```

示例：
- `prompts/archive/2026-07-09_task1_dgp-design-spec.md`
- `prompts/archive/2026-07-10_task3_mc-first-run.md`

## 记录模板

每个 prompt 记录文件应包含以下内容：

```markdown
---
date: YYYY-MM-DD
task: task1_dgp | task2_matching | task3_mc | task4_replication
type: design | implementation | experiment | debug | analysis
status: completed | in-progress | abandoned
related_commits:
  - <commit-hash>
---

# Prompt 标题

## 原始 Prompt
（完整的、未修改的 prompt 原文）

## 上下文
（发出此 prompt 时的项目状态、前置决策、已有结果）

## 预期输出
（期望 AI 产生什么结果）

## 实际输出摘要
（AI 实际产生了什么，关键结果）

## 人工审查意见
（对 AI 输出的评估：是否正确、是否需修改、是否有意外发现）

## 跟进操作
（基于此 prompt 结果的下一步行动）
```

## 工作流

1. **发出 prompt 前**：在 `prompts/archive/` 中创建记录文件，填写原始 prompt 和上下文
2. **收到 AI 输出后**：更新记录文件，填写实际输出摘要和审查意见
3. **提交到 Git**：将记录文件与相关代码一起提交

## 与 Git 的配合

- 每个 prompt 记录文件的 `related_commits` 字段应指向对应的 Git commit
- `git log --grep="prompt:"` 可快速检索与特定 prompt 相关的提交
