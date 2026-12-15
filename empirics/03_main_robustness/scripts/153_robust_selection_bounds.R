# 153_robust_selection_bounds.R: bounds on the causal effect of more ban coverage without strong parallel trends, from
# assumptions on the sign of selection (Callaway, Goodman-Bacon and Sant'Anna, Section 5.1) and on monotone treatment
# response (14 Dec 2026; user request: bounds for the main result).
# Dose: Total supplier export-ban coverage in 2023Q1 (main, DOSE2), three maps; panel and outcome as 145 (official IPC,
# fractional, 35 fields, 2015-2025, PPML, field and year FE, clustered by field).
#
# Logic (two dose levels h > l; ATT(d|g) = effect of dose d for fields that got dose g, relative to no sanctions):
#   observed  Delta = E[dY | D = h] - E[dY | D = l] = ATT(h|h) - ATT(l|l)               (standard parallel trends)
#           = [ATT(h|h) - ATT(l|h)]  +  [ATT(l|h) - ATT(l|l)]
#             theta: causal effect of h vs l    selection: high-dose fields vs low-dose fields at the same dose l
#   (S+) positive selection  ATT(d|l) <= ATT(d|h): high-coverage fields would have done no worse at the same dose
#        -> selection >= 0 -> theta <= Delta                                     (Delta is an upper bound on theta)
#   (S-) negative selection  ATT(d|l) >= ATT(d|h): high-coverage fields would have done worse at the same dose
#        -> selection <= 0 -> theta >= Delta                                     (Delta is a lower bound on theta)
#   (MTR) monotone response  ATT(l|g) >= ATT(h|g): more coverage never raises patenting -> theta <= 0
#   Identified sets: S+ : (-inf, Delta];  S+ & MTR : (-inf, min(Delta, 0)];  S- & MTR : [Delta, 0];  MTR alone: (-inf, 0].
#   S- alone: [Delta, +inf).
# Applied to
#   (1) terciles: E[P_ft] = exp(a_f + g_t + Delta_M Mid_f post_t + Delta_H Top_f post_t), Delta = Delta_H (top vs bottom
#       third of coverage); exact in log-ratio terms under ratio parallel trends (effects as log ratios);
#   (2) the main slope: E[P_ft] = exp(a_f + g_t + beta Cov_f post_t), Cov z-scored. With a linear dose response the
#       same argument holds slope by slope (CGS: ACRT(d|d) <= d/dd E[dY | D = d] under S+); beta averages the slopes
#       with positive TWFE weights, so the bounds carry over to the weighted average (approximate for PPML).
#   (3) the per-field synthetic DiD slope (150, donors: same field abroad): the same bounds on the cross-field slope.
# Each on all 35 fields and without the health fields 13-16 (see SAMPLES below).
# Confidence intervals: one-sided 95% for the estimated endpoint (Delta - 1.645 se or Delta + 1.645 se; the other
# endpoint is 0 or infinite, so the Imbens-Manski interval reduces to this).
# Output: empirics/03_main_robustness/tables/selection_bounds.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")
Z1 <- qnorm(0.95)

fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(field, year, y = n_frac, post = as.integer(year >= 2022))
cov0 <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "supplier", sanctioner == "Total") %>% select(map, field, coverage)
stopifnot(nrow(cov0) == 3 * 35)
tau <- read_csv(file.path(TAB_DIR, "sdid_fields.csv"), show_col_types = FALSE) %>% filter(pool == "same field") %>% select(field, tau_sdid)
# Samples: all 35 fields; without the health fields 13-16 (medical technology, organic fine chemistry, biotechnology,
# pharmaceuticals; 14 Dec 2026, user request): their post-2022 rise (wartime medical demand, state support for domestic
# medicines) is the clearest source of negative selection. z-scores and thirds are recomputed within each sample.
HEALTH <- 13:16
SAMPLES <- list("all 35 fields" = 1:35, "without health fields 13-16" = setdiff(1:35, HEALTH))

est <- imap_dfr(SAMPLES, function(keep, smp) map_dfr(MAPS, function(m) {
  cv <- cov0 %>% filter(map == m, field %in% keep) %>% mutate(z = as.numeric(scale(coverage)), third = ntile(coverage, 3))
  d <- fpan %>% inner_join(cv, by = "field") %>%
    mutate(zp = z * post, mid = as.integer(third == 2) * post, top = as.integer(third == 3) * post)
  s <- fepois(y ~ zp | field + year, data = d, cluster = ~field)
  t3 <- fepois(y ~ mid + top | field + year, data = d, cluster = ~field)
  # synthetic DiD slope: per-field effects (150, donors: same field abroad) on coverage, HC1
  ds <- tau %>% inner_join(cv, by = "field"); ms <- lm(tau_sdid ~ z, data = ds)
  tibble(sample = smp, map = m, n_fields = nrow(cv),
         estimate = c("main slope, per SD (PPML)", "top vs bottom third (PPML)", "synthetic DiD slope, per SD (150)"),
         delta = c(coef(s)[["zp"]], coef(t3)[["top"]], coef(ms)[["z"]]),
         se = c(se(s)[["zp"]], se(t3)[["top"]], sqrt(sandwich::vcovHC(ms, type = "HC1")["z", "z"])))
}))

bounds <- est %>% cross_join(tibble(assumption = c("S+ (high-coverage fields no worse at equal dose)", "S+ and MTR",
                                                   "S- (high-coverage fields worse at equal dose) and MTR", "S- alone"))) %>%
  mutate(lower = case_when(str_starts(assumption, "S\\+") ~ -Inf, TRUE ~ delta),
         upper = case_when(assumption == "S+ and MTR" ~ pmin(delta, 0), str_starts(assumption, "S\\+") ~ delta,
                           assumption == "S- alone" ~ Inf, TRUE ~ 0),
         ci_lower = if_else(is.finite(lower), lower - Z1 * se, -Inf),
         ci_upper = case_when(assumption == "S+ and MTR" ~ pmin(delta + Z1 * se, 0), str_starts(assumption, "S\\+") ~ delta + Z1 * se,
                              assumption == "S- alone" ~ Inf, TRUE ~ 0),
         excludes_zero = ci_upper < 0) %>%
  mutate(map = factor(map, MAPS)) %>% arrange(sample, estimate, map)
write_csv(bounds, file.path(TAB_DIR, "selection_bounds.csv"))
print(est %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf)
print(bounds %>% select(sample, estimate, map, assumption, lower, upper, ci_lower, ci_upper, excludes_zero) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
