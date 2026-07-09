# ============================================================================
# 任务二：匹配策略与估计量 — 主运行脚本
# ============================================================================
# 用法: Rscript run_task2.R [scenario] [n_simulations]
#   例: Rscript run_task2.R A 10    # 场景A, 10次模拟
#       Rscript run_task2.R all 50  # 所有场景, 50次模拟

# ---- 0. 环境设置 ----
set.seed(42)

# 加载源文件
source("matching/psm_did.R")
source("matching/rolling_psm_did.R")
source("estimators/cs_estimator.R")
source("estimators/bjs_estimator.R")
source("estimators/twfe_baseline.R")

# 添加 Task 1 DGP 模块路径
sys.source(file.path("..", "..", "task1_dgp", "code", "dgp_core.R"), envir = .GlobalEnv)

# 命令行参数
args <- commandArgs(trailingOnly = TRUE)
scenario_arg <- ifelse(length(args) >= 1, args[1], "A")
n_sim <- as.integer(ifelse(length(args) >= 2, args[2], 10))

scenarios_to_run <- if (scenario_arg == "all") c("A", "B", "C", "D") else scenario_arg

message("=", paste(rep("=", 58), collapse=""))
message("  任务二: 匹配策略与估计量实现 — 测试运行")
message("  场景: ", paste(scenarios_to_run, collapse=", "))
message("  模拟次数: ", n_sim)
message("=", paste(rep("=", 58), collapse=""))

# ---- 1. 定义评估函数 ----
evaluate_one_sample <- function(df, true_effects) {
  # 真实 ATT (处理后的平均处理效应)
  att_true <- true_effects$att_true

  methods <- list()

  # ---- 1.1 同期 PSM-DID ----
  cat("  [1/5] 同期 PSM-DID ...\n")
  res_psm <- tryCatch({
    psm_did_same_period(df, cov_formula = "D ~ X1 + X2")
  }, error = function(e) { list(att = NA, se = NA) })
  methods$same_period_psm <- res_psm

  # ---- 1.2 滚动 PSM-DID ----
  cat("  [2/5] 滚动 PSM-DID ...\n")
  res_rolling <- tryCatch({
    rolling_psm_did(df, cov_formula = "D ~ X1 + X2")
  }, error = function(e) { list(att = NA, se = NA) })
  methods$rolling_psm <- res_rolling

  # ---- 1.3 Callaway-Sant'Anna ----
  cat("  [3/5] Callaway-Sant'Anna ...\n")
  res_cs <- tryCatch({
    run_cs_estimator(df)
  }, error = function(e) { list(att = NA, se = NA) })
  methods$callaway_santanna <- res_cs

  # ---- 1.4 BJS 插补法 ----
  cat("  [4/5] BJS 插补法 ...\n")
  res_bjs <- tryCatch({
    run_bjs_estimator(df)
  }, error = function(e) { list(att = NA, se = NA) })
  methods$bjs_imputation <- res_bjs

  # ---- 1.5 TWFE 基准 ----
  cat("  [5/5] TWFE 基准 ...\n")
  res_twfe <- tryCatch({
    run_twfe_baseline(df)
  }, error = function(e) { list(att = NA, se = NA) })
  methods$twfe <- res_twfe

  # ---- 汇总结果 ----
  results <- data.frame(
    method = names(methods),
    att_est = sapply(methods, function(x) x$att),
    se_est  = sapply(methods, function(x) x$se),
    att_true = att_true,
    stringsAsFactors = FALSE
  )

  results$bias <- results$att_est - results$att_true
  results$coverage <- ifelse(
    !is.na(results$att_est) & !is.na(results$se_est),
    abs(results$att_est - results$att_true) <= 1.96 * results$se_est,
    NA
  )

  return(list(results = results, methods = methods))
}

# ---- 2. 模拟循环 ----
all_results <- list()

run_scenario_simulations <- function(scenario, n_sim) {
  message("\n--- 场景 ", scenario, " (", n_sim, " 次模拟) ---")

  # 使用 Python 生成的 DGP 配置 (通过 reticulate 或读取预设)
  # 这里我们直接调用 R 版本的 DGP, 参数匹配场景
  config <- get_scenario_config(scenario)

  sim_results <- data.frame()

  for (sim in 1:n_sim) {
    cat(sprintf("\n  模拟 %d/%d:\n", sim, n_sim))

    # 生成数据
    df <- generate_panel_r(config)
    df$seed <- config$seed + sim * 1000  # 更新种子

    # 计算真实 ATT
    true_att <- df %>%
      filter(D == 1) %>%
      summarise(att_true = mean(tau_true, na.rm = TRUE)) %>%
      pull(att_true)

    true_effects <- list(att_true = true_att)

    # 评估所有方法
    eval_out <- evaluate_one_sample(df, true_effects)

    eval_out$results$sim <- sim
    eval_out$results$scenario <- scenario
    sim_results <- rbind(sim_results, eval_out$results)

    # 保存事件研究 (仅第一次模拟)
    if (sim == 1) {
      save_event_studies(eval_out$methods, scenario)
    }
  }

  sim_results
}

# ---- 3. 主循环 ----
for (sc in scenarios_to_run) {
  sc_results <- run_scenario_simulations(sc, n_sim)
  all_results[[sc]] <- sc_results
}

# ---- 4. 汇总与输出 ----
final_results <- bind_rows(all_results)

# 按方法汇总
summary_table <- final_results %>%
  group_by(scenario, method) %>%
  summarise(
    n_valid = sum(!is.na(att_est)),
    att_est_mean = mean(att_est, na.rm = TRUE),
    bias_mean = mean(bias, na.rm = TRUE),
    bias_median = median(bias, na.rm = TRUE),
    rmse = sqrt(mean(bias^2, na.rm = TRUE)),
    mae = mean(abs(bias), na.rm = TRUE),
    se_mean = mean(se_est, na.rm = TRUE),
    mc_sd = sd(att_est, na.rm = TRUE),
    coverage = mean(coverage, na.rm = TRUE) * 100,
    .groups = "drop"
  )

# 保存
output_dir_tables <- file.path("..", "output", "tables")
dir.create(output_dir_tables, showWarnings = FALSE, recursive = TRUE)
write.csv(summary_table,
          file.path(output_dir_tables, "method_comparison.csv"),
          row.names = FALSE)
write.csv(final_results,
          file.path(output_dir_tables, "simulation_raw_results.csv"),
          row.names = FALSE)

# ---- 5. 输出汇总 ----
message("\n", paste(rep("=", 70), collapse=""))
message("  方法比较汇总表")
message(paste(rep("=", 70), collapse=""))
print(as.data.frame(summary_table), digits = 4)

message("\n任务二完成! 结果已保存至 task2_matching_estimators/output/tables/")
