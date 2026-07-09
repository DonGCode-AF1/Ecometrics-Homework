# ============================================================================
# 任务二：匹配策略 — 滚动 PSM-DID (重写版)
# ============================================================================
# 策略：对每个 cohort，在处理后各时期重新匹配 not-yet-treated 控制组，
#       计算 event-time-specific ATT。

library(MatchIt)
library(dplyr)
library(sandwich)

#' 滚动 PSM-DID 估计
rolling_psm_did <- function(data, cov_formula = "D ~ X1 + X2",
                             method = "nearest", ratio = 1, caliper = NULL) {

  cohorts <- data %>% filter(G > 0) %>% distinct(G) %>% pull(G) %>% sort()

  event_coefs <- list()

  for (g in cohorts) {
    treated_ids <- data %>% filter(G == g) %>% distinct(id) %>% pull(id)

    # pre-treatment 协变量取 g-1 期
    pre_cov <- data %>%
      filter(period == g - 1) %>%
      filter(id %in% treated_ids | G == 0 | G > g) %>%
      mutate(treat_group = ifelse(id %in% treated_ids, 1, 0))

    if (sum(pre_cov$treat_group) == 0 || sum(pre_cov$treat_group == 0) < 5) next

    # 匹配
    m_out <- tryCatch({
      matchit(
        as.formula(paste("treat_group", "~", gsub("D ~ ", "", cov_formula))),
        data = pre_cov,
        method = method, ratio = ratio, caliper = caliper,
        distance = "glm", link = "logit"
      )
    }, error = function(e) NULL)
    if (is.null(m_out)) next

    w <- pre_cov %>% mutate(w = m_out$weights) %>% filter(w > 0) %>% select(id, w)

    # 对每个事件时间 e = t - g 估计 ATT
    for (e in c(-4:-1, 0:6)) {
      t <- g + e
      if (t < 1 || t > max(data$period)) next

      # 在时期 t 取匹配样本
      period_data <- data %>%
        filter(period == t) %>%
        inner_join(w, by = "id") %>%
        mutate(treated = ifelse(G == g, 1, 0))

      if (sum(period_data$treated) == 0) next

      mod <- tryCatch({
        lm(Y ~ treated, data = period_data, weights = w)
      }, error = function(e) NULL)
      if (is.null(mod)) next

      event_coefs[[length(event_coefs) + 1]] <- data.frame(
        event_time = e,
        estimate   = coef(mod)["treated"],
        se         = sqrt(vcovHC(mod, type = "HC1")["treated", "treated"]),
        n_treated  = sum(period_data$treated),
        n_control  = sum(period_data$treated == 0)
      )
    }
  }

  if (length(event_coefs) == 0) {
    return(list(att = NA, se = NA, event_study = NULL, method = "rolling_psm"))
  }

  event_df <- bind_rows(event_coefs) %>%
    group_by(event_time) %>%
    summarise(
      estimate = weighted.mean(estimate, n_treated + n_control, na.rm = TRUE),
      se = sqrt(weighted.mean(se^2, n_treated + n_control, na.rm = TRUE)),
      .groups = "drop"
    ) %>% arrange(event_time)

  post <- event_df %>% filter(event_time >= 0)
  if (nrow(post) > 0) {
    att_avg <- mean(post$estimate, na.rm = TRUE)
    att_se  <- sqrt(mean(post$se^2, na.rm = TRUE))
  } else {
    att_avg <- NA; att_se <- NA
  }

  list(att = att_avg, se = att_se, event_study = event_df, method = "rolling_psm")
}
