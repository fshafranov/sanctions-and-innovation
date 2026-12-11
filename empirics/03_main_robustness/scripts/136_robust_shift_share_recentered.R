# 136_robust_shift_share_recentered.R: main design with recentered ban coverage (SS1, 9 Dec 2026; user request:
# Borusyak-Hull recentering of the shift-share coverage measure on the three maps, at field and subclass level).
# Coverage cov_u, expected coverage E[cov_u] under shuffles of the EU ban decisions within HS chapters (hs2, main) or
# headings (hs4), and 500 shuffled coverages per unit: process_expected_coverage.py. All coverages are divided by the SD
# of actual coverage across the units of the sample (own choice, flagged), so every coefficient is per SD of coverage
# and comparable with the main result (-0.096 on the industry map).
#
#   raw         E[P_ut] = exp(alpha_u + gamma_t + beta (cov_u / sd) post_t)
#   recentered  E[P_ut] = exp(alpha_u + gamma_t + beta ((cov_u - E[cov_u]) / sd) post_t)
#   control     E[P_ut] = exp(alpha_u + gamma_t + beta (cov_u / sd) post_t + kappa (E[cov_u] / sd) post_t)
# Fields (35): field + year FE, SEs clustered by field. Subclasses (mean >= 10 patents a year 2015-21, as script 25):
# subclass + year FE, and subclass + field x year FE (comparisons within WIPO fields), SEs clustered by subclass (as
# script 25) and by field (subclasses of a field share products). PPML, domestic invention patents with official IPC,
# fractional counts (n_frac), 2015-2025, post = 2022 on.
# Randomisation inference (hs2 strata): the recentered coefficient re-estimated with each of the 500 shuffled
# coverages, recentered the same way; p = share of |beta_r| >= |beta|.
# Event studies (hs2): beta_s for s != 2021, Wald test of the leads 2015-2020 (clustered as above).
# Identifying variation: share of sum_u mu_u x_u^2 from the least-covered quartile of each map (actual coverage),
# x_u = treatment net of its mean, mu_u = mean patents 2019-21 (PPML) or 1 (equal weights).
# Output: empirics/03_main_robustness/tables/shift_share_recentered.csv, shift_share_recentered_es.csv,
#         shift_share_variation.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")

ec <- read_csv(here("data", "processed", "expected_coverage", "expected_coverage.csv"), col_types = cols(unit = "c"))
draws <- arrow::read_parquet(here("data", "processed", "expected_coverage", "coverage_draws.parquet")) %>%
  filter(strata == "hs2")

fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(unit = as.character(field), field, year, y = n_frac)
spat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(subclass, year = YEARS, fill = list(n_frac = 0, n_first = 0))
keep <- spat %>% filter(year <= 2021) %>% group_by(subclass) %>% summarise(avg = mean(n_frac)) %>% filter(avg >= 10) %>% pull(subclass)
sfield <- read_csv(here("data", "processed", "subclass_ban_coverage", "subclass_ban_coverage_points.csv"), show_col_types = FALSE) %>%
  filter(point == "end2023") %>% distinct(map, subclass, field)
spat <- spat %>% filter(subclass %in% keep) %>% transmute(unit = subclass, year, y = n_frac)

panel <- function(level, mp, s) {
  x <- ec %>% filter(level == !!level, map == mp, strata == s)
  base <- if (level == "field") fpan else spat %>% inner_join(sfield %>% filter(map == mp) %>% select(unit = subclass, field), by = "unit")
  base <- base %>% filter(!is.na(field)) %>% inner_join(x %>% select(unit, coverage, expected), by = "unit")
  sdv <- sd(distinct(base, unit, coverage)$coverage)
  base %>% mutate(post = as.integer(year >= 2022), z = coverage / sdv, e = expected / sdv, zt = z - e, sdv = sdv)
}
SPECS <- list(
  field = list(list(fe = "field + year FE", fml = "unit + year", cl = c("field"))),
  subclass = list(list(fe = "subclass + year FE", fml = "unit + year", cl = c("subclass", "field")),
                  list(fe = "subclass + field x year FE", fml = "unit + field^year", cl = c("subclass", "field"))))
clus <- function(cl) if (cl == "field") ~field else ~unit

