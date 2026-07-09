# ============================================================================
# 任务二：端到端测试 — 单场景运行所有 5 种方法
# ============================================================================
set.seed(42)
library(dplyr)
library(ggplot2)

# ---- 0. 加载源码 ----
source("matching/psm_did.R")
source("matching/rolling_psm_did.R")
source("estimators/cs_estimator.R")
source("estimators/bjs_estimator.R")
source("estimators/twfe_baseline.R")
source("utils.R")

# ---- 1. 加载场景 A 测试数据 ----
cat("\n=== 加载场景 A 数据 ===\n")
df <- load_dgp_data("A")
cat(sprintf("  行数: %d, 个体: %d, 时期: %d\n", nrow(df),
            length(unique(df$id)), length(unique(df$period))))
cat(sprintf("  处理比例: %.3f, Never-treated: %d 个体\n",
            mean(df$D), sum(df$G == 0) / length(unique(df$id))))

# 真实 ATT
att_true <- df %>% filter(D == 1) %>% pull(tau_true) %>% mean()
cat(sprintf("  真实 ATT: %.4f\n", att_true))

# ---- 2. 运行所有方法 ----
results <- list()
event_studies <- list()

# 2.1 同期 PSM-DID
cat("\n--- [1/5] 同期 PSM-DID ---\n")
tryCatch({
  res <- psm_did_same_period(df, cov_formula = "D ~ X1 + X2")
  cat(sprintf("  ATT = %.4f (SE = %.4f)\n", res$att, res$se))
  results$same_period_psm <- res
}, error = function(e) cat("  Failed:", e$message, "\n"))

# 2.2 滚动 PSM-DID
cat("\n--- [2/5] 滚动 PSM-DID ---\n")
tryCatch({
  res <- rolling_psm_did(df, cov_formula = "D ~ X1 + X2")
  cat(sprintf("  ATT = %.4f (SE = %.4f)\n", res$att, res$se))
  results$rolling_psm <- res
  if (!is.null(res$event_study)) event_studies$rolling_psm <- res$event_study
}, error = function(e) cat("  Failed:", e$message, "\n"))

# 2.3 Callaway-Sant'Anna
cat("\n--- [3/5] Callaway-Sant'Anna ---\n")
tryCatch({
  res <- run_cs_estimator(df)
  cat(sprintf("  ATT = %.4f (SE = %.4f)\n", res$att, res$se))
  results$callaway_santanna <- res
  if (!is.null(res$event_study)) event_studies$callaway_santanna <- res$event_study
}, error = function(e) cat("  Failed:", e$message, "\n"))

# 2.4 BJS 插补法
cat("\n--- [4/5] BJS 插补法 ---\n")
tryCatch({
  res <- run_bjs_estimator(df)
  cat(sprintf("  ATT = %.4f (SE = %.4f)\n", res$att, res$se))
  results$bjs_imputation <- res
  if (!is.null(res$event_study)) event_studies$bjs_imputation <- res$event_study
}, error = function(e) cat("  Failed:", e$message, "\n"))

# 2.5 TWFE 基准
cat("\n--- [5/5] TWFE 基准 ---\n")
tryCatch({
  res <- run_twfe_baseline(df)
  cat(sprintf("  ATT = %.4f (SE = %.4f)\n", res$att, res$se))
  results$twfe <- res
  if (!is.null(res$event_study)) event_studies$twfe <- res$event_study
}, error = function(e) cat("  Failed:", e$message, "\n"))

# ---- 3. 汇总结果 ----
cat("\n", paste(rep("=", 60), collapse=""), "\n")
cat("  场景 A — 方法比较\n")
cat(paste(rep("=", 60), collapse=""), "\n")

for (m in names(results)) {
  r <- results[[m]]
  cat(sprintf("  %-25s  ATT = %7.4f  SE = %7.4f  Bias = %7.4f\n",
              m, r$att, r$se, r$att - att_true))
}

# ---- 4. 绘制事件研究图 ----
cat("\n--- 生成事件研究图 ---\n")
fig_path <- file.path("..", "output", "figures", "event_study_scenarioA.png")
dir.create(dirname(fig_path), showWarnings = FALSE, recursive = TRUE)

tryCatch({
  plot_event_study(event_studies, "场景 A", save_path = fig_path)
  cat(sprintf("  图表已保存: %s\n", fig_path))
}, error = function(e) cat("  Failed:", e$message, "\n"))

# ---- 5. 保存数值结果 ----
tbl_path <- file.path("..", "output", "tables", "scenarioA_results.csv")
dir.create(dirname(tbl_path), showWarnings = FALSE, recursive = TRUE)

result_tbl <- data.frame(
  method = names(results),
  att_est = sapply(results, `[[`, "att"),
  se_est  = sapply(results, `[[`, "se"),
  att_true = att_true,
  bias = sapply(results, `[[`, "att") - att_true,
  stringsAsFactors = FALSE
)
write.csv(result_tbl, tbl_path, row.names = FALSE)
cat(sprintf("  结果已保存: %s\n", tbl_path))

cat("\n=== 任务二端到端测试完成 ===\n")
