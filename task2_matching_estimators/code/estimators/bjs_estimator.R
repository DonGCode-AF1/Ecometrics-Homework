# ============================================================================
# 任务二：现代 DID 估计量 — BJS 插补估计量
# ============================================================================
# Borusyak, Jaravel & Spiess (2024)
# 使用 didimputation 包，若不可用则手动实现插补法。
# 核心思路: 仅用未处理/尚未处理的观测估计 Y(0) 模型,
#           再用该模型预测处理观测的反事实结果 Y(0),
#           然后取 ATT = mean(Y(1)_observed - Y(0)_imputed).

library(dplyr)
library(fixest)
library(tidyr)

#' BJS 插补估计量
#'
#' @param data 面板数据框
#' @param horizon 估计的事件时间窗口 (默认 0:6)
#' @param fe_type 固定效应类型: "unit_time" (默认=个体+时期FE)
#'
#' @return list(att, se, event_study)
run_bjs_estimator <- function(data, horizon = 0:6, fe_type = "unit_time") {

  # 尝试使用 didimputation 包
  pkg_available <- requireNamespace("didimputation", quietly = TRUE)

  if (pkg_available) {
    return(run_bjs_manual(data, horizon, fe_type))  # 使用手动实现以保证稳定性
  } else {
    message("didimputation 包不可用，使用手动插补实现")
    return(run_bjs_manual(data, horizon, fe_type))
  }
}

# ---- 使用 didimputation 包 ----
run_bjs_package <- function(data, horizon) {
  library(didimputation)

  bjs_data <- data %>%
    mutate(
      first_treat = ifelse(G == 0, 0, G),
      cohort_year = first_treat
    )

  bjs_out <- tryCatch({
    did_imputation(
      data    = bjs_data,
      yname   = "Y",
      gname   = "first_treat",
      tname   = "period",
      idname  = "id",
      horizon = TRUE,
      pretrends = TRUE
    )
  }, error = function(e) {
    warning("didimputation failed: ", e$message)
    return(NULL)
  })

  if (is.null(bjs_out)) {
    return(list(att = NA, se = NA, event_study = NULL, method = "bjs_imputation"))
  }

  # 提取事件研究
  es <- bjs_out

  list(
    att = ifelse(is.null(bjs_out$estimate), NA, mean(bjs_out$estimate[bjs_out$term == "post"])),
    se = ifelse(is.null(bjs_out$std.error), NA, mean(bjs_out$std.error[bjs_out$term == "post"])),
    event_study = if (!is.null(bjs_out)) {
      data.frame(
        event_time = bjs_out$term,
        estimate = bjs_out$estimate,
        se = bjs_out$std.error
      )
    } else NULL,
    method = "bjs_imputation"
  )
}

# ---- 手动实现 BJS 插补法 ----
run_bjs_manual <- function(data, horizon, fe_type) {

  # ---- 1. 标记处理观测和干净控制观测 ----
  # 干净控制: never-treated 或尚未处理 (not-yet-treated)
  df <- data %>%
    mutate(
      is_treated = D == 1,
      is_clean = (G == 0) | (period < G)  # 从未处理或尚未处理
    )

  # ---- 2. 用干净控制估计 Y(0) 模型 ----
  y0_data <- df %>% filter(is_clean)

  if (nrow(y0_data) < 10) {
    warning("BJS: insufficient clean controls for estimation")
    return(list(att = NA, se = NA, event_study = NULL, method = "bjs_imputation"))
  }

  # 固定效应模型: Y(0) ~ X1 + X2 + unit_FE + time_FE
  y0_model <- tryCatch({
    feols(Y ~ X1 + X2 | id + period, data = y0_data)
  }, error = function(e) {
    # 如果 X1, X2 共线，只用固定效应
    feols(Y ~ 1 | id + period, data = y0_data)
  })

  # ---- 3. 插补处理观测的 Y(0) ----
  treated_obs <- df %>% filter(is_treated)
  treated_obs$Y0_hat <- predict(y0_model, newdata = treated_obs)

  # ---- 4. 计算处理效应 τ_{it} = Y_{it} - Y(0)_hat ----
  treated_obs <- treated_obs %>%
    mutate(
      tau_hat = Y - Y0_hat,
      event_time = period - G
    )

  # ---- 5. 按事件时间聚合 ----
  event_summary <- treated_obs %>%
    filter(event_time >= min(horizon), event_time <= max(horizon)) %>%
    group_by(event_time) %>%
    summarise(
      estimate = mean(tau_hat, na.rm = TRUE),
      se = sd(tau_hat, na.rm = TRUE) / sqrt(n()),
      n = n(),
      .groups = "drop"
    ) %>%
    arrange(event_time)

  # ---- 6. 平均 ATT (处理后的平均值) ----
  post_summary <- treated_obs %>%
    filter(event_time >= 0) %>%
    summarise(
      att = mean(tau_hat, na.rm = TRUE),
      se = sd(tau_hat, na.rm = TRUE) / sqrt(n())
    )

  list(
    att = post_summary$att,
    se = post_summary$se,
    event_study = event_summary,
    method = "bjs_imputation"
  )
}
