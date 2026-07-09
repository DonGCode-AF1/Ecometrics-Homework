# 操作备份制度

## 目的

确保关键代码、数据和实验配置有可靠的备份，支持实验回退和复现。

## 备份策略

### Git 作为主备份

本项目使用 Git 作为主要的版本控制和备份机制。原则：
- **频繁提交**：每个逻辑单元完成后立即提交
- **有意义的提交信息**：遵循 `.gitmessage` 模板
- **分支策略**：每个任务在独立分支上开发，完成后合并到 `main`

### 提交频率指南

| 场景 | 提交时机 |
|------|----------|
| 代码文件创建/修改 | 每个函数/模块完成后 |
| 实验结果 | 每次成功的模拟运行后 |
| 文档更新 | 每完成一个章节 |
| Prompt 记录 | AI 生成有价值输出后 |
| 审查记录 | 每次审查完成后 |

### Git 操作规范

```bash
# 1. 开始新任务前，从 main 创建任务分支
git checkout main
git checkout -b taskX-description

# 2. 工作过程中频繁提交
git add <changed-files>
git commit -m "feat(taskX): description of change"

# 3. 任务完成后合并
git checkout main
git merge --no-ff taskX-description
git tag -a "v0.1-taskX" -m "Task X completed"

# 4. 删除已完成的任务分支
git branch -d taskX-description
```

### 操作检查点

在以下关键节点必须创建检查点（tag 或备份分支）：

1. **DGP 参数最终确定后**
2. **每种匹配方法实现完成后**
3. **每种估计量实现完成后**
4. **每次大规模 MC 模拟运行前**
5. **模拟运行完成后（结果保存）**
6. **报告初稿完成后**
7. **报告终稿提交前**

## 备份验证

- 每次提交后运行 `git status` 确认状态干净
- 定期（每周或每个里程碑）在另一目录 clone 并测试是否可以完整运行
- 大规模模拟结果额外保存一份到 `backups/` 目录（带时间戳），作为 Git LFS 之外的第二备份

## 灾难恢复

1. 从 Git 恢复源码：`git clone <remote-url>`
2. 从 `backups/` 恢复大型输出文件
3. 按 `docs/task_specifications.md` 中的说明重新运行
4. 对比恢复结果与原结果的一致性

## 文件命名规范

备份文件命名：`backups/YYYY-MM-DD_description.extension`

示例：
- `backups/2026-07-15_mc-results-task3-full.rds`
- `backups/2026-07-15_mc-results-task3-full.csv`
