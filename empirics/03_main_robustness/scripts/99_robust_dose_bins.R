# 99_robust_dose_bins.R: the main field-level test read through Callaway, Goodman-Bacon and Sant'Anna (CGS, "Difference-
# in-Differences with a Continuous Treatment", arXiv 2107.02637v8, Dec 2025) (CD1, 30 Nov 2026; user request).
# Every field has some ban coverage (no untreated group, CGS Remark 3.1), so comparisons are against the least-covered
# fields: under parallel trends a bin's effect is ATT(d|d) - ATT(d_L|d_L) (CGS Thm 3.2); reading it as the causal
# effect of more coverage needs strong parallel trends (CGS Assumption SPT), which pre-trends cannot test.
# (1) Dose bins: fields in quartiles (main) or quintiles of EU ban coverage (end-2023, raw share); saturated
#     bin x post (pooled) and bin x year (event study, base 2021), lowest bin = reference (CGS eq. 4.1 with the
#     lowest dose group as comparison). PPML (main outcome, as pre-registered) and OLS on log(n) (CGS's linear case;
#     no zeros among the 35 fields 2015-2025).
# (2) Summary ACRT^glob (CGS eq. 4.7, no untreated group): steps between adjacent bins scaled by the difference in mean
#     coverage, averaged with the bins' shares of fields (bins 2..J); reported per SD of coverage to compare with the
#     pre-registered TWFE coefficient. SE by the delta method from the clustered bin covariance (bin means treated
#     as fixed).
# (3) TWFE weight diagnostic (CGS Table 1, eq. 3.1; computed from the coverage distribution only, no outcomes):
#     causal-response weights w_acrt on each step between adjacent field coverages (sum to 1); level weights
#     w_lev = (d - mean)/(N Var) (sum to 0); Wald weights |d - mean| within the above-mean ("effective treated") and
#     below-mean ("effective comparison") groups. PPML adds size weights: linearising its score with field and year FE,
#     a field's weight is proportional to its expected count, so the PPML version uses the pre-period (2019-21) mean
#     count mu_f: weights mu_f |d - mean_mu(d)| around the count-weighted mean (an approximation, labelled as such).
# Inference: SEs clustered by field; Wald pre-tests of the bin x year leads (all bins jointly and per bin). No RI.
# Output: empirics/03_main_robustness/tables/dose_bins.csv, dose_bins_es.csv, dose_acrt.csv, twfe_weights.csv,
#         dose_bins_raw.csv (raw totals by coverage quartile and year)
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% select(field, year, y = n_frac)
stopifnot(nrow(fpan) == 35 * length(YEARS), min(fpan$y) > 0)
fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(field, map, coverage, field_en)
stopifnot(nrow(fcov) == 70)

prep <- function(mp, nb) {
  cv <- fcov %>% filter(map == mp) %>% mutate(bin = ntile(coverage, nb), ban = as.numeric(scale(coverage)))
  fpan %>% inner_join(cv, by = "field") %>% mutate(post = as.integer(year >= 2022), ly = log(y), bin = factor(bin))
}
fit <- function(d, fml, est) if (est == "PPML") fepois(fml, data = d, cluster = ~field) else feols(fml, data = d, cluster = ~field)

