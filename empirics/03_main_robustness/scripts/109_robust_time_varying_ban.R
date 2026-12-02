# 109_robust_time_varying_ban.R: the main field-level test with ban coverage that changes over time with the sanctions
# packages instead of being fixed at its end-2023 value (TV1, 2 Dec 2026; user request). The pre-registered main test
# (script 25) is unchanged.
# Treatment (process_ban_timing_panels.py): cov22_ft = coverage by the 2022 EU bans in force, averaged over the period's
#   days (0 before 28 Feb 2022, so every field starts untreated; at end-2023 equal to rule C1). The 2014 list (Annex II,
#   oil-industry goods, about 1% of a field's imports) was an authorisation requirement, not a ban, and is left out of
#   the main dose (user decision, 2 Dec 2026). Robustness: inc_ft = coverage added from 2022 when the 2014 list counts as
#   a pre-war dose (cov - cov2014), and period-specific slopes on the 2014 dose. Raw share 0-1; also per SD of end-2023
#   coverage (the pre-registered scale) for comparison with the main test's -0.096.
# Period schemes: quarter (main: 2015Q1-2025Q2, ru_inv_field_quarter.csv), year (2015-2025, official yearly panel),
#   package (quarters to 2021Q4, then one interval per sanctions package to 30 Jun 2025; PPML with log(days) offset,
#   so the outcome is a filing rate).
# (A) TWFE, PPML: n_ft = exp(beta cov22_ft + field FE + period FE); variants: the dose including the 2014 list (inc_ft), + period-specific slopes on cov2014_f
#     (conditional parallel trends given the pre-war dose), dose lagged one year; three maps (industry, main; product-name; ALP, MAP3). SEs clustered by
#     field. RI for the main row: whole dose paths permuted across fields (2,000 draws).
# (B) Pre-trends on the pre-war sample (2015-2021): (1) leads, do a field's 2022-23 doses predict its outcomes one and
#     two years earlier (quarters: leads of 4 and 8; years: 1 and 2); (2) does the 2014 dose predict a
#     linear trend in 2015-21 (cov2014 x year)?
# (C) Heterogeneous adoption design (de Chaisemartin, Ciccia, D'Haultfoeuille and Knau; R package DIDHAD): every field's
#     dose rises from zero in 2022Q1, none stays untreated, so fields with doses near zero serve as quasi-untreated
#     (local-linear estimate at dose 0). Outcome log(n) (linear estimator), treatment cov22_ft (zero for every field
#     before 2022, as the design requires; the paper's results cover a common non-zero starting dose but not different
#     ones, so the 2014 list cannot enter as a baseline); variant with inc_ft; effects for every period
#     after adoption (static scaling by the dose in that period), placebos, Yatchew test of a linear dose-response (no
#     rejection = TWFE's linear specification is not rejected), quasi-untreated-group test. Quarter and year schemes,
#     both maps; quarter scheme also with field-specific linear trends (trends_lin). DIDmultiplegtDYN is not usable: it
#     needs fields whose dose does not change in a period, and every field's dose rises at every package.
# Output: empirics/03_main_robustness/tables/time_varying_ban.csv, time_varying_ban_pre.csv, time_varying_ban_had.csv
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(DIDHAD))
set.seed(20261202)
R <- 2000
PROC <- here("data", "processed")

cov <- read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage_periods.csv"), show_col_types = FALSE)
c23 <- bind_rows(read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023)
MAPS <- c("industry", "text", "alp")
stopifnot(setequal(names(table(c23$map)), MAPS), nrow(c23) == 3 * 35)
SD23 <- c23 %>% group_by(map) %>% summarise(sd = sd(coverage)) %>% deframe()
yr <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(between(year, 2015, 2025)) %>% complete(field = 1:35, year = 2015:2025, fill = list(n_frac = 0)) %>%
  transmute(field, period = as.character(year), n = n_frac, days = 1)
