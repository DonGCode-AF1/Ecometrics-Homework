# ============================================================================
# 任务二：现代 DID 估计量 — Callaway-Sant'Anna (2021)
# ============================================================================
# 使用 did 包实现组别-时期 ATT 估计。
# 参考文献: Callaway, B., & Sant'Anna, P. H. (2021). JoE, 225(2), 200-230.

library(did)
library(dplyr)

#' Callaway-Sant'Anna 估计
#'
#' @param data 面板数据框
#' @param control_group 对照组: "nevertreated" (默认) | "notyettreated"
#' @param base_period 基准期: "universal" 使用 g-1 作为各 cohort 的基准
#'
#' @return list(att, se, event_study, agg_info)
run_cs_estimator <- function(data, control_group = "nevertreated",
                              base_period = "universal") {

  # 确保数据格式正确
  cs_data <- data %>%
    mutate(
      first_treat = ifelse(G == 0, 0, G),  # never-treated → 0
      Y_obs = Y
    )

  # ---- 1. 估计分组-时期 ATT ----
  cs_out <- tryCatch({
    att_gt(
      yname   = "Y",
      tname   = "period",
      idname  = "id",
      gname   = "first_treat",
      data    = cs_data,
      control_group = control_group,
      base_period = base_period,
      bstrap  = TRUE,
      biters  = 200,        # bootstrap 次数 (正式运行时 ≥ 1000)
      cband   = TRUE,
      clustervars = "id",
      print_details = FALSE
    )
  }, error = function(e) {
    warning("CS att_gt failed: ", e$message)
    return(NULL)
  })

  if (is.null(cs_out)) {
    return(list(att = NA, se = NA, event_study = NULL, method = "callaway_santanna"))
  }

  # ---- 2. 聚合为事件研究 ----
  es_out <- tryCatch({
    aggte(cs_out, type = "dynamic", min_e = -5, max_e = 8, na.rm = TRUE)
  }, error = function(e) {
    warning("CS aggte(dynamic) failed: ", e$message)
    return(NULL)
  })

  # ---- 3. 聚合为简单平均 ATT ----
  simple_agg <- tryCatch({
    aggte(cs_out, type = "simple", na.rm = TRUE)
  }, error = function(e) {
    warning("CS aggte(simple) failed: ", e$message)
    return(NULL)
  })

  # ---- 4. 提取结果 ----
  if (!is.null(simple_agg)) {
    att_val <- simple_agg$overall.att
    att_se  <- simple_agg$overall.se
  } else {
    att_val <- NA; att_se <- NA
  }

  # 事件研究系数
  if (!is.null(es_out)) {
    event_df <- data.frame(
      event_time = es_out$egt,
      estimate   = es_out$att.egt,
      se         = es_out$se.egt,
      ci_lower   = es_out$att.egt - 1.96 * es_out$se.egt,
      ci_upper   = es_out$att.egt + 1.96 * es_out$se.egt
    )
  } else {
    event_df <- NULL
  }

  list(
    att = att_val,
    se = att_se,
    event_study = event_df,
    cs_object = cs_out,
    method = "callaway_santanna"
  )
}
