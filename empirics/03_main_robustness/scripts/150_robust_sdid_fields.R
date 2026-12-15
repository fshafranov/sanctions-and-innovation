# 150_robust_sdid_fields.R: synthetic difference-in-differences for each Russian technology field, with the same field
# in other countries as donors (14 Dec 2026; user request: a synthetic control group per field from other countries'
# patents, instead of the least-covered Russian fields as comparison group).
# Panels as 123/125: Russia = official Rospatent field panel (domestic inventions by filing year, n_frac); other
# countries = resident applications at their national offices by filing year and WIPO field (Google Patents,
# process_country_field_panel.py); Ukraine = Ukrainian office register, domestic inventions by filing year and WIPO
# field, all holder types, n_frac (process_ua_panels.py), added 14 Dec 2026 on user request. Years 2015-2024 (2025 incomplete at the other offices); pre 2015-2021, post 2022-2024.
# Outcome: y_cft = n_cft / mean_{2015-21} n_cft (patents relative to the unit's own pre-war mean, as in contdid 113/139/149),
# so Russian and foreign series are on one scale despite the different sources.
# Donors, own choices flagged:
#   offices: CN, CZ, DE, ES, FR, GB, JP, KR, PL, TR, US (Google) and UA (own register). Dropped: RU (Google coverage
#            break), BR, IN, UA in Google (coverage breaks, flagged in country_year_totals.csv; UA enters from its register), IT (yearly totals swing from 7,354 in 2016 to under 250 from 2018: not a
#            usable series although the break rule does not flag it), BY, KZ, IR (not in the 2015-24 panel).
#   cells: a donor office-field enters only with at least 5 applications a year on average in 2015-21 (ratios of
#          smaller counts are noise).
#   pools: "same field"            the same field f in the donor offices (main);
#          "same field, no CN/TR"  as main without China and Turkey (main trade partners after 2022: spillovers);
#          "same field, no UA"     as main without Ukraine (the pool before 14 Dec; Ukraine is itself hit by the war from 2022);
#          "all fields"            every donor office x field (35 x up to 12 cells), any technology.
# Estimator: Arkhangelsky, Athey, Hirshberg, Imbens & Wager (2021), Algorithm 1 (empirics/common/sdid_functions.R, the
#   project's implementation, as in 08_analyze_synthetic_did.R). For Russian field f with donors i = 1..N0:
#   unit weights  w = argmin_{w0, w in simplex} sum_{t<=2021} (w0 + sum_i w_i y_it - y_RU,f,t)^2 + zeta^2 T0 |w|^2
#   time weights  l = argmin_{l0, l in simplex} sum_i (l0 + sum_t l_t y_it - mean_{t>=2022} y_it)^2
#   tau_f = [mean_post y_RU,f - sum_t l_t y_RU,f,t] - sum_i w_i [mean_post y_i - sum_t l_t y_it]
#   No covariates: the weights match the pre-war path of the outcome itself.
#   Also plain DiD (equal unit and time weights) for reference.
#   Inference per field: placebo (Algorithm 4): each donor in turn plays the treated unit; se = sd of placebo estimates.
# Second stage (dose response across fields): OLS of the per-field effect on ban coverage,
#   tau_f = a + b Cov_f / sd(Cov) + e_f,   HC1 standard errors, 35 fields;
#   Cov = Total supplier export-ban coverage in 2023Q1 (main dose, DOSE2), three maps; unweighted and weighted by the
#   field's pre-war Russian patents (2015-21 mean).
# Output: empirics/03_main_robustness/tables/sdid_fields.csv (tau per field, pool, method),
#         sdid_fields_paths.csv (Russia vs synthetic by year), sdid_fields_weights.csv (unit weights),
#         sdid_fields_dose.csv (second stage), sdid_fields_dose_es.csv (yearly second stage)
source(here::here("empirics", "common", "00_setup.R"))
source(here::here("empirics", "common", "sdid_functions.R"))
PROC <- here("data", "processed")
YEARS <- 2015:2024
T0 <- sum(YEARS <= 2021)
DONORS <- c("CN", "CZ", "DE", "ES", "FR", "GB", "JP", "KR", "PL", "TR", "US")
MIN_PRE <- 5

