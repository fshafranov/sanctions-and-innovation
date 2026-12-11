# 141_robust_sanctioners_main.R: the main field design with ban coverage by sanctioner on the three maps (SC2, 9 Dec
# 2026; user request: the coverage of the different sanctioning countries in the main specification, three maps).
# Coverage: export bans at end-2023, weighting "list" (share of the field's 2019-21 coalition imports, HS 28-97, in
# products the group bans; the logic of the main measure, rule C1), for US, EU, UK, Other (Japan, South Korea,
# Taiwan) and Total (all four) (field_sanctioner_coverage.csv, process_sanctioner_coverage.py). The EU row uses our
# current EU parse, so it is close to but not identical with the main coverage file.
# Design as script 25 (pre-registered): PPML, domestic invention patents with official IPC, fractional counts, field
# and year FE, 2015-2025, SEs clustered by field, coverage z-scored across the 35 fields (per SD):
#   E[P_ft] = exp(alpha_f + gamma_t + beta Ban^G_f post_t)                         (pooled, post = 2022 on)
#   E[P_ft] = exp(alpha_f + gamma_t + sum_{s != 2021} beta_s Ban^G_f 1[t = s])      (event study, base 2021)
# Pre-trend: joint test that the leads 2015-2020 are zero, by pairs cluster bootstrap-t (499 draws, as script 54: with
# 35 clusters the plain clustered Wald test over-rejects) and by the plain Wald test. Also all five sanctioners' coverages in
# one regression (horse race), knowing that they correlate at 0.8-0.95.
# Output: empirics/03_main_robustness/tables/sanctioners_main.csv, sanctioners_main_es.csv, sanctioners_main_joint.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")
SANC <- c("US", "EU", "UK", "Other", "Total")

fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(field, year, y = n_frac, post = as.integer(year >= 2022))
cov <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "list", date == "2023-12-31", sanctioner %in% SANC) %>%
  group_by(map, sanctioner) %>% mutate(ban = as.numeric(scale(coverage))) %>% ungroup()

set.seed(20261209)
B <- 499
boot_pre <- function(d) {   # resample fields, Wald of (b* - b) with the bootstrap-sample vcov; p = share >= observed
  f <- y ~ i(year, ban, ref = 2021) | field + year
  e <- fepois(f, data = d, cluster = ~field)
  k <- grep("^year::(201[5-9]|2020):ban$", names(coef(e))); b <- coef(e)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k)
  dl <- split(d, d$field); ul <- names(dl)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[s[i]]] %>% mutate(field = i)))
    tryCatch({
      mb <- fepois(f, data = dd, cluster = ~field); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(err) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}

res <- list(); es <- list(); joint <- list()
for (mp in MAPS) {
  for (s in SANC) {
    d <- fpan %>% inner_join(cov %>% filter(map == mp, sanctioner == s) %>% select(field, ban, coverage), by = "field")
    m <- fepois(y ~ ban:post | field + year, data = d, cluster = ~field)
    me <- fepois(y ~ i(year, ban, ref = 2021) | field + year, data = d, cluster = ~field)
    pre_p <- wald(me, keep = "^year::(201[5-9]|2020):ban$", print = FALSE)$p
    res[[length(res) + 1]] <- tibble(map = mp, sanctioner = s, beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                     pre_wald_p = pre_p, pre_boot_p = boot_pre(d), mean_cov = mean(distinct(d, field, coverage)$coverage),
                                     sd_cov = sd(distinct(d, field, coverage)$coverage), n = nobs(m))
    es[[length(es) + 1]] <- broom::tidy(me) %>%
      transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
      bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(map = mp, sanctioner = s)
  }
  w <- cov %>% filter(map == mp) %>% select(field, sanctioner, ban) %>% pivot_wider(names_from = sanctioner, values_from = ban)
  d <- fpan %>% inner_join(w, by = "field")
  mj <- fepois(y ~ US:post + EU:post + UK:post + Other:post | field + year, data = d, cluster = ~field)
  joint[[length(joint) + 1]] <- broom::tidy(mj) %>% transmute(map = mp, term = str_remove(term, ":post|post:"),
                                                              beta = estimate, se = std.error, p = p.value)
}
res <- bind_rows(res); es <- bind_rows(es); joint <- bind_rows(joint)
write_csv(res, file.path(TAB_DIR, "sanctioners_main.csv"))
write_csv(es, file.path(TAB_DIR, "sanctioners_main_es.csv"))
write_csv(joint, file.path(TAB_DIR, "sanctioners_main_joint.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
print(joint %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf)
print(cov %>% filter(sanctioner %in% SANC) %>% select(map, field, sanctioner, coverage) %>%
        pivot_wider(names_from = sanctioner, values_from = coverage) %>% group_by(map) %>%
        summarise(across(c(US, UK, Other, Total), ~ cor(.x, EU))), width = Inf)