res <- list(); es <- list(); vari <- list()
for (level in c("field", "subclass")) for (mp in MAPS) for (s in c("hs2", "hs4")) {
  d <- panel(level, mp, s)
  dr <- if (s == "hs2") draws %>% filter(level == !!level, map == mp, unit %in% d$unit) else NULL
  for (sp in SPECS[[level]]) {
    for (cl in sp$cl) {
      fit <- function(rhs) fepois(as.formula(paste("y ~", rhs, "|", sp$fml)), data = d, cluster = clus(cl))
      m0 <- fit("z:post"); m1 <- fit("zt:post"); m2 <- fit("z:post + e:post")
      p_ri <- NA_real_
      if (!is.null(dr) && cl == sp$cl[1]) {
        u <- distinct(d, unit, expected, sdv)
        perm <- dr %>% inner_join(u, by = "unit") %>% mutate(zr = (coverage - expected) / sdv) %>% select(draw, unit, zr)
        dd <- d %>% select(unit, field, year, y, post)
        br <- map_dbl(split(perm, perm$draw), function(pp) {
          coef(fepois(as.formula(paste("y ~ zr:post |", sp$fml)), data = inner_join(dd, pp, by = "unit")))[[1]]
        })
        p_ri <- mean(abs(br) >= abs(coef(m1)[[1]]))
      }
      res[[length(res) + 1]] <- tibble(
        level, map = mp, strata = s, fe = sp$fe, cluster = cl, units = n_distinct(d$unit),
        sd_cov = d$sdv[1], sd_recentered = sd(distinct(d, unit, zt)$zt) * d$sdv[1],
        beta_raw = coef(m0)[[1]], se_raw = se(m0)[[1]], p_raw = pvalue(m0)[[1]],
        beta_rec = coef(m1)[[1]], se_rec = se(m1)[[1]], p_rec = pvalue(m1)[[1]], p_ri_rec = p_ri,
        beta_ctrl = coef(m2)[["z:post"]], se_ctrl = se(m2)[["z:post"]], p_ctrl = pvalue(m2)[["z:post"]],
        kappa_expected = coef(m2)[["post:e"]] %||% coef(m2)[[2]])
      if (s == "hs2" && cl == sp$cl[1]) {
        for (tr in c("raw", "recentered")) {
          v <- if (tr == "raw") "z" else "zt"
          me <- fepois(as.formula(paste0("y ~ i(year, ", v, ", ref = 2021) |", sp$fml)), data = d, cluster = clus(cl))
          es[[length(es) + 1]] <- broom::tidy(me) %>%
            transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
            bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>%
            mutate(level, map = mp, fe = sp$fe, treatment = tr,
                   pre_wald_p = wald(me, keep = "^year::(201[5-9]|2020):", print = FALSE)$p,
                   pooled = if (tr == "raw") coef(m0)[[1]] else coef(m1)[[1]],
                   pooled_se = if (tr == "raw") se(m0)[[1]] else se(m1)[[1]])
        }
      }
    }
  }
  if (level == "field") {
    u <- d %>% group_by(unit) %>% summarise(z = first(z), zt = first(zt), cov = first(coverage),
                                            mu = mean(y[year %in% 2019:2021]), .groups = "drop") %>%
      mutate(q1 = cov <= quantile(cov, 0.25))
    for (tr in c("raw", "recentered")) {
      x <- if (tr == "raw") u$z else u$zt
      for (wt in c("PPML (pre-war counts)", "equal")) {
        mu <- if (wt == "equal") 1 else u$mu
        xm <- x - sum(mu * x) / sum(mu * rep(1, length(x)))
        vari[[length(vari) + 1]] <- tibble(map = mp, strata = s, treatment = tr, weights = wt,
                                           q1_share = sum((mu * xm^2)[u$q1]) / sum(mu * xm^2))
      }
    }
  }
}
res <- bind_rows(res); es <- bind_rows(es); vari <- bind_rows(vari)
write_csv(res, file.path(TAB_DIR, "shift_share_recentered.csv"))
write_csv(es, file.path(TAB_DIR, "shift_share_recentered_es.csv"))
write_csv(vari, file.path(TAB_DIR, "shift_share_variation.csv"))
print(res %>% select(level, map, strata, fe, cluster, units, beta_raw, se_raw, beta_rec, se_rec, p_rec, p_ri_rec, beta_ctrl, se_ctrl),
      n = Inf, width = Inf)
print(es %>% distinct(level, map, fe, treatment, pooled, pooled_se, pre_wald_p), n = Inf)
print(vari %>% pivot_wider(names_from = treatment, values_from = q1_share), n = Inf)