qt <- read_csv(file.path(PROC, "ru_quarterly", "ru_inv_field_quarter.csv"), show_col_types = FALSE) %>%
  complete(field = 1:35, quarter, fill = list(n = 0)) %>% transmute(field, period = quarter, n, days = 1)
pk <- read_csv(file.path(PROC, "ru_quarterly", "ru_inv_field_package.csv"), show_col_types = FALSE) %>% select(field, period, n, days)
PANELS <- list(quarter = qt, year = yr, package = pk)
LAG1Y <- c(quarter = 4, year = 1, package = NA)

prep <- function(scheme, mp) {
  cv <- cov %>% filter(scheme == !!scheme, map == mp) %>% select(field, period, start, cov2014, inc, cov22)
  d <- PANELS[[scheme]] %>% select(-any_of("days")) %>% inner_join(cv, by = c("field", "period")) %>%
    inner_join(PANELS[[scheme]] %>% select(field, period, days), by = c("field", "period")) %>%
    arrange(field, start) %>% group_by(field) %>% mutate(t = row_number()) %>% ungroup() %>%
    mutate(ly = log(n / days), pre = start < as.Date("2022-01-01"), yr = as.integer(format(start, "%Y")))
  stopifnot(n_distinct(d$field) == 35, !anyDuplicated(d[c("field", "period")]), nrow(d) == 35 * n_distinct(d$period))
  if (!is.na(LAG1Y[[scheme]])) {
    k <- LAG1Y[[scheme]]
    d <- d %>% group_by(field) %>% mutate(dose_lag = lag(cov22, k, default = 0), dose_lead1 = lead(cov22, k),
                                          dose_lead2 = lead(cov22, 2 * k)) %>% ungroup()
  }
  d
}
fit <- function(fml, d) {
  if (all(d$days == 1)) fepois(fml, data = d, cluster = ~field) else fepois(fml, data = d, offset = ~log(days), cluster = ~field)
}

# ---- (A) TWFE ------------------------------------------------------------------------------------------------
ri_paths <- function(d) {
  b0 <- coef(fit(n ~ cov22 | field + period, d))[["cov22"]]
  paths <- d %>% select(field, period, cov22) %>% pivot_wider(names_from = period, values_from = cov22)
  base <- d %>% select(-cov22)
  perm <- replicate(R, {
    pp <- paths %>% mutate(field = sample(field)) %>% pivot_longer(-field, names_to = "period", values_to = "cov22")
    coef(fepois(n ~ cov22 | field + period, data = base %>% inner_join(pp, by = c("field", "period"))))[["cov22"]]
  })
  mean(abs(perm) >= abs(b0))
}
row <- function(m, v, scheme, mp, spec) {
  tibble(scheme = scheme, map = mp, spec = spec, beta = coef(m)[[v]], se = se(m)[[v]], p = pvalue(m)[[v]],
         beta_per_sd23 = coef(m)[[v]] * SD23[[mp]], se_per_sd23 = se(m)[[v]] * SD23[[mp]], nobs = nobs(m))
}
rows <- list()
for (scheme in names(PANELS)) for (mp in MAPS) {
  d <- prep(scheme, mp)
  rows <- c(rows, list(
    row(fit(n ~ cov22 | field + period, d), "cov22", scheme, mp, "2022 bans (main)"),
    row(fit(n ~ cov22 | field + period + period[cov2014], d), "cov22", scheme, mp, "2022 bans, + period slopes on 2014 dose"),
    row(fit(n ~ inc | field + period, d), "inc", scheme, mp, "incl. 2014 list: dose added from 2022")))
  if (!is.na(LAG1Y[[scheme]])) rows <- c(rows, list(row(fit(n ~ dose_lag | field + period, d), "dose_lag", scheme, mp, "2022 bans, lagged one year")))
}
res <- bind_rows(rows)
main_d <- prep("quarter", "industry")
res <- res %>% mutate(p_ri = ifelse(scheme == "quarter" & map == "industry" & spec == "2022 bans (main)", ri_paths(main_d), NA_real_))
pre_reg <- read_csv(file.path(tab_dir("02_main_design"), "patents_official.csv"), show_col_types = FALSE) %>%
  filter(spec == "field + year FE (pre-registered)", outcome == "n_frac", map == "industry") %>% slice(1)