pooled <- list(); es <- list(); acrt <- list()
for (mp in c("industry", "text")) for (nb in c(4, 5)) for (est in c("PPML", "OLS log")) {
  d <- prep(mp, nb)
  lhs <- if (est == "PPML") "y" else "ly"
  info <- tibble(map = mp, bins = nb, estimator = est)
  # pre-registered TWFE coefficient (per SD of coverage), for comparison
  m0 <- fit(d, as.formula(paste(lhs, "~ ban:post | field + year")), est)
  # (1) pooled bins
  mp1 <- fit(d, as.formula(paste(lhs, "~ i(bin, post, ref = 1) | field + year")), est)
  bm <- d %>% distinct(field, bin, coverage) %>% group_by(bin) %>% summarise(m = mean(coverage), n = n(), lo = min(coverage), hi = max(coverage), .groups = "drop")
  b <- coef(mp1); V <- vcov(mp1)
  nm <- paste0("bin::", 2:nb, ":post")
  stopifnot(all(nm %in% names(b)))
  pooled[[length(pooled) + 1]] <- bind_cols(info, bm %>% mutate(beta = c(0, b[nm]), se = c(0, sqrt(diag(V)[nm])),
                                                                p = c(NA, pvalue(mp1)[nm])))
  # (2) ACRT^glob: sum_j w_j (beta_j - beta_{j-1}) / (m_j - m_{j-1}), w_j = n_j / sum_{k>=2} n_k
  L <- matrix(0, 1, nb - 1, dimnames = list(NULL, nm)); w <- bm$n[2:nb] / sum(bm$n[2:nb])
  for (j in 2:nb) {
    s <- w[j - 1] / (bm$m[j] - bm$m[j - 1])
    L[1, j - 1] <- L[1, j - 1] + s
    if (j > 2) L[1, j - 2] <- L[1, j - 2] - s
  }
  a <- drop(L %*% b[nm]); sa <- sqrt(drop(L %*% V[nm, nm] %*% t(L)))
  sdc <- sd(distinct(d, field, coverage)$coverage)
  acrt[[length(acrt) + 1]] <- bind_cols(info, tibble(acrt_glob_per_unit = a, se_per_unit = sa, acrt_glob_per_sd = a * sdc, se_per_sd = sa * sdc,
                                                     p = 2 * pnorm(-abs(a / sa)), twfe_per_sd = coef(m0)[["ban:post"]], twfe_se = se(m0)[["ban:post"]],
                                                     top_vs_bottom = b[nm[nb - 1]], top_vs_bottom_se = sqrt(V[nm[nb - 1], nm[nb - 1]]), sd_coverage = sdc))
  # event study by bin
  me <- fit(d, as.formula(paste(lhs, "~ i(year, bin, ref = 2021, ref2 = 1) | field + year")), est)
  t <- broom::tidy(me) %>% transmute(term, beta = estimate, se = std.error,
                                     year = as.integer(str_extract(term, "20\\d\\d")), bin = as.integer(str_extract(term, "\\d+$")))
  pre <- wald(me, keep = "^year::20(1[5-9]|20)", print = FALSE)$p
  pre_bin <- map_dbl(2:nb, ~ wald(me, keep = paste0("^year::20(1[5-9]|20):bin::", .x, "$"), print = FALSE)$p)
  es[[length(es) + 1]] <- bind_cols(info, t %>% select(-term)) %>% bind_rows(bind_cols(info, tibble(beta = 0, se = 0, year = 2021L, bin = 2:nb))) %>%
    left_join(tibble(bin = 2:nb, pre_wald_p_bin = pre_bin), by = "bin") %>% mutate(pre_wald_p_joint = pre)
  cat(sprintf("%-8s %d bins %-7s TWFE/SD %+.3f (%.3f) | bins vs lowest: %s | ACRT/SD %+.3f (%.3f) | pre joint %.3f\n", mp, nb, est,
              coef(m0)[["ban:post"]], se(m0)[["ban:post"]], paste(sprintf("%+.3f", b[nm]), collapse = " "), a * sdc, sa * sdc, pre))
}
write_csv(bind_rows(pooled), file.path(TAB_DIR, "dose_bins.csv"))
# raw totals by coverage quartile and year (no regression), log change relative to 2021
raw <- map_dfr(c("industry", "text"), function(mp) prep(mp, 4) %>% group_by(map = mp, bin, year) %>%
                 summarise(n = sum(y), cov_lo = min(coverage), cov_hi = max(coverage), .groups = "drop")) %>%
  group_by(map, bin) %>% mutate(log_rel_2021 = log(n) - log(n[year == 2021])) %>% ungroup()
write_csv(raw, file.path(TAB_DIR, "dose_bins_raw.csv"))
write_csv(bind_rows(es), file.path(TAB_DIR, "dose_bins_es.csv"))
write_csv(bind_rows(acrt), file.path(TAB_DIR, "dose_acrt.csv"))

# (3) TWFE weights from the coverage distribution (CGS Table 1, eq. 3.1), per field, both maps
mu <- fpan %>% filter(year %in% 2019:2021) %>% group_by(field) %>% summarise(mu = mean(y), .groups = "drop")
wts <- map_dfr(c("industry", "text"), function(mp) {
  cv <- fcov %>% filter(map == mp) %>% inner_join(mu, by = "field") %>% arrange(coverage)
  d <- cv$coverage; N <- length(d); md <- mean(d); vd <- mean((d - md)^2)
  # causal-response weights on the step from the previous field's coverage to this one (Yitzhaki form, discrete):
  # w_j proportional to (d_j - d_{j-1}) * (E[D | D >= d_j] - E[D]) * P(D >= d_j)
  step <- c(NA, diff(d))
  wa <- map_dbl(seq_len(N), function(j) if (j == 1) NA else step[j] * (mean(d[j:N]) - md) * (N - j + 1) / N)
  wa <- wa / sum(wa, na.rm = TRUE)
  mmu <- sum(cv$mu * d) / sum(cv$mu)
  side <- ifelse(d > md, "above mean (effective treated)", "below mean (effective comparison)")
  sidep <- ifelse(d > mmu, "above mean (effective treated)", "below mean (effective comparison)")
  cv %>% transmute(map = mp, field, field_en, coverage, pre_mean_count = mu, w_acrt_step = wa, w_lev = (d - md) / (N * vd),
                   side_ols = side, w_wald_ols = abs(d - md) / ave(abs(d - md), side, FUN = sum),
                   side_ppml = sidep, w_wald_ppml = mu * abs(d - mmu) / ave(mu * abs(d - mmu), sidep, FUN = sum),
                   dose_share = 1 / N)
})
stopifnot(abs(sum(wts$w_acrt_step, na.rm = TRUE) - 2) < 1e-9)
write_csv(wts, file.path(TAB_DIR, "twfe_weights.csv"))
print(wts %>% filter(map == "industry") %>% select(field_en, coverage, w_acrt_step, w_wald_ols, w_wald_ppml, side_ppml) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
