# 60_explore_estimator_weights.R: how PPML, OLS on counts and OLS on log(n) weight industries (appendix
# reports/estimator_weights_2026-11-26.tex). Same 69 industries and High/Low median split as script 58.
# (1) Two periods (yearly means 2015-2021 vs 2022-2025), industry FE + period FE + High x Post: the three estimators
#     have closed forms, asserted against the regressions (see the block comment below).
# (2) Full panel (2015-2025, year FE): PPML vs OLS on log(n) weighted by PPML fitted counts (the linearised PPML
#     first-order condition) vs unweighted OLS on log(n).
# (3) Number macros for the appendix from this script's tables and from industry_high_low.csv (58), estimators.csv (54).
# Output: empirics/03_main_robustness/tables/industry_high_low_2x2.csv, estimator_weights_panel.csv, estimator_weights_macros.tex
source(here::here("empirics", "common", "00_setup.R"))
pat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
cov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE)
keep <- pat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(pre = mean(n)) %>% filter(pre >= 10)
d0 <- pat %>% filter(between(year, 2015, 2025)) %>% complete(nace3, year = 2015:2025, fill = list(n = 0)) %>%
  inner_join(cov %>% filter(west_imports > 0, nace3 %in% keep$nace3), by = "nace3")
hb <- distinct(d0, nace3, coverage) %>% mutate(high = as.integer(ntile(coverage, 2) == 2))
d0 <- d0 %>% inner_join(hb %>% select(nace3, high), by = "nace3") %>% mutate(post = as.integer(year >= 2022))
stopifnot(n_distinct(d0$nace3) == 69, nrow(d0) == 69 * 11, sum(hb$high) == 34, all(d0$n > 0))

# Two-period (2x2) version: weighting of the three estimators (appendix, reports/estimator_weights_*.tex) -----------
# Each industry's pre (2015-2021) and post (2022-2025) yearly mean; industry FE + period FE + High x Post. With two
# periods the three estimators have closed forms (asserted below):
#   OLS level: beta = mean_H(dY) - mean_L(dY);  OLS log: beta = mean_H(dlog Y) - mean_L(dlog Y);
#   PPML:      beta = log(S_H,post / S_H,pre) - log(S_L,post / S_L,pre), S = group totals,
#              and S_post / S_pre = 1 + sum_i w_i g_i with w_i = Y_i,pre / S_pre (pre-period size weights).
d2 <- d0 %>% mutate(period = ifelse(year >= 2022, "post", "pre")) %>% group_by(nace3, high, period) %>%
  summarise(n = mean(n), .groups = "drop") %>% mutate(post = as.integer(period == "post"))
stopifnot(nrow(d2) == 2 * 69)
w2 <- d2 %>% select(nace3, high, period, n) %>% pivot_wider(names_from = period, values_from = n) %>%
  mutate(g = post / pre - 1, dlog = log(post) - log(pre), dy = post - pre)
b_lvl <- coef(feols(n ~ high:post | nace3 + post, data = d2))[[1]]
b_log <- coef(feols(log(n) ~ high:post | nace3 + post, data = d2))[[1]]
b_ppml <- coef(fepois(n ~ high:post | nace3 + post, data = d2))[[1]]
grp <- w2 %>% group_by(high) %>%
  summarise(k = n(), S_pre = sum(pre), S_post = sum(post), mean_pre = mean(pre), mean_dy = mean(dy),
            mean_dlog = mean(dlog), g_unw = mean(g), g_w = sum(pre * g) / sum(pre), .groups = "drop") %>% arrange(high)
H <- grp %>% filter(high == 1); L <- grp %>% filter(high == 0)
cf_lvl <- H$mean_dy - L$mean_dy
cf_log <- H$mean_dlog - L$mean_dlog
cf_ppml <- log(H$S_post / H$S_pre) - log(L$S_post / L$S_pre)
stopifnot(abs(b_lvl - cf_lvl) < 1e-8, abs(b_log - cf_log) < 1e-8, abs(b_ppml - cf_ppml) < 1e-6,
          abs(H$S_post / H$S_pre - (1 + H$g_w)) < 1e-10, abs(L$S_post / L$S_pre - (1 + L$g_w)) < 1e-10)
# share of the High group's pre-period patents in its 5 largest industries (how concentrated the weights are)
top5 <- w2 %>% filter(high == 1) %>% arrange(desc(pre)) %>% summarise(s = sum(head(pre, 5)) / sum(pre)) %>% pull(s)
tab2 <- bind_rows(
  tibble(group = c("Low", "High"), k = grp$k, S_pre = grp$S_pre, S_post = grp$S_post, mean_pre = grp$mean_pre,
         g_weighted = grp$g_w, g_unweighted = grp$g_unw, mean_dlog = grp$mean_dlog, mean_dy = grp$mean_dy,
         top5_share_high = c(NA, top5)),
  tibble(group = "Estimator", beta_ols_level = b_lvl, beta_ols_level_pct = 100 * b_lvl / H$mean_pre,
         beta_ols_log = b_log, beta_ols_log_pct = 100 * (exp(b_log) - 1),
         beta_ppml = b_ppml, beta_ppml_pct = 100 * (exp(b_ppml) - 1)))
write_csv(tab2, file.path(TAB_DIR, "industry_high_low_2x2.csv"))
print(tab2 %>% mutate(across(where(is.double), ~ round(., 4))), width = Inf)

