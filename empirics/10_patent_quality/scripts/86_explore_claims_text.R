# 86_explore_claims_text.R: preliminary check of claims and text measures of Russian domestic invention patents
# (FT2, 28 Nov 2026; user request: preliminary check with the full texts downloaded so far, all 35 WIPO fields and
# Russia's ban coverage as in the main design; no health split). No bootstrap.
# 1. Yearly means of each measure (all domestic patents with a full text).
# 2. Patent x field OLS (weights 1 / number of the patent's fields): measure on ban coverage x year, field FE and
#    holder type x year FE (composition across universities, institutes, firms, individuals), base 2021; pooled
#    post = 2022+; SEs clustered by field; pre-test = clustered Wald on the leads. Coverage: EU ban at end-2023,
#    z-scored, industry map and product-name map.
#    Samples: "all grants" (filings 2018-2025, as the main results; 2024-25 cohorts hold the grants so far only, a common
#    truncation absorbed by the year FE: grant lags are unrelated to ban coverage, corr 0.02-0.07 in the 2018-21 cohorts;
#    28 Nov 2026, user request to match the main window, first run stopped at 2023) and "granted within one year"
#    (constant grant lag, filings 2018-2024; 2025 filings cannot yet have a full one-year window).
# Input : data/processed/claims_text/ru_claims_text_field.csv (process_claims_text.py)
# Output: empirics/10_patent_quality/tables/claims_text_year_means.csv, claims_text_es.csv, claims_text_pooled.csv (figure: 87)
source(here::here("empirics", "common", "00_setup.R"))
d <- read_csv(here("data", "processed", "claims_text", "ru_claims_text_field.csv"), show_col_types = FALSE)
M <- c("n_claims", "n_indep", "first_claim_words", "method", "use", "abstract_words", "description_words", "n_drawings")
fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(field, map, coverage)
stopifnot(nrow(fcov) == 70)

# 1. yearly means (patent level: one weight per patent overall)
d %>% group_by(app_year) %>% summarise(patents = sum(w), across(all_of(M), ~ weighted.mean(.x, w, na.rm = TRUE)),
                                       fast_share = sum(w * (grant_lag <= 1), na.rm = TRUE) / sum(w)) %>%
  write_csv(file.path(TAB_DIR, "claims_text_year_means.csv")) %>% print(width = Inf)

# 2. event studies
S <- list("all grants" = d %>% filter(between(app_year, 2018, 2025)),
          "granted within one year" = d %>% filter(between(app_year, 2018, 2024), grant_lag <= 1))
es <- list(); pooled <- list()
for (s in names(S)) for (mp_ in c("industry", "text")) {
  x <- S[[s]] %>% inner_join(fcov %>% filter(map == mp_) %>% mutate(ban = as.numeric(scale(coverage))), by = "field") %>%
    mutate(post = as.integer(app_year >= 2022))
  stopifnot(n_distinct(x$field) == 35)
  for (m in M) {
    me <- feols(as.formula(paste(m, "~ i(app_year, ban, ref = 2021) | field + holder_type^app_year")), x, weights = ~w, cluster = ~field)
    mp <- feols(as.formula(paste(m, "~ ban:post | field + holder_type^app_year")), x, weights = ~w, cluster = ~field)
    mean21 <- with(x %>% filter(app_year == 2021), weighted.mean(get(m), w, na.rm = TRUE))
    pooled[[length(pooled) + 1]] <- tibble(sample = s, map = mp_, measure = m, beta = coef(mp)[["ban:post"]],
      se = se(mp)[["ban:post"]], p = pvalue(mp)[["ban:post"]], mean_2021 = mean21, pct_of_mean = 100 * beta / mean21,
      pre_wald_p = wald(me, keep = "app_year::(2018|2019|2020)", print = FALSE)$p, nobs = nobs(mp))
    es[[length(es) + 1]] <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>%
      bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(sample = s, map = mp_, measure = m)
  }
}
pooled <- bind_rows(pooled); es <- bind_rows(es)
stopifnot(nrow(pooled) == 2 * 2 * length(M))
write_csv(pooled, file.path(TAB_DIR, "claims_text_pooled.csv")); write_csv(es, file.path(TAB_DIR, "claims_text_es.csv"))
print(pooled %>% mutate(across(where(is.double), ~ signif(., 3))), n = Inf, width = Inf)
