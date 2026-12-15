# 156_robust_subclass_total_no_health.R: the main design at IPC subclass level with the main dose, on all subclasses and
# without the health subclasses (14 Dec 2026; user request: after the field-level result vanished without fields 13-16,
# check the subclass level).
# Panel as 143: domestic invention patents with official IPC, fractional counts, subclass x filing year 2015-2025, all
# subclasses with at least one patent in 2015-21 and a coverage value on the map.
# Dose: Total supplier export-ban coverage in 2023Q1 by subclass (rule V9, subclass_sanctioner_coverage_2023q1.csv; the
# field-level main dose DOSE2 computed on the subclass maps), z-scored within each sample and map (per SD).
# Samples: all subclasses; without health = subclasses whose WIPO field is 13-16 (medical technology, organic fine
# chemistry, biotechnology, pharmaceuticals) dropped.
#   E[P_st] = exp(alpha_s + gamma_t + beta Ban_s post_t)                          (pooled, post = 2022 on)
#   E[P_st] = exp(alpha_s + gamma_t + sum_{k != 2021} beta_k Ban_s 1[t = k])      (event study, base 2021)
# SEs clustered by subclass (field-clustered SE alongside); pre-trend: clustered Wald test of the leads 2015-2020 (no
# bootstrap, as 143: ~600 clusters).
# Also within-field version: E[P_st] = exp(alpha_s + gamma_{field(s),t} + beta Ban_s post_t), field x year FE, so only
#   differences between subclasses of the same field identify beta (the health-vs-rest contrast cannot drive it).
# Output: empirics/03_main_robustness/tables/subclass_total_no_health.csv, subclass_total_no_health_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")
HEALTH <- 13:16

pat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(subclass, year = YEARS, fill = list(n_frac = 0, n_first = 0))
keep <- pat %>% filter(year <= 2021) %>% group_by(subclass) %>% summarise(avg = mean(n_frac)) %>% filter(avg > 0) %>% pull(subclass)
cov <- read_csv(here("data", "processed", "sanction_lists", "subclass_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sanctioner == "Total", !is.na(field), subclass %in% keep)
SAMPLES <- list("all subclasses" = function(d) d, "without health (fields 13-16)" = function(d) filter(d, !field %in% HEALTH))
lead_re <- "^year::(201[5-9]|2020):ban$"

res <- list(); es <- list()
for (smp in names(SAMPLES)) for (mp in MAPS) {
  cv <- cov %>% filter(map == mp) %>% SAMPLES[[smp]]() %>% mutate(ban = as.numeric(scale(coverage)))
  d <- pat %>% inner_join(cv %>% select(subclass, field, coverage, ban), by = "subclass") %>%
    transmute(subclass, field, year, y = n_frac, post = as.integer(year >= 2022), ban)
  m <- fepois(y ~ ban:post | subclass + year, data = d, cluster = ~subclass)
  mw <- fepois(y ~ ban:post | subclass + field^year, data = d, cluster = ~subclass)
  me <- fepois(y ~ i(year, ban, ref = 2021) | subclass + year, data = d, cluster = ~subclass)
  res[[length(res) + 1]] <- tibble(sample = smp, map = mp, n_subclasses = n_distinct(d$subclass), n_fields = n_distinct(d$field),
    mean_cov = mean(cv$coverage), sd_cov = sd(cv$coverage),
    beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]], se_field = se(m, cluster = ~field)[[1]],
    pre_wald_p = wald(me, keep = lead_re, print = FALSE)$p,
    beta_within_field = coef(mw)[[1]], se_within_field = se(mw)[[1]], p_within_field = pvalue(mw)[[1]])
  k <- grep(":ban$", names(coef(me)))
  es[[length(es) + 1]] <- tibble(sample = smp, map = mp, year = as.integer(str_extract(names(coef(me))[k], "\\d{4}")),
                                 beta = coef(me)[k], se = se(me)[k]) %>% bind_rows(tibble(sample = smp, map = mp, year = 2021L, beta = 0, se = 0))
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "subclass_total_no_health.csv"))
write_csv(es, file.path(TAB_DIR, "subclass_total_no_health_es.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
