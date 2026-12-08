# 113_robust_contdid.R: continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna) with Callaway's R package
# contdid (alpha, 0.1.3): dose-response curves ATT(d) and ACRT(d) for fields and IPC subclasses on the ALP map (CD1,
# 8 Dec 2026; user request: curves at field and subclass level, the paper's high-vs-low comparison, the nonparametric
# CCK option, and coverage in force in 2023Q1 as an alternative dose).
# Dose: a unit's ban coverage on the ALP map, fixed over time; all treated units start in 2022. Two dose measures:
#   end2023 : coverage at the end of 2023 (rule C1; field_ban_coverage_alp.csv, subclass_ban_coverage_points.csv)
#   2023Q1  : coverage in force on average over 1 Jan - 31 Mar 2023 (field_ban_coverage_periods.csv, scheme quarter,
#             cov22; subclass_ban_coverage_points.csv, point 2023Q1)
# No unit is untreated, so the least-covered units are the comparison group, coded as never-treated (dose 0, gname 0):
#   fields: coverage < 0.05 (pharmaceuticals, biotechnology, medical technology), or the bottom quartile;
#   subclasses: coverage < 0.02, or the bottom decile.
# Level effects are therefore not identified: the "ATT" curve is ATT(d|d) - ATT(d_low|d_low), the effect of dose d
# relative to whatever the low group experienced (ordinary parallel trends with the low group). ACRT(d), the slope,
# does not depend on the reference group but needs strong parallel trends.
# Outcome: patents relative to the unit's own 2015-21 mean (linear; zero years allowed). Years 2015-2024 (2025 left
# out: about 85% of its eventual grants are in the register). Counts: official IPC, fractional (fields: over fields;
# subclasses: over subclasses), domestic, mass filers dropped. Subclasses: at least 2 patents a year in 2015-21 and
# some Western imports mapped.
# Curves: parametric B-spline (global polynomial: linear and quadratic for 35 fields, cubic for subclasses) on yearly
# data; nonparametric CCK (Chen, Christensen and Kankanala) for subclasses, which the package runs only on two
# periods, so pre-war (2015-21) and post-war (2022-24) years are averaged. Inference: multiplier bootstrap, 1,000
# draws, uniform bands (cband). Event studies: aggregation "eventstudy", default varying base period.
# TWFE weights on ACRT(d) (CGS Theorem 3.4): w(l) = (E[D | D >= l] - E[D]) P(D >= l) / Var(D), dose D with the low
# group at 0.
# Output: empirics/03_main_robustness/tables/contdid_reference.csv, contdid_overall.csv, contdid_curves.csv,
#         contdid_es.csv, contdid_weights.csv, contdid_results.rds (estimate objects for the package's own plots)
# For a test run without touching the tables, set OUT_DIR to another folder (and POINTS_FILE to a test copy of the
# subclass coverage file).
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(contdid))
if (nzchar(Sys.getenv("OUT_DIR"))) TAB_DIR <- Sys.getenv("OUT_DIR")
set.seed(20261208)
PROC <- here("data", "processed")
BITERS <- 1000
YEARS <- 2015:2024

# ---- data -------------------------------------------------------------------------------------------------------
fpat <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% select(field, year, n = n_frac)
fdose <- bind_rows(
  read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE) %>%
    filter(sample == "manuf", event == "eu2022", year == 2023, map == "alp") %>% transmute(field, dose = "end2023", cov = coverage),
  read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage_periods.csv"), show_col_types = FALSE) %>%
    filter(scheme == "quarter", period == "2023Q1", map == "alp") %>% transmute(field, dose = "2023Q1", cov = cov22))
stopifnot(nrow(fdose) == 2 * 35)

spat <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS)
sdose <- read_csv(Sys.getenv("POINTS_FILE", file.path(PROC, "subclass_ban_coverage", "subclass_ban_coverage_points.csv")),
                  show_col_types = FALSE) %>%
  filter(map == "alp", point %in% c("end2023", "2023Q1"), west_pre > 0) %>% transmute(subclass, field, dose = point, cov = coverage)
spat <- spat %>% filter(subclass %in% sdose$subclass) %>%
  complete(subclass, year = YEARS, fill = list(n_frac = 0)) %>% select(subclass, year, n = n_frac)

relative <- function(d, id) d %>% group_by(across(all_of(id))) %>% mutate(n_pre = mean(n[year <= 2021]), y = n / n_pre) %>% ungroup()
fpan <- relative(fpat, "field")
span <- relative(spat, "subclass") %>% filter(n_pre >= 2) %>% mutate(id = as.integer(factor(subclass)))

