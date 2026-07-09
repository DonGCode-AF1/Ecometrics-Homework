#!/usr/bin/env Rscript
# ============================================================================
# 任务三：MC 批量运行 — R 端
# 用法: Rscript run_mc_batch.R <project_root> <scenario> [start_sim] [end_sim]
#   例: Rscript run_mc_batch.R "C:/Users/Don/Desktop/实证经济学期末作业" A 0 500
# ============================================================================

args <- commandArgs(trailingOnly = TRUE)
proj_root  <- ifelse(length(args) >= 1, args[1], getwd())
scenario   <- ifelse(length(args) >= 2, args[2], "A")
start_sim  <- as.integer(ifelse(length(args) >= 3, args[3], 0))
end_sim    <- as.integer(ifelse(length(args) >= 4, args[4], 500))

set.seed(42)

# ---- 0. 路径设置 ----
task2_dir <- file.path(proj_root, "task2_matching_estimators", "code")
task3_out <- file.path(proj_root, "task3_monte_carlo", "output")

# 加载源码
suppressPackageStartupMessages({
  source(file.path(task2_dir, "matching", "psm_did.R"))
  source(file.path(task2_dir, "matching", "rolling_psm_did.R"))
  source(file.path(task2_dir, "estimators", "cs_estimator.R"))
  source(file.path(task2_dir, "estimators", "bjs_estimator.R"))
  source(file.path(task2_dir, "estimators", "twfe_baseline.R"))
  library(dplyr)
  library(data.table)
})

# ---- 1. 加载 MC 数据 ----
data_file <- file.path(task3_out, sprintf("mc_data_%s.csv.gz", scenario))
cat(sprintf("\n=== [R] 场景 %s: sim %d-%d ===\n", scenario, start_sim, end_sim - 1))

all_data <- fread(data_file, showProgress = FALSE)
all_sims <- sort(unique(all_data$sim_id))
sims_to_run <- all_sims[all_sims >= start_sim & all_sims < end_sim]
n_total <- length(sims_to_run)
cat(sprintf("  %d sims to run\n", n_total))

# ---- 2. 逐模拟运行 ----
results_list <- list()
t_start <- Sys.time()

for (idx in seq_along(sims_to_run)) {
  sim <- sims_to_run[idx]
  df <- all_data[sim_id == sim]
  att_true <- df[D == 1, mean(tau_true, na.rm = TRUE)]

  # 所有5个方法
  run_one <- function(method_name, fn, ...) {
    res <- tryCatch(fn(df, ...), error = function(e) list(att = NA, se = NA))
    data.frame(sim_id = sim, scenario = scenario, method = method_name,
               att_est = res$att, se_est = res$se, att_true = att_true,
               stringsAsFactors = FALSE)
  }

  results_list[[length(results_list) + 1]] <- run_one("same_period_psm", psm_did_same_period, cov_formula = "D ~ X1 + X2")
  results_list[[length(results_list) + 1]] <- run_one("rolling_psm", rolling_psm_did, cov_formula = "D ~ X1 + X2")
  results_list[[length(results_list) + 1]] <- run_one("callaway_santanna", run_cs_estimator)
  results_list[[length(results_list) + 1]] <- run_one("bjs_imputation", run_bjs_estimator)
  results_list[[length(results_list) + 1]] <- run_one("twfe", run_twfe_baseline)

  if (idx %% 25 == 0 || idx == n_total) {
    elapsed <- as.numeric(difftime(Sys.time(), t_start, units = "secs"))
    rate <- idx / max(elapsed, 1)
    eta <- (n_total - idx) / max(rate, 0.001)
    cat(sprintf("  [%d/%d] %.0fs elapsed, eta %.0fs, %.1f sim/min\n",
                idx, n_total, elapsed, eta, rate * 60))
  }
}

# ---- 3. 保存 ----
results_df <- bind_rows(results_list)
out_file <- file.path(task3_out, sprintf("mc_results_%s.csv", scenario))
write.csv(results_df, out_file, row.names = FALSE)
elapsed <- as.numeric(difftime(Sys.time(), t_start, units = "secs"))
cat(sprintf("  Done! %s (%d rows, %.0fs)\n", basename(out_file), nrow(results_df), elapsed))
