# ============================================================================
# 任务二：工具函数 — 数据加载、评估计算、可视化
# ============================================================================

library(dplyr)
library(ggplot2)
library(tidyr)

# ---- 1. 从 CSV 加载 Python DGP 数据 ----
load_dgp_data <- function(scenario = "A") {
  csv_path <- file.path("..", "output", sprintf("dgp_scenario_%s.csv", scenario))
  if (!file.exists(csv_path)) {
    stop("CSV not found: ", csv_path, ". Run generate_test_data.py first.")
  }
  df <- read.csv(csv_path, stringsAsFactors = FALSE)

  # 确保类型正确
  df$id <- as.integer(df$id)
  df$period <- as.integer(df$period)
  df$D <- as.numeric(df$D)
  df$G <- as.integer(df$G)
  df$event_time <- as.integer(df$event_time)
  df$Y <- as.numeric(df$Y)
  df$Y0 <- as.numeric(df$Y0)
  df$Y1 <- as.numeric(df$Y1)
  df$X1 <- as.numeric(df$X1)
  df$X2 <- as.numeric(df$X2)
  df$tau_true <- as.numeric(df$tau_true)

  return(df)
}

# ---- 2. 计算评估指标 ----
compute_metrics <- function(att_est, att_true, se_est = NULL) {
  n <- length(att_est)
  valid <- !is.na(att_est)
  att_val <- att_est[valid]
  n_valid <- sum(valid)

  bias_vec <- att_val - att_true

  metrics <- list(
    n_sim = n,
    n_valid = n_valid,
    att_true = att_true,
    att_mean = mean(att_val),
    bias = mean(bias_vec),
    median_bias = median(bias_vec),
    rmse = sqrt(mean(bias_vec^2)),
    mae = mean(abs(bias_vec)),
    mc_sd = sd(att_val)
  )

  # 覆盖率
  if (!is.null(se_est) && length(se_est) == length(att_est)) {
    se_val <- se_est[valid]
    ci_lower <- att_val - 1.96 * se_val
    ci_upper <- att_val + 1.96 * se_val
    metrics$coverage <- mean(ci_lower <= att_true & att_true <= ci_upper) * 100
    metrics$se_mean <- mean(se_val)
  } else {
    metrics$coverage <- NA
    metrics$se_mean <- NA
  }

  return(metrics)
}

# ---- 3. 绘制事件研究图 ----
plot_event_study <- function(event_study_list, scenario_label = "", save_path = NULL) {
  # event_study_list: named list of data.frames, each with columns event_time, estimate, se
  # 汇总所有方法的事件研究系数

  all_events <- bind_rows(
    lapply(names(event_study_list), function(method_name) {
      df <- event_study_list[[method_name]]
      if (is.null(df) || nrow(df) == 0) return(NULL)
      df$method <- method_name
      df$event_time <- as.numeric(as.character(df$event_time))
      return(df)
    }),
    .id = NULL
  )

  if (is.null(all_events) || nrow(all_events) == 0) {
    warning("No event study data to plot")
    return(NULL)
  }

  # 添加置信区间
  all_events <- all_events %>%
    mutate(
      ci_lower = estimate - 1.96 * se,
      ci_upper = estimate + 1.96 * se
    )

  method_colors <- c(
    "same_period_psm"     = "#2166AC",
    "rolling_psm"         = "#B2182B",
    "callaway_santanna"   = "#4DAF4A",
    "bjs_imputation"      = "#FF7F00",
    "twfe"                = "#984EA3"
  )

  method_labels <- c(
    "same_period_psm"     = "同期 PSM-DID",
    "rolling_psm"         = "滚动 PSM-DID",
    "callaway_santanna"   = "Callaway-Sant'Anna",
    "bjs_imputation"      = "BJS 插补法",
    "twfe"                = "TWFE (基准)"
  )

  p <- ggplot(all_events, aes(x = event_time, y = estimate, color = method)) +
    geom_hline(yintercept = 0, linetype = "dashed", color = "gray50", linewidth = 0.5) +
    geom_vline(xintercept = -0.5, linetype = "dashed", color = "red", alpha = 0.5, linewidth = 0.8) +
    geom_point(position = position_dodge(width = 0.5), size = 2) +
    geom_errorbar(aes(ymin = ci_lower, ymax = ci_upper),
                  position = position_dodge(width = 0.5), width = 0.3, linewidth = 0.8) +
    geom_line(aes(group = method), position = position_dodge(width = 0.5), linewidth = 0.8) +
    scale_color_manual(values = method_colors, labels = method_labels) +
    labs(
      title = paste("事件研究图 —", scenario_label),
      subtitle = "处理效应估计值 (按事件时间, 含 95% CI)",
      x = "事件时间 (t - G)",
      y = "估计处理效应",
      color = "方法"
    ) +
    theme_minimal(base_size = 12) +
    theme(
      legend.position = "bottom",
      plot.title = element_text(face = "bold"),
      panel.grid.minor = element_blank()
    )

  if (!is.null(save_path)) {
    ggsave(save_path, p, width = 10, height = 6, dpi = 150)
  }

  return(p)
}

# ---- 4. 方法比较汇总表 ----
format_method_table <- function(metrics_list) {
  # metrics_list: named list of compute_metrics() results
  tbl <- bind_rows(
    lapply(names(metrics_list), function(m) {
      mets <- metrics_list[[m]]
      data.frame(
        method = m,
        n_valid = mets$n_valid,
        att_true = mets$att_true,
        att_mean = round(mets$att_mean, 4),
        bias = round(mets$bias, 4),
        rmse = round(mets$rmse, 4),
        mae = round(mets$mae, 4),
        coverage_pct = round(mets$coverage, 1),
        mc_sd = round(mets$mc_sd, 4),
        stringsAsFactors = FALSE
      )
    })
  )
  return(tbl)
}
