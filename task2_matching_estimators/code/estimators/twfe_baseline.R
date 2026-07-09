# ============================================================================
# 任务二：基准对比 — 传统 TWFE (Two-Way Fixed Effects)
# ============================================================================
# 作为"反面教材"，展示 TWFE 在交错处理下的偏误 (Goodman-Bacon 2021)。

library(fixest)
library(dplyr)

#' 传统 TWFE 估计
#'
#' @param data 面板数据框
#' @param dynamic 是否估计动态处理效应 (事件研究)
#' @param pretrend_test 是否包含处理前趋势检验项
#'
#' @return list(att, se, event_study, model)
run_twfe_baseline <- function(data, dynamic = TRUE, pretrend_test = FALSE) {

  df <- data

  # ---- 1. 静态 TWFE: Y ~ D + unit_FE + time_FE ----
  static_model <- tryCatch({
    feols(Y ~ D | id + period, data = df, vcov = ~id)
  }, error = function(e) {
    warning("TWFE static failed: ", e$message)
    return(NULL)
  })

  if (!is.null(static_model)) {
    twfe_att <- coef(static_model)["D"]
    twfe_se  <- se(static_model)["D"]
  } else {
    twfe_att <- NA; twfe_se <- NA
  }

  # ---- 2. 事件研究 TWFE: Y ~ sum_{e != -1} 1{event_time = e} + FE ----
  if (dynamic) {
    df <- df %>%
      mutate(
        event_time_bin = ifelse(G == 0, -999, period - G),
        # 限制事件时间范围, 避免小样本bin
        event_time_bin = pmax(pmin(event_time_bin, 8), -5)
      )

    # 将 event_time = -1 设为基准组
    df$event_time_bin <- as.factor(df$event_time_bin)
    df$event_time_bin <- relevel(df$event_time_bin, ref = "-1")

    event_model <- tryCatch({
      feols(Y ~ event_time_bin | id + period, data = df, vcov = ~id)
    }, error = function(e) {
      warning("TWFE event study failed: ", e$message)
      return(NULL)
    })

    if (!is.null(event_model)) {
      coefs <- coef(event_model)
      ses   <- se(event_model)
      event_levels <- gsub("event_time_bin", "", names(coefs))

      event_df <- data.frame(
        event_time = as.numeric(event_levels),
        estimate = as.numeric(coefs),
        se = as.numeric(ses),
        ci_lower = as.numeric(coefs) - 1.96 * as.numeric(ses),
        ci_upper = as.numeric(coefs) + 1.96 * as.numeric(ses)
      ) %>%
        arrange(event_time)
    } else {
      event_df <- NULL
    }
  } else {
    event_df <- NULL
  }

  list(
    att = twfe_att,
    se = twfe_se,
    event_study = event_df,
    static_model = static_model,
    method = "twfe"
  )
}
