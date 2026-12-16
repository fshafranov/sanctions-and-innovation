# 162_robust_contdid_subclass_zero.R: continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna; R package
# contdid) at IPC subclass level against subclasses with exactly zero coverage (15 Dec 2026; user request: run contdid
# on subclasses against the true zero-coverage group, the paper's setting with an untreated group).
# Dose: Total supplier export-ban coverage in 2023Q1 by subclass (rule V9, subclass_sanctioner_coverage_2023q1.csv), as
# 156 and 160. Maps: product-name (text) and ALP only; the industry map has no subclass with zero coverage (min 0.019).
# Comparison: subclasses with coverage == 0, coded as never-treated (gname 0); all others treated from 2022 with their
# own dose. Under standard parallel trends with the zero group the overall level parameter is
#   ATT^o  = E[ATT(D|D) | D > 0] = E[dY | D > 0] - E[dY | D = 0]                  (binary DiD, dose-density weighted)
# and the overall slope parameter (strong parallel trends; CGS Section 3.1, Corollary 3.1)
#   ACRT^o = E[ACRT(D|D) | D > 0] = mean over treated subclasses of the fitted slope at their own dose.
# Both average over the dose distribution of the treated subclasses, each subclass equally (no size weights).
# Outcome as 113: patents relative to the subclass's own 2015-21 mean (n / n_pre, linear), years 2015-2024 (2025 left
# out, as 113/149), official IPC, fractional counts, domestic invention patents.
# Sample: subclasses with at least 2 patents a year in 2015-21 (as 113; own earlier choice, kept: n / n_pre is unstable
# for smaller subclasses) and a coverage value on the map; variant without health (WIPO fields 13-16).
# Curves: parametric global polynomial (cubic, no interior knots, as 113 for subclasses) on yearly data, and the
# nonparametric CCK estimator on two periods (2015-21 and 2022-24 means), as 113. Multiplier bootstrap, 1,000 draws.
# Event studies (level and slope, cubic, yearly, default varying base period) and the TWFE weights on ACRT(d)
# (CGS Theorem 3.4: w(l) = (E[D | D >= l] - E[D]) P(D >= l) / Var(D), zero group at 0) next to the dose density among
# treated subclasses, for the figures in 163.
# Output: empirics/03_main_robustness/tables/contdid_subclass_zero.csv, contdid_subclass_zero_curves.csv,
#         contdid_subclass_zero_es.csv, contdid_subclass_zero_weights.csv, contdid_subclass_zero.rds
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(contdid))
set.seed(20261215)
PROC <- here("data", "processed")
YEARS <- 2015:2024
HEALTH <- 13:16

