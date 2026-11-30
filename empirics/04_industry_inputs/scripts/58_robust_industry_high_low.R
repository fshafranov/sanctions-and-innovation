# 58_robust_industry_high_low.R: simple binary TWFE DiD for the industry design. The 69 NACE 3-digit industries of
# script 41 are split at the median of EU ban coverage (end-2023): High = above median (34), Low = below (35); the
# same split as fig75 (script 50).
#   Event study: y_it = sum_{t != 2021} b_t High_i 1[year = t] + industry FE + year FE, 2015-2025, base 2021
#   Pooled:      y_it = b High_i Post_t + industry FE + year FE, Post = 2022+
# Estimators: PPML on counts (main, as in script 41), OLS on the count level, OLS on log(n). SEs clustered by industry.
# Percent effects: exp(beta) - 1 for PPML and log OLS; for the level OLS, beta / 2021 mean patents of the High industries.
# Pre-trend: joint test of the 2015-2020 coefficients, clustered Wald and pairs cluster bootstrap-t (B draws).
# Pooled p also by randomization inference: High labels permuted across industries (R draws).
# Output: empirics/04_industry_inputs/tables/industry_high_low.csv, industry_high_low_es.csv (figure: script 59, fig76;
#         two-period weighting check: script 60)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
B <- 499
R <- 1000
pat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
cov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE)
keep <- pat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(pre = mean(n)) %>% filter(pre >= 10)
d0 <- pat %>% filter(between(year, 2015, 2025)) %>% complete(nace3, year = 2015:2025, fill = list(n = 0)) %>%
  inner_join(cov %>% filter(west_imports > 0, nace3 %in% keep$nace3), by = "nace3")
hb <- distinct(d0, nace3, coverage) %>% mutate(high = as.integer(ntile(coverage, 2) == 2))
d0 <- d0 %>% inner_join(hb %>% select(nace3, high), by = "nace3") %>% mutate(post = as.integer(year >= 2022))
stopifnot(n_distinct(d0$nace3) == 69, nrow(d0) == 69 * 11, !anyDuplicated(d0[c("nace3", "year")]),
          sum(hb$high) == 34, all(d0$n > 0))
cat("High:", sum(hb$high), "industries, coverage", round(range(hb$coverage[hb$high == 1]), 3),
    "| Low:", sum(1 - hb$high), "industries, coverage", round(range(hb$coverage[hb$high == 0]), 3), "\n")

EST <- list("PPML, count (main)" = function(f, d) fepois(f, data = d, cluster = ~nace3),
            "OLS, count level" = function(f, d) feols(f, data = d, cluster = ~nace3),
            "OLS, log(n)" = function(f, d) feols(as.formula(paste("log(n) ~", deparse1(f[[3]]))), data = d, cluster = ~nace3))  # not update(): it wraps "| FE" in parentheses
LEADS <- "^year::(201[5-9]|2020):high$"
f_es <- n ~ i(year, high, ref = 2021) | nace3 + year
f_po <- n ~ high:post | nace3 + year

boot_pre <- function(est, d, m) {
  k <- grep(LEADS, names(coef(m))); b <- coef(m)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(m)[k, k], b)) / length(k)
  ul <- unique(d$nace3); dl <- split(d, d$nace3)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[as.character(s[i])]] %>% mutate(nace3 = i)))
    tryCatch({
      mb <- est(f_es, dd); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(e) NA_real_)
  })
  c(p_boot = mean(Ws >= W0, na.rm = TRUE), ok = sum(!is.na(Ws)))
}
ri <- function(est, b0) {
  bs <- replicate(R, {
    dd <- d0 %>% select(-high) %>% inner_join(hb %>% transmute(nace3, high = sample(high)), by = "nace3")
    tryCatch(coef(est(f_po, dd))[["high:post"]], error = function(e) NA_real_)
  })
  mean(abs(bs) >= abs(b0), na.rm = TRUE)
}

base_high <- mean(d0$n[d0$year == 2021 & d0$high == 1])  # level-OLS percent base
cat("2021 mean patents, High industries:", round(base_high, 1), "\n")
res <- list(); esl <- list()
for (nm in names(EST)) {
  est <- EST[[nm]]
  me <- est(f_es, d0); mp <- est(f_po, d0)
  bp <- boot_pre(est, d0, me)
  b <- coef(mp)[["high:post"]]
  res[[nm]] <- tibble(estimator = nm, beta = b, se = se(mp)[["high:post"]], p = pvalue(mp)[["high:post"]],
                      p_ri = ri(est, b), pct = if (nm == "OLS, count level") 100 * b / base_high else 100 * (exp(b) - 1),
                      pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = bp[["p_boot"]],
                      boot_ok = bp[["ok"]], n = nobs(mp), industries = n_distinct(d0$nace3), high = sum(hb$high))
  esl[[nm]] <- broom::tidy(me) %>% filter(str_detect(term, "high")) %>%
    transmute(estimator = nm, year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(estimator = nm, year = 2021L, beta = 0, se = 0))
}
out <- bind_rows(res); es <- bind_rows(esl) %>% arrange(estimator, year)
stopifnot(nrow(es) == 3 * 11, all(out$boot_ok >= 0.9 * B))
write_csv(out, file.path(TAB_DIR, "industry_high_low.csv"))
write_csv(es, file.path(TAB_DIR, "industry_high_low_es.csv"))
print(out %>% mutate(across(where(is.double), ~ round(., 3))), width = Inf)
print(es %>% mutate(across(c(beta, se), ~ round(., 3))) %>% pivot_wider(names_from = estimator, values_from = c(beta, se)))