res <- bind_rows(tibble(scheme = "year", map = "industry", spec = "pre-registered: end-2023 coverage (SD) x post",
                        beta_per_sd23 = pre_reg$beta, se_per_sd23 = pre_reg$se, p_ri = pre_reg$p_ri), res)
write_csv(res, file.path(TAB_DIR, "time_varying_ban.csv"))
print(res %>% select(-nobs) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

# ---- (B) pre-trends --------------------------------------------------------------------------------------------
pre <- map_dfr(c("quarter", "year"), function(scheme) map_dfr(MAPS, function(mp) {
  d <- prep(scheme, mp) %>% filter(pre)
  m1 <- fit(n ~ dose_lead1 + dose_lead2 | field + period, d)
  m2 <- fit(n ~ cov2014:yr | field + period, d)
  bind_rows(broom::tidy(m1) %>% mutate(test = "leads: later added dose on pre-war outcomes"),
            tibble(term = "Wald p, leads = 0", estimate = wald(m1, keep = "lead", print = FALSE)$p, test = "leads: later added dose on pre-war outcomes"),
            broom::tidy(m2) %>% mutate(test = "2014 dose x linear trend, 2015-2021")) %>%
    mutate(scheme = scheme, map = mp)
}))
write_csv(pre, file.path(TAB_DIR, "time_varying_ban_pre.csv"))
print(pre %>% select(scheme, map, test, term, estimate, std.error, p.value) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

# ---- (C) DIDHAD ----------------------------------------------------------------------------------------------
had <- function(scheme, mp, trends = FALSE, v = "cov22") {
  d <- prep(scheme, mp)
  stopifnot(all(d$n > 0), all(d[[v]][d$start < as.Date("2022-01-01")] == 0))
  nef <- sum(!d$pre & d$field == 1); npl <- if (scheme == "quarter") 8 else 4
  out <- tryCatch({
    r <- did_had(as.data.frame(d), "ly", "field", "t", v, effects = nef, placebo = npl, trends_lin = trends,
                 yatchew = TRUE, graph_off = TRUE)$results
    m <- r$resmat; yt <- r$yatchew_test
    tibble(term = rownames(m), estimate = m[, "Estimate"], se = m[, "SE"], ci_lo = m[, "LB.CI"], ci_hi = m[, "UB.CI"],
           bandwidth = m[, "BW"], n_in_bw = m[, "N.BW"], qug_p = m[, "p.val"], yatchew_p = yt[rownames(m), 4], error = NA_character_)
  }, error = function(e) tibble(term = NA_character_, estimate = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, error = conditionMessage(e)))
  out %>% mutate(scheme = scheme, map = mp, trends_lin = trends, treatment = v,
                 estimate_per_sd23 = estimate * SD23[[mp]], ci_lo_per_sd23 = ci_lo * SD23[[mp]], ci_hi_per_sd23 = ci_hi * SD23[[mp]])
}
hres <- bind_rows(had("quarter", "industry"), had("quarter", "text"), had("quarter", "alp"),
                  had("quarter", "industry", trends = TRUE),
                  had("year", "industry"), had("year", "text"), had("year", "alp"), had("year", "industry", v = "inc"))
write_csv(hres, file.path(TAB_DIR, "time_varying_ban_had.csv"))
print(hres %>% select(scheme, map, trends_lin, treatment, term, estimate_per_sd23, ci_lo_per_sd23, ci_hi_per_sd23, qug_p, yatchew_p, error) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
