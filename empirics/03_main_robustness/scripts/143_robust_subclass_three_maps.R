# 143_robust_subclass_three_maps.R: the main design at the IPC subclass level on the three maps, and own vs rest-of-field
# exposure (SUB3, 11 Dec 2026; user request: subclass-level figures with the main method on three maps, then own vs rest
# of field).
# Panel: domestic invention patents with official IPC, fractional counts, subclass x filing year 2015-2025
# (ru_domestic_subclass_year_official.csv), ALL subclasses with at least one patent in 2015-21 and a coverage value on the
# map (user, 11 Dec 2026: no >= 10 patents/yr cut; scripts 27 and 34 used that cut, 278-280 subclasses). Coverage: subclass_ban_coverage_points.csv (process_subclass_coverage_points.py):
# 2023Q1 dose (main, mean over the days of 2023Q1 of the version in force) and end-2023 (variant); current EU list
# (Annex II from 2022 and Annex VII Part B not included; open decision).
# (A) Main design, coverage z-scored across the sample's subclasses (per SD), SEs clustered by subclass (own coverage
#     varies by subclass; field-clustered SE reported alongside):
#   E[P_st] = exp(alpha_s + gamma_t + beta Ban_s post_t)                          (pooled, post = 2022 on)
#   E[P_st] = exp(alpha_s + gamma_t + sum_{k != 2021} beta_k Ban_s 1[t = k])      (event study, base 2021)
# (B) Own vs rest of field, both in units of 10 pp of coverage (as script 34):
#   Rest_s = sum_{j in field(s), j != s} cov_j W_j / sum_{j in field(s), j != s} W_j   (all subclasses of the field on
#   the map, W = 2019-21 Western imports mapped to j), so that own + rest is a decomposition of the field's coverage;
#   E[P_st] = exp(alpha_s + gamma_t + beta_own Own_s post_t + beta_rest Rest_s post_t)   and its event study.
#   SEs clustered by WIPO field (Rest varies almost only between fields; subclass-clustered SE reported alongside).
# Pre-trend: clustered Wald test that the leads 2015-2020 are zero (same clustering as the model). No bootstrap (user,
# 11 Dec 2026: with ~600 subclass clusters the analytic test is reliable; the earlier pairs bootstrap also crashed R on
# the full sample). With 33 field clusters in (B) the Wald test may over-reject somewhat.
# Output: empirics/03_main_robustness/tables/subclass_three_maps.csv, subclass_three_maps_es.csv,
#         subclass_own_rest.csv, subclass_own_rest_es.csv, subclass_own_rest_corr.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")
POINTS <- c("2023Q1", "end2023")

pat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(subclass, year = YEARS, fill = list(n_frac = 0, n_first = 0))
keep <- pat %>% filter(year <= 2021) %>% group_by(subclass) %>% summarise(avg = mean(n_frac)) %>% filter(avg > 0) %>% pull(subclass)
pts <- read_csv(here("data", "processed", "subclass_ban_coverage", "subclass_ban_coverage_points.csv"), show_col_types = FALSE) %>%
  filter(point %in% POINTS, !is.na(field), !is.na(coverage))
# rest of field: import-weighted coverage of the field's other subclasses (all subclasses on the map, not only the sample)
pts <- pts %>% group_by(map, point, field) %>%
  mutate(rest = (sum(coverage * west_pre) - coverage * west_pre) / (sum(west_pre) - west_pre)) %>% ungroup()

panel <- function(mp, pt) {
  cv <- pts %>% filter(map == mp, point == pt, subclass %in% keep) %>%
    mutate(ban = as.numeric(scale(coverage)), own = 10 * coverage, rof = 10 * rest)
  pat %>% filter(subclass %in% cv$subclass) %>% inner_join(cv %>% select(subclass, field, coverage, ban, own, rof), by = "subclass") %>%
    transmute(subclass, field, year, y = n_frac, post = as.integer(year >= 2022), coverage, ban, own, rof)
}

lead_re <- function(v) paste0("^year::(201[5-9]|2020):", v, "$")
tidy_es <- function(m, vars) map_dfr(vars, function(v) {
  k <- grep(paste0(":", v, "$"), names(coef(m)))
  tibble(term = v, year = as.integer(str_extract(names(coef(m))[k], "\\d{4}")), beta = coef(m)[k], se = se(m)[k]) %>%
    bind_rows(tibble(term = v, year = 2021L, beta = 0, se = 0))
})

