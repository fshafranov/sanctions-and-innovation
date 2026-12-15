# 149_robust_contdid_overall_total_q1.R: one-number summaries of the continuous-treatment DiD (Callaway, Goodman-Bacon
# and Sant'Anna; R package contdid) with the main dose (14 Dec 2026; user request: "the one number", then "save the
# results").
# Dose: Total supplier export-ban coverage in 2023Q1 (DOSE2; field_sanctioner_coverage_2023q1.csv, sample manuf, flow
# export, weighting supplier), with EU and US for comparison; three maps (industry, product-name, ALP). Fields only.
# Comparison (low) group coded as never-treated (dose 0), as 139: "bottom quartile" = the 9 least-covered fields of the
# group and map (main), "lowest 3" = the 3 least-covered.
# Overall parameters, weights = dose distribution among the 26 treated fields, each field 1/26 (no sampling weights):
#   ATT^o  = E[ATT(D|D) | D > 0] = E[dY | D > 0] - E[dY | D = 0]   (binary DiD of all treated vs the low group;
#            post years 2022-2024 weighted equally, each vs 2021; standard parallel trends)
#   ACRT^o = E[ACRT(D|D) | D > 0] = mean over treated fields of the fitted slope at their own dose (strong parallel trends)
# Outcome as 113/139: patents relative to the field's own 2015-21 mean (linear), 2015-2024, official IPC, fractional.
# ACRT from the parametric curve, polynomial degree 1 and 2, no interior knots; multiplier bootstrap, 1,000 draws.
# Output: empirics/03_main_robustness/tables/contdid_overall_total_q1.csv
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(contdid))
set.seed(20261214)
PROC <- here("data", "processed")
YEARS <- 2015:2024

fpat <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% select(field, year, n = n_frac) %>%
  group_by(field) %>% mutate(n_pre = mean(n[year <= 2021]), y = n / n_pre) %>% ungroup()
dose <- read_csv(file.path(PROC, "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "supplier", sanctioner %in% c("Total", "EU", "US")) %>%
  select(map, sanctioner, field, cov = coverage)
stopifnot(nrow(dose) == 3 * 3 * 35)

grid <- expand_grid(map = c("industry", "text", "alp"), sanctioner = c("Total", "EU", "US"),
                    ref = c("bottom quartile", "lowest 3"), degree = 1:2)
res <- pmap_dfr(grid, function(map, sanctioner, ref, degree) {
  dd <- dose %>% filter(map == !!map, sanctioner == !!sanctioner) %>% arrange(cov)
  low <- head(dd$field, if (ref == "bottom quartile") 9 else 3)
  x <- fpat %>% inner_join(dd %>% select(field, cov), by = "field") %>%
    mutate(id = field, D = if_else(field %in% low, 0, cov), G = if_else(field %in% low, 0, 2022)) %>% as.data.frame()
  r <- cont_did(yname = "y", tname = "year", idname = "id", dname = "D", gname = "G", data = x, target_parameter = "level",
                aggregation = "dose", control_group = "nevertreated", degree = degree, num_knots = 0, biters = 1000,
                cband = TRUE)
  tibble(map, sanctioner, ref, degree, n_low = length(low), max_low_dose = max(dd$cov[dd$field %in% low]),
         att = r$overall_att, att_se = r$overall_att_se, acrt = r$overall_acrt, acrt_se = r$overall_acrt_se,
         sd_dose = sd(dd$cov), acrt_per_sd = acrt * sd_dose, acrt_per_sd_se = acrt_se * sd_dose)
})
write_csv(res, file.path(TAB_DIR, "contdid_overall_total_q1.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