# reference (low-dose) groups, coded as never-treated
panel_for <- function(level, dose, ref) {
  if (level == "fields") {
    x <- fpan %>% inner_join(fdose %>% filter(dose == !!dose) %>% select(field, cov), by = "field") %>% mutate(id = field)
    low <- if (ref == "near zero") x$cov < 0.05 else x$cov <= quantile(distinct(x, id, cov)$cov, 0.25)
  } else {
    x <- span %>% inner_join(sdose %>% filter(dose == !!dose) %>% select(subclass, cov), by = "subclass")
    low <- if (ref == "near zero") x$cov < 0.02 else x$cov <= quantile(distinct(x, id, cov)$cov, 0.10)
  }
  x %>% mutate(D = if_else(low, 0, cov), G = if_else(low, 0, 2022)) %>% as.data.frame()
}
REFS <- c("near zero", "bottom quantile")
grid <- crossing(level = c("fields", "subclasses"), dose = c("end2023", "2023Q1"), ref = REFS)
reference <- pmap_dfr(grid, function(level, dose, ref) {
  x <- panel_for(level, dose, ref) %>% distinct(id, cov, G)
  tibble(level, dose, ref, units = nrow(x), in_low_group = sum(x$G == 0), max_low_dose = max(x$cov[x$G == 0]),
         sd_dose = sd(x$cov))
})
write_csv(reference, file.path(TAB_DIR, "contdid_reference.csv"))
print(reference)

# ---- dose-response curves ---------------------------------------------------------------------------------------
fit <- function(x, spec) {
  args <- list(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", aggregation = "dose",
               control_group = "nevertreated", biters = BITERS, cband = TRUE)
  if (spec == "CCK (2 periods)") {
    x <- x %>% mutate(year = if_else(year <= 2021, 1L, 2L), G = if_else(G > 0, 2, 0)) %>%
      group_by(id, year, D, G) %>% summarise(y = mean(y), .groups = "drop") %>% as.data.frame()
    lv <- do.call(cont_did, c(args, list(data = x, target_parameter = "level", dose_est_method = "cck")))
    sl <- do.call(cont_did, c(args, list(data = x, target_parameter = "slope", dose_est_method = "cck")))
  } else {
    deg <- c(linear = 1, quadratic = 2, cubic = 3)[[spec]]
    lv <- sl <- do.call(cont_did, c(args, list(data = x, target_parameter = "level", degree = deg, num_knots = 0)))
  }
  list(lv = lv, sl = sl)
}
SPECS <- list(fields = c("linear", "quadratic"), subclasses = c("cubic", "CCK (2 periods)"))
runs <- grid %>% mutate(spec = map(level, ~ SPECS[[.x]])) %>% unnest(spec)
res <- pmap(runs, function(level, dose, ref, spec) fit(panel_for(level, dose, ref), spec))

overall <- bind_cols(runs, map_dfr(res, ~ tibble(att = .x$lv$overall_att, att_se = .x$lv$overall_att_se,
                                                 acrt = .x$sl$overall_acrt, acrt_se = .x$sl$overall_acrt_se))) %>%
  left_join(reference %>% select(level, dose, ref, sd_dose), by = c("level", "dose", "ref")) %>%
  mutate(acrt_per_sd = acrt * sd_dose, acrt_per_sd_se = acrt_se * sd_dose)
write_csv(overall, file.path(TAB_DIR, "contdid_overall.csv"))
print(overall %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

curves <- map2_dfr(seq_along(res), res, function(i, r) {
  bind_rows(tibble(param = "att", dose_value = r$lv$dose, est = r$lv$att.d, se = r$lv$att.d_se, crit_uniform = r$lv$att.d_crit.val),
            tibble(param = "acrt", dose_value = r$sl$dose, est = r$sl$acrt.d, se = r$sl$acrt.d_se, crit_uniform = r$sl$acrt.d_crit.val)) %>%
    bind_cols(runs[i, ])
})
write_csv(curves, file.path(TAB_DIR, "contdid_curves.csv"))

# ---- event studies (parametric, near-zero reference) ------------------------------------------------------------
es_grid <- crossing(level = c("fields", "subclasses"), dose = c("end2023", "2023Q1"), param = c("level", "slope"))
es_obj <- pmap(es_grid, function(level, dose, param) {
  cont_did(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", data = panel_for(level, dose, "near zero"),
           target_parameter = param, aggregation = "eventstudy", control_group = "nevertreated",
           degree = if (level == "fields") 1 else 3, biters = BITERS)
})
es <- map2_dfr(seq_along(es_obj), es_obj, function(i, r) {
  e <- r$event_study
  tibble(event_time = e$egt, year = 2022 + e$egt, est = e$att.egt, se = e$se.egt, crit = e$crit.val.egt) %>% bind_cols(es_grid[i, ])
})
write_csv(es, file.path(TAB_DIR, "contdid_es.csv"))

# ---- TWFE weights on ACRT(d) and the dose distribution ----------------------------------------------------------
weights <- pmap_dfr(distinct(grid, level, dose), function(level, dose) {
  D <- panel_for(level, dose, "near zero") %>% distinct(id, D) %>% pull(D)
  l <- seq(0, 1, by = 0.005); m <- mean(D); v <- mean((D - m)^2)
  w <- sapply(l, function(z) if (any(D >= z)) (mean(D[D >= z]) - m) * mean(D >= z) / v else 0)
  dens <- density(D[D > 0], from = 0, to = 1, n = length(l))
  bind_rows(tibble(dose_value = l, value = w, what = "twfe_weight_acrt"),
            tibble(dose_value = dens$x, value = dens$y, what = "density_treated")) %>%
    mutate(level = level, dose = dose, mean_dose = m)
})
write_csv(weights, file.path(TAB_DIR, "contdid_weights.csv"))

saveRDS(list(runs = runs, res = res, es_grid = es_grid, es = es_obj), file.path(TAB_DIR, "contdid_results.rds"))
