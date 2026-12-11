# 139_robust_contdid_sanctioners.R: continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna; R package contdid)
# with ban coverage by sanctioner (CD2, 9 Dec 2026; user request: contdid specifications for the coverage of the
# different sanctioning countries).
# Dose: export-ban coverage at end-2023 on the ALP map (as 113_robust_contdid.R), weighting "list" (share of the
# field's pre-war coalition imports in products that the group bans: the logic of the main measure, rule C1), for
# the sanctioner groups US, EU, UK, Other (Japan, South Korea, Taiwan) and Total (all four)
# (data/processed/sanction_lists/field_sanctioner_coverage.csv, process_sanctioner_coverage.py). Fields only: coverage
# by sanctioner exists only at field level.
# Comparison (low) group, coded as never-treated (dose 0), own choice flagged: coverage below 0.05 leaves 1-3 fields per
# sanctioner (1 for Total), so the groups are defined the same way for every sanctioner:
#   "bottom quartile"  the 9 least-covered fields of that sanctioner (main),
#   "lowest 3"         the 3 least-covered fields of that sanctioner.
# The "ATT" curve is ATT(d|d) - ATT(d_low|d_low) (ordinary parallel trends with the low group); ACRT(d) needs strong
# parallel trends. Outcome as 113: patents relative to the field's own 2015-21 mean, 2015-2024, official IPC,
# fractional. Curves: parametric, linear and quadratic in the dose (35 fields); multiplier bootstrap, 1,000 draws,
# uniform bands. Event studies: level and slope, linear, bottom-quartile reference.
# Output: empirics/03_main_robustness/tables/contdid_sanctioners_reference.csv, contdid_sanctioners_overall.csv,
#         contdid_sanctioners_curves.csv, contdid_sanctioners_es.csv
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(contdid))
set.seed(20261209)
PROC <- here("data", "processed")
BITERS <- 1000
YEARS <- 2015:2024
SANC <- c("US", "EU", "UK", "Other", "Total")

fpat <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% select(field, year, n = n_frac) %>%
  group_by(field) %>% mutate(n_pre = mean(n[year <= 2021]), y = n / n_pre) %>% ungroup()
dose <- read_csv(file.path(PROC, "sanction_lists", "field_sanctioner_coverage.csv"), show_col_types = FALSE) %>%
  filter(map == "alp", sample == "manuf", flow == "export", weighting == "list", date == "2023-12-31", sanctioner %in% SANC) %>%
  select(sanctioner, field, field_en, cov = coverage)

panel_for <- function(s, ref) {
  dd <- dose %>% filter(sanctioner == s) %>% arrange(cov)
  low_ids <- if (ref == "bottom quartile") head(dd$field, 9) else head(dd$field, 3)
  fpat %>% inner_join(dd %>% select(field, cov), by = "field") %>%
    mutate(id = field, low = field %in% low_ids, D = if_else(low, 0, cov), G = if_else(low, 0, 2022)) %>% as.data.frame()
}
REFS <- c("bottom quartile", "lowest 3")
grid <- crossing(sanctioner = SANC, ref = REFS)
names_of <- function(ids) paste(dose %>% filter(sanctioner == "EU", field %in% ids) %>% pull(field_en), collapse = "; ")
reference <- pmap_dfr(grid, function(sanctioner, ref) {
  x <- panel_for(sanctioner, ref) %>% distinct(id, cov, low)
  tibble(sanctioner, ref, in_low_group = sum(x$low), max_low_dose = max(x$cov[x$low]), min_treated_dose = min(x$cov[!x$low]),
         mean_dose = mean(x$cov), sd_dose = sd(x$cov), low_fields = names_of(x$id[x$low]))
})
write_csv(reference, file.path(TAB_DIR, "contdid_sanctioners_reference.csv"))
print(reference %>% select(-low_fields), width = Inf)

fit <- function(x, deg) cont_did(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", data = x,
                                 target_parameter = "level", aggregation = "dose", control_group = "nevertreated",
                                 degree = deg, num_knots = 0, biters = BITERS, cband = TRUE)
runs <- grid %>% crossing(spec = c("linear", "quadratic"))
res <- pmap(runs, function(sanctioner, ref, spec) fit(panel_for(sanctioner, ref), c(linear = 1, quadratic = 2)[[spec]]))

overall <- bind_cols(runs, map_dfr(res, ~ tibble(att = .x$overall_att, att_se = .x$overall_att_se,
                                                 acrt = .x$overall_acrt, acrt_se = .x$overall_acrt_se))) %>%
  left_join(reference %>% select(sanctioner, ref, sd_dose), by = c("sanctioner", "ref")) %>%
  mutate(acrt_per_sd = acrt * sd_dose, acrt_per_sd_se = acrt_se * sd_dose)
write_csv(overall, file.path(TAB_DIR, "contdid_sanctioners_overall.csv"))
print(overall %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

curves <- map2_dfr(seq_along(res), res, function(i, r) {
  bind_rows(tibble(param = "att", dose_value = r$dose, est = r$att.d, se = r$att.d_se, crit_uniform = r$att.d_crit.val),
            tibble(param = "acrt", dose_value = r$dose, est = r$acrt.d, se = r$acrt.d_se, crit_uniform = r$acrt.d_crit.val)) %>%
    bind_cols(runs[i, ])
})
write_csv(curves, file.path(TAB_DIR, "contdid_sanctioners_curves.csv"))

es_grid <- crossing(sanctioner = SANC, param = c("level", "slope"))
es <- pmap_dfr(es_grid, function(sanctioner, param) {
  r <- cont_did(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", data = panel_for(sanctioner, "bottom quartile"),
                target_parameter = param, aggregation = "eventstudy", control_group = "nevertreated", degree = 1, biters = BITERS)
  e <- r$event_study
  tibble(event_time = e$egt, year = 2022 + e$egt, est = e$att.egt, se = e$se.egt, crit = e$crit.val.egt, sanctioner, param)
})
write_csv(es, file.path(TAB_DIR, "contdid_sanctioners_es.csv"))