spat <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% select(subclass, year, n = n_frac)
cov <- read_csv(file.path(PROC, "sanction_lists", "subclass_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sanctioner == "Total", map %in% c("text", "alp"), !is.na(field)) %>% select(map, subclass, field, cov = coverage)
span <- spat %>% filter(subclass %in% cov$subclass) %>% complete(subclass, year = YEARS, fill = list(n = 0)) %>%
  group_by(subclass) %>% mutate(n_pre = mean(n[year <= 2021]), y = n / n_pre) %>% ungroup() %>% filter(n_pre >= 2)

panel_for <- function(map, sample) {
  c <- cov %>% filter(map == !!map, subclass %in% span$subclass)
  if (sample == "without health (fields 13-16)") c <- c %>% filter(!field %in% HEALTH)
  span %>% inner_join(c %>% select(subclass, cov), by = "subclass") %>%
    mutate(id = as.integer(factor(subclass)), D = cov, G = if_else(cov == 0, 0, 2022)) %>% as.data.frame()
}

fit <- function(x, spec) {
  args <- list(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", aggregation = "dose",
               control_group = "nevertreated", biters = 1000, cband = TRUE)
  if (spec == "CCK (2 periods)") {
    x <- x %>% mutate(year = if_else(year <= 2021, 1L, 2L), G = if_else(G > 0, 2, 0)) %>%
      group_by(id, year, D, G) %>% summarise(y = mean(y), .groups = "drop") %>% as.data.frame()
    lv <- do.call(cont_did, c(args, list(data = x, target_parameter = "level", dose_est_method = "cck")))
    sl <- do.call(cont_did, c(args, list(data = x, target_parameter = "slope", dose_est_method = "cck")))
  } else {
    lv <- sl <- do.call(cont_did, c(args, list(data = x, target_parameter = "level", degree = 3, num_knots = 0)))
  }
  list(lv = lv, sl = sl)
}

grid <- expand_grid(map = c("text", "alp"), sample = c("all subclasses", "without health (fields 13-16)"),
                    spec = c("cubic", "CCK (2 periods)"))
fits <- pmap(grid, function(map, sample, spec) fit(panel_for(map, sample), spec))
res <- pmap_dfr(mutate(grid, i = row_number()), function(map, sample, spec, i) {
  x <- panel_for(map, sample)
  u <- distinct(x, id, cov, G)
  r <- fits[[i]]
  tibble(map, sample, spec, n_subclasses = nrow(u), n_zero = sum(u$G == 0),
         mean_dose_treated = mean(u$cov[u$G > 0]), sd_dose_treated = sd(u$cov[u$G > 0]),
         att = r$lv$overall_att, att_se = r$lv$overall_att_se, acrt = r$sl$overall_acrt, acrt_se = r$sl$overall_acrt_se) %>%
    mutate(acrt_per_sd = acrt * sd_dose_treated, acrt_per_sd_se = acrt_se * sd_dose_treated)
})
write_csv(res, file.path(TAB_DIR, "contdid_subclass_zero.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

curves <- map2_dfr(seq_along(fits), fits, function(i, r) {
  bind_rows(tibble(param = "att", dose_value = r$lv$dose, est = r$lv$att.d, se = r$lv$att.d_se, crit_uniform = r$lv$att.d_crit.val),
            tibble(param = "acrt", dose_value = r$sl$dose, est = r$sl$acrt.d, se = r$sl$acrt.d_se, crit_uniform = r$sl$acrt.d_crit.val)) %>%
    bind_cols(grid[i, ])
})
write_csv(curves, file.path(TAB_DIR, "contdid_subclass_zero_curves.csv"))

es_grid <- expand_grid(map = c("text", "alp"), sample = c("all subclasses", "without health (fields 13-16)"),
                       param = c("level", "slope"))
es_obj <- pmap(es_grid, function(map, sample, param) {
  cont_did(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", data = panel_for(map, sample),
           target_parameter = param, aggregation = "eventstudy", control_group = "nevertreated", degree = 3,
           num_knots = 0, biters = 1000)
})
es <- map2_dfr(seq_along(es_obj), es_obj, function(i, r) {
  e <- r$event_study
  tibble(event_time = e$egt, year = 2022 + e$egt, est = e$att.egt, se = e$se.egt, crit = e$crit.val.egt) %>% bind_cols(es_grid[i, ])
})
write_csv(es, file.path(TAB_DIR, "contdid_subclass_zero_es.csv"))

weights <- pmap_dfr(distinct(grid, map, sample), function(map, sample) {
  D <- panel_for(map, sample) %>% distinct(id, D) %>% pull(D)
  l <- seq(0, 1, by = 0.005); m <- mean(D); v <- mean((D - m)^2)
  w <- sapply(l, function(z) if (any(D >= z)) (mean(D[D >= z]) - m) * mean(D >= z) / v else 0)
  dens <- density(D[D > 0], from = 0, to = 1, n = length(l))
  bind_rows(tibble(dose_value = l, value = w, what = "twfe_weight_acrt"),
            tibble(dose_value = dens$x, value = dens$y, what = "density_treated")) %>%
    mutate(map = map, sample = sample, mean_dose = m)
})
write_csv(weights, file.path(TAB_DIR, "contdid_subclass_zero_weights.csv"))
saveRDS(list(grid = grid, fits = fits, es_grid = es_grid, es = es_obj), file.path(TAB_DIR, "contdid_subclass_zero.rds"))
