# ============================================================================
# 任务二：匹配策略 — 同期 PSM-DID
# ============================================================================
# 策略：在每个 cohort 进入时，使用该时点尚未处理的单位作为控制池，
#       进行倾向得分匹配后估计 DID。

library(MatchIt)
library(fixest)
library(dplyr)

#' 同期 PSM-DID 估计
#'
#' @param data 面板数据框, 需包含列: id, period, Y, D, G, X1, X2, cohort
#' @param cov_formula 倾向得分公式 (字符), 如 "D ~ X1 + X2"
#' @param method 匹配方法: "nearest" (默认), "cem", "full"
#' @param ratio 匹配比例 (默认 1:1)
#' @param caliper 卡尺距离 (默认 NULL = 无)
#'
#' @return 包含 ATT 估计值、标准误等信息的 list
psm_did_same_period <- function(data, cov_formula = "D ~ X1 + X2",
                                 method = "nearest", ratio = 1, caliper = NULL) {
  # ---- 1. 识别处理队列和进入时间 ----
  cohorts <- data %>%
    filter(G > 0) %>%
    distinct(G) %>%
    pull(G) %>%
    sort()

  results <- list()
  att_all <- c()
  weights_all <- c()

  for (g in cohorts) {
    # ---- 2. 构建该 cohort 的分析样本 ----
    # 处理组: 在时期 g 首次接受处理的单位
    treated_units <- data %>%
      filter(G == g) %>%
      distinct(id) %>%
      pull(id)

    # 控制组池: 在时期 g 尚未处理的单位 (含 never-treated)
    control_pool <- data %>%
      filter(G == 0 | G > g) %>%
      distinct(id) %>%
      pull(id)

    # 取 g-1 期的协变量进行匹配 (匹配应在处理前)
    pre_period <- g - 1

    match_data <- data %>%
      filter(period == pre_period) %>%
      mutate(
        treat_group = ifelse(id %in% treated_units, 1, 0)
      ) %>%
      filter(id %in% c(treated_units, control_pool))

    # ---- 3. 倾向得分匹配 ----
    if (nrow(match_data) < 10 || sum(match_data$treat_group) == 0) {
      warning(sprintf("Cohort g=%d: insufficient data for matching, skipping", g))
      next
    }

    m_out <- tryCatch({
      matchit(
        as.formula(paste("treat_group", "~", gsub("D ~ ", "", cov_formula))),
        data = match_data,
        method = method,
        ratio = ratio,
        caliper = caliper,
        distance = "glm",
        link = "logit"
      )
    }, error = function(e) {
      warning(sprintf("Cohort g=%d: matchit failed — %s", g, e$message))
      return(NULL)
    })

    if (is.null(m_out)) next

    # ---- 4. 提取匹配权重 ----
    match_weights <- match_data %>%
      mutate(weights = m_out$weights) %>%
      filter(weights > 0) %>%
      select(id, weights)

    # ---- 5. 用匹配权重估计 DID ----
    # 取匹配样本的 2x2 面板 (g-1 和 g 期)
    did_data <- data %>%
      filter(id %in% match_weights$id) %>%
      filter(period %in% c(pre_period, g)) %>%
      left_join(match_weights, by = "id") %>%
      mutate(
        post = ifelse(period >= g, 1, 0),
        treated = ifelse(id %in% treated_units, 1, 0)
      )

    # 加权 DID 回归: Y ~ treated + post + treated:post
    did_model <- tryCatch({
      feols(Y ~ treated * post, data = did_data, weights = did_data$weights,
            vcov = "hetero")
    }, error = function(e) {
      warning(sprintf("Cohort g=%d: DID regression failed — %s", g, e$message))
      return(NULL)
    })

    if (is.null(did_model)) next

    # ---- 6. 提取 ATT ----
    coef_table <- coeftable(did_model)
    att_idx <- which(rownames(coef_table) == "treated:post")
    if (length(att_idx) == 0) att_idx <- which(grepl("treated.*post", rownames(coef_table)))

    if (length(att_idx) > 0) {
      att_val <- coef_table[att_idx[1], "Estimate"]
      att_se  <- coef_table[att_idx[1], "Std. Error"]
    } else {
      att_val <- NA; att_se <- NA
    }

    results[[as.character(g)]] <- list(
      cohort = g,
      att = att_val,
      se = att_se,
      n_treated = length(treated_units),
      n_control = length(unique(match_weights$id)) - length(treated_units),
      n_matched = nrow(match_weights)
    )
  }

  # ---- 7. 汇总: 简单平均各 cohort 的 ATT ----
  att_vals <- sapply(results, function(x) x$att)
  att_ses  <- sapply(results, function(x) x$se)
  valid <- !is.na(att_vals)

  if (sum(valid) == 0) {
    warning("psm_did_same_period: No valid ATT estimates")
    return(list(att = NA, se = NA, cohort_results = results, method = "same_period_psm"))
  }

  # 简单平均
  att_avg <- mean(att_vals[valid], na.rm = TRUE)
  # 平均标准误 (保守,考虑 cohort 间独立)
  att_se_avg <- sqrt(mean(att_ses[valid]^2, na.rm = TRUE))

  list(
    att = att_avg,
    se = att_se_avg,
    n_cohorts = sum(valid),
    cohort_results = results,
    method = "same_period_psm"
  )
}