# (2) full panel: PPML ~ OLS on log(n) weighted by fitted counts -------------------------------------------------
mp <- fepois(n ~ high:post | nace3 + year, data = d0, cluster = ~nace3)
d0$mu <- fitted(mp)
b_full <- c(ppml = coef(mp)[[1]],
            wls_mu = coef(feols(log(n) ~ high:post | nace3 + year, data = d0, weights = ~mu))[[1]],
            ols_log = coef(feols(log(n) ~ high:post | nace3 + year, data = d0))[[1]],
            wls_pre = coef(feols(log(n) ~ high:post | nace3 + year, data = d0 %>%
                                   inner_join(w2 %>% select(nace3, pre_w = pre), by = "nace3"), weights = ~pre_w))[[1]])
tabp <- tibble(spec = names(b_full), beta = unname(b_full), pct = 100 * (exp(beta) - 1))
write_csv(tabp, file.path(TAB_DIR, "estimator_weights_panel.csv"))
print(tabp %>% mutate(across(where(is.double), ~ round(., 4))))

# (3) macros ----------------------------------------------------------------------------------------------------
hl <- read_csv(file.path(tab_dir("04_industry_inputs"), "industry_high_low.csv"), show_col_types = FALSE)
est <- read_csv(file.path(TAB_DIR, "estimators.csv"), show_col_types = FALSE)
stopifnot(nrow(hl) == 3, nrow(est) == 9)
f3 <- function(x) formatC(x, format = "f", digits = 3)
f1 <- function(x) formatC(x, format = "f", digits = 1)
fp <- function(x) ifelse(x < 0.001, "<0.001", formatC(x, format = "f", digits = 3))
m <- c()
add <- function(name, val) m[[name]] <<- val
for (k in seq_len(nrow(hl))) {
  tag <- c("PPML, count (main)" = "Ppml", "OLS, count level" = "Lvl", "OLS, log(n)" = "Log")[[hl$estimator[k]]]
  add(paste0("hl", tag, "Beta"), if (tag == "Lvl") f1(hl$beta[k]) else f3(hl$beta[k]))
  add(paste0("hl", tag, "Se"), if (tag == "Lvl") f1(hl$se[k]) else f3(hl$se[k]))
  add(paste0("hl", tag, "Pct"), f1(hl$pct[k])); add(paste0("hl", tag, "P"), fp(hl$p[k]))
  add(paste0("hl", tag, "Pri"), fp(hl$p_ri[k])); add(paste0("hl", tag, "Boot"), fp(hl$pre_boot_p[k]))
  add(paste0("hl", tag, "Wald"), fp(hl$pre_wald_p[k]))
}
add("hlHigh", hl$high[1]); add("hlLow", hl$industries[1] - hl$high[1]); add("hlInd", hl$industries[1])
add("hlBaseHigh", f1(mean(d0$n[d0$year == 2021 & d0$high == 1])))
for (g in c("Low", "High")) {
  r <- tab2 %>% filter(group == g)
  add(paste0("tt", g, "Spre"), formatC(r$S_pre, format = "f", digits = 0, big.mark = ","))
  add(paste0("tt", g, "Spost"), formatC(r$S_post, format = "f", digits = 0, big.mark = ","))
  add(paste0("tt", g, "Mpre"), f1(r$mean_pre))
  add(paste0("tt", g, "Gw"), f1(100 * r$g_weighted)); add(paste0("tt", g, "Gu"), f1(100 * r$g_unweighted))
  add(paste0("tt", g, "Dlog"), f3(r$mean_dlog)); add(paste0("tt", g, "Dy"), f1(r$mean_dy))
}
e2 <- tab2 %>% filter(group == "Estimator")
add("ttTopFive", f1(100 * tab2$top5_share_high[tab2$group == "High"]))
add("ttLvl", f1(e2$beta_ols_level)); add("ttLvlPct", f1(e2$beta_ols_level_pct))
add("ttLog", f3(e2$beta_ols_log)); add("ttLogPct", f1(e2$beta_ols_log_pct))
add("ttPpml", f3(e2$beta_ppml)); add("ttPpmlPct", f1(e2$beta_ppml_pct))
add("pwPpml", f3(b_full[["ppml"]])); add("pwWlsMu", f3(b_full[["wls_mu"]]))
add("pwOlsLog", f3(b_full[["ols_log"]])); add("pwWlsPre", f3(b_full[["wls_pre"]]))
for (k in seq_len(nrow(est))) {
  pn <- c("WIPO fields, industry map" = "Fi", "WIPO fields, product-name map" = "Fp", "69 NACE industries" = "In")[[est$panel[k]]]
  tag <- c("PPML, count (main)" = "Ppml", "OLS, count level" = "Lvl", "OLS, log(n)" = "Log")[[est$estimator[k]]]
  add(paste0("es", pn, tag), if (tag == "Lvl") f1(est$beta[k]) else f3(est$beta[k]))
  add(paste0("es", pn, tag, "Pct"), f1(est$pct[k]))
}
stopifnot(!anyDuplicated(names(m)), all(grepl("^[A-Za-z]+$", names(m))))
writeLines(c("% generated by empirics/03_main_robustness/scripts/60_explore_estimator_weights.R; do not edit",
             sprintf("\\newcommand{\\%s}{%s}", names(m), unlist(m))), file.path(TAB_DIR, "estimator_weights_macros.tex"))
cat(length(m), "macros written\n")