ru <- read_csv(file.path(PROC, "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(office = "RU", field, year, n = n_frac)
oth <- read_csv(file.path(PROC, "country_field_panel", "country_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, office %in% DONORS) %>% complete(office, field = 1:35, year = YEARS, fill = list(n = 0))
ua <- read_csv(file.path(PROC, "ua_panels", "ua_field_year.csv"), show_col_types = FALSE) %>%
  filter(obj_type == "invention", year %in% YEARS) %>% group_by(field, year) %>% summarise(n = sum(n_frac), .groups = "drop") %>%
  complete(field = 1:35, year = YEARS, fill = list(n = 0)) %>% mutate(office = "UA")
pan <- bind_rows(ru, oth, ua) %>% group_by(office, field) %>% mutate(pre = mean(n[year <= 2021]), y = n / pre) %>% ungroup()
keep <- pan %>% distinct(office, field, pre) %>% filter(office == "RU" | pre >= MIN_PRE)
cat("Donor cells dropped (pre-war mean <", MIN_PRE, "a year):",
    pan %>% distinct(office, field, pre) %>% filter(office != "RU", pre < MIN_PRE) %>% nrow(), "of", 35 * (length(DONORS) + 1), "\n")
pan <- pan %>% semi_join(keep, by = c("office", "field")) %>% mutate(unit = paste(office, field, sep = "_"))
stopifnot(!anyNA(pan$y), all(table(pan$unit) == length(YEARS)))

Ymat <- function(units) {
  m <- pan %>% filter(unit %in% units) %>% select(unit, year, y) %>% pivot_wider(names_from = year, values_from = y)
  m <- as.matrix(column_to_rownames(m, "unit"))[units, as.character(YEARS)]
  m
}
pool_units <- function(f, pool) {
  d <- pan %>% filter(office != "RU") %>% distinct(unit, office, field)
  d <- switch(pool, "same field" = filter(d, field == f), "same field, no CN/TR" = filter(d, field == f, !office %in% c("CN", "TR")),
              "same field, no UA" = filter(d, field == f, office != "UA"),
              "all fields" = d)
  d$unit
}
POOLS <- c("same field", "same field, no CN/TR", "same field, no UA", "all fields")

runs <- expand_grid(pool = POOLS, field = 1:35)
fits <- pmap(runs, function(pool, field) {
  Y <- Ymat(c(pool_units(field, pool), paste0("RU_", field)))
  s <- sdid_fit(Y, T0, "sdid"); d <- sdid_fit(Y, T0, "did")
  pl <- if (pool == "all fields") NA_real_ else sd(placebo(Y, T0, "sdid"))
  list(tau = tibble(pool, field, n_donors = nrow(Y) - 1, tau_sdid = s$tau, se_placebo = pl, tau_did = d$tau,
                    pre_rmse = s$pre_rmse, max_w = max(s$w), top_donor = names(which.max(s$w))),
       path = s$path %>% mutate(pool, field), w = tibble(pool, field, donor = names(s$w), w = s$w))
})
tau <- map_dfr(fits, "tau")
fnames <- read_csv(file.path(PROC, "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  distinct(field, field_en)
tau <- tau %>% left_join(fnames, by = "field") %>% relocate(field_en, .after = field)
write_csv(tau, file.path(TAB_DIR, "sdid_fields.csv"))
write_csv(map_dfr(fits, "path"), file.path(TAB_DIR, "sdid_fields_paths.csv"))
write_csv(map_dfr(fits, "w") %>% filter(w > 1e-4), file.path(TAB_DIR, "sdid_fields_weights.csv"))
print(tau %>% filter(pool == "same field") %>% mutate(across(where(is.double), ~ round(., 3))) %>%
        select(field, field_en, n_donors, tau_sdid, se_placebo, tau_did, pre_rmse, top_donor, max_w), n = Inf, width = Inf)

# ---- second stage: per-field effects on coverage -------------------------------------------------------------------
cov <- read_csv(file.path(PROC, "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "supplier", sanctioner == "Total") %>% select(map, field, cov = coverage)
stopifnot(nrow(cov) == 3 * 35)
w_pre <- pan %>% filter(office == "RU") %>% distinct(field, pre)
dose <- expand_grid(pool = POOLS, map = c("industry", "text", "alp"), weights = c("none", "pre-war patents")) %>%
  pmap_dfr(function(pool, map, weights) {
    d <- tau %>% filter(pool == !!pool) %>% inner_join(cov %>% filter(map == !!map), by = "field") %>%
      left_join(w_pre, by = "field") %>% mutate(z = cov / sd(cov), wt = if (weights == "none") 1 else pre)
    m <- lm(tau_sdid ~ z, data = d, weights = wt)
    V <- sandwich::vcovHC(m, type = "HC1")
    m0 <- lm(tau_sdid ~ 1, data = d, weights = wt)
    tibble(pool, map, weights, n = nrow(d), b = coef(m)[["z"]], se = sqrt(V["z", "z"]), p = 2 * pnorm(-abs(b / se)),
           mean_tau = coef(m0)[[1]], mean_tau_se = sqrt(sandwich::vcovHC(m0, type = "HC1")[1, 1]))
  })
write_csv(dose, file.path(TAB_DIR, "sdid_fields_dose.csv"))
print(dose %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)

# ---- yearly second stage (pre-trend check): gap_ft = Russia - synthetic (net of the time-weighted pre-war gap) ------
#   gap_ft = a_t + sum_t b_t 1{year = t} Cov_f / sd(Cov) + e_ft   (OLS, stacked over years, clustered by field)
#   b_t is the yearly gap slope in coverage; pre-trend: cluster Wald test of b_2015 = ... = b_2021 = 0.
paths <- map_dfr(fits, "path")
es_runs <- expand_grid(pool = POOLS, map = c("industry", "text", "alp"))
es_fit <- pmap(es_runs, function(pool, map) {
  d <- paths %>% filter(pool == !!pool) %>% inner_join(cov %>% filter(map == !!map), by = "field") %>% mutate(z = cov / sd(cov))
  feols(gap ~ 0 + i(year) + i(year, z), data = d, cluster = ~field)
})
dose_es <- map2_dfr(seq_len(nrow(es_runs)), es_fit, function(k, m) {
  ct <- coeftable(m); r <- grep(":z$", rownames(ct))
  pre <- grep(paste0("^year::(", paste(YEARS[YEARS <= 2021], collapse = "|"), "):z$"), names(coef(m)), value = TRUE)
  wp <- wald(m, keep = paste0("^(", paste(gsub("([:.])", "\\\\\\1", pre), collapse = "|"), ")$"), print = FALSE)$p
  tibble(es_runs[k, ], year = as.integer(str_extract(rownames(ct)[r], "\\d{4}")), b = ct[r, 1], se = ct[r, 2], pre_wald_p = wp)
})
write_csv(dose_es, file.path(TAB_DIR, "sdid_fields_dose_es.csv"))
print(dose_es %>% filter(pool == "same field") %>% mutate(across(where(is.double), ~ round(., 3))) %>%
        pivot_wider(names_from = map, values_from = c(b, se, pre_wald_p)), n = Inf, width = Inf)