res <- list(); es <- list(); orr <- list(); ores <- list(); oes <- list()
for (mp in MAPS) for (pt in POINTS) {
  d <- panel(mp, pt)
  info <- tibble(map = mp, point = pt, n_subclasses = n_distinct(d$subclass), n_fields = n_distinct(d$field),
                 mean_cov = mean(distinct(d, subclass, coverage)$coverage), sd_cov = sd(distinct(d, subclass, coverage)$coverage))
  # (A) main design
  m <- fepois(y ~ ban:post | subclass + year, data = d, cluster = ~subclass)
  fe <- y ~ i(year, ban, ref = 2021) | subclass + year
  me <- fepois(fe, data = d, cluster = ~subclass)
  res[[length(res) + 1]] <- bind_cols(info, tibble(
    beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]], se_field = se(m, cluster = ~field)[[1]],
    pre_wald_p = wald(me, keep = lead_re("ban"), print = FALSE)$p))
  es[[length(es) + 1]] <- tidy_es(me, "ban") %>% mutate(map = mp, point = pt)
  # (B) own vs rest of field
  d2 <- d %>% filter(!is.na(rof))   # a subclass alone in its field on the map has no rest
  orr[[length(orr) + 1]] <- tibble(map = mp, point = pt, n = n_distinct(d2$subclass),
                                   corr_own_rest = with(distinct(d2, subclass, own, rof), cor(own, rof)),
                                   sd_own = sd(distinct(d2, subclass, own)$own), sd_rest = sd(distinct(d2, subclass, rof)$rof))
  m0 <- fepois(y ~ own:post | subclass + year, data = d2, cluster = ~field)
  m1 <- fepois(y ~ own:post + rof:post | subclass + year, data = d2, cluster = ~field)
  stopifnot(grepl("own", names(coef(m1))[1]), grepl("rof", names(coef(m1))[2]))
  f2 <- y ~ i(year, own, ref = 2021) + i(year, rof, ref = 2021) | subclass + year
  m2 <- fepois(f2, data = d2, cluster = ~field)
  ores[[length(ores) + 1]] <- tibble(
    map = mp, point = pt, n_subclasses = n_distinct(d2$subclass),
    model = c("own alone", "own + rest", "own + rest"), term = c("own", "own", "rest"),
    beta = c(coef(m0)[[1]], coef(m1)[[1]], coef(m1)[[2]]),
    se = c(se(m0)[[1]], se(m1)[[1]], se(m1)[[2]]),
    p = c(pvalue(m0)[[1]], pvalue(m1)[[1]], pvalue(m1)[[2]]),
    se_subclass = c(se(m0, cluster = ~subclass)[[1]], se(m1, cluster = ~subclass)[[1]], se(m1, cluster = ~subclass)[[2]]),
    pre_wald_p = c(NA, wald(m2, keep = lead_re("own"), print = FALSE)$p, wald(m2, keep = lead_re("rof"), print = FALSE)$p),
    n_fields = n_distinct(d2$field))
  oes[[length(oes) + 1]] <- tidy_es(m2, c("own", "rof")) %>% mutate(term = recode(term, rof = "rest"), map = mp, point = pt)
  cat(mp, pt, "done\n")
}
res <- bind_rows(res); es <- bind_rows(es); ores <- bind_rows(ores); oes <- bind_rows(oes); orr <- bind_rows(orr)
write_csv(res, file.path(TAB_DIR, "subclass_three_maps.csv"))
write_csv(es, file.path(TAB_DIR, "subclass_three_maps_es.csv"))
write_csv(ores, file.path(TAB_DIR, "subclass_own_rest.csv"))
write_csv(oes, file.path(TAB_DIR, "subclass_own_rest_es.csv"))
write_csv(orr, file.path(TAB_DIR, "subclass_own_rest_corr.csv"))
cat("\n(A) Main design at subclass level, per SD of subclass coverage:\n")
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
cat("\n(B) Own vs rest of field, per 10 pp:\n")
print(ores %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
print(orr %>% mutate(across(where(is.double), ~ round(., 3))), width = Inf)
