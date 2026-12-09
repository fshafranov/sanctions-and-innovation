# 133_analyze_ministry_es.R: the ministry test (MT1, 9 Dec 2026). Do state bodies supervised by the federal Ministry
# of Health patent more after 2022 than comparable state bodies under other supervisors?
# Panel: 132_explore_ministry_holders.py (holder key x filing year, 2015-2024 used, keys active 2015-21, zeros kept).
#
# Event study (PPML), for holders i in the two groups of a comparison, years t = 2015..2024:
#   E[P_it] = exp( alpha_i + gamma_t + sum_{k != 2021} beta_k * T_i * 1{t = k} )
# Pooled difference-in-differences:
#   E[P_it] = exp( alpha_i + gamma_t + beta * T_i * Post_t ),   Post_t = 1{t >= 2022}
# P_it = patents filed in year t with i as first holder (outcomes: all patents, the health-field part, the rest);
# alpha_i holder fixed effects, gamma_t year fixed effects, T_i = 1 for the first group of the comparison.
# exp(beta) - 1 is the proportional difference in post-2021 growth. Holders with only zeros in a sample drop out.
# Comparisons: moh vs med_other (medical bodies under other supervisors), moh vs other (other state universities
# and institutes), med_other vs other. SEs clustered by holder.
# Pre-test (2015-2020 = 0): clustered Wald (hundreds of holder clusters; no bootstrap, user 9 Dec: too slow for now).
# No ban coverage here, so no product-to-field maps.
# Output: empirics/08_what_grew_and_why/tables/ministry_es.csv (comparison, outcome, year, estimate, se, conf.low, conf.high)
#         empirics/08_what_grew_and_why/tables/ministry_did.csv (comparison, outcome, beta, se, p, pct, holders_t,
#         holders_c, pre_wald_p)
source(here::here("empirics", "common", "00_setup.R"))
d0 <- read_csv(file.path(TAB_DIR, "ministry_holder_year.csv"), show_col_types = FALSE) %>% filter(between(year, 2015, 2024))
CMP <- list(moh_vs_med_other = c("moh", "med_other"), moh_vs_other = c("moh", "other"),
            med_other_vs_other = c("med_other", "other"))
OUT <- c("patents", "health", "nonhealth")
PRE <- "201[5-9]|2020"

es <- list(); dd <- list()
for (cn in names(CMP)) for (y in OUT) {
  d <- d0 %>% filter(group %in% CMP[[cn]]) %>% mutate(tr = as.numeric(group == CMP[[cn]][1]), post = as.numeric(year >= 2022))
  d$y <- d[[y]]
  f <- y ~ i(year, tr, ref = 2021) | key + year
  m <- fepois(f, data = d, cluster = ~key)
  pm <- fepois(y ~ tr:post | key + year, data = d, cluster = ~key)
  used <- d %>% group_by(key) %>% filter(sum(y) > 0) %>% ungroup()
  es[[paste(cn, y)]] <- broom::tidy(m, conf.int = TRUE) %>%
    transmute(comparison = cn, outcome = y, year = as.integer(str_extract(term, "\\d{4}")), estimate, se = std.error, conf.low, conf.high)
  dd[[paste(cn, y)]] <- tibble(comparison = cn, outcome = y, beta = coef(pm)[1], se = se(pm)[1], p = pvalue(pm)[1],
                               pct = 100 * (exp(coef(pm)[1]) - 1),
                               holders_t = n_distinct(used$key[used$tr == 1]), holders_c = n_distinct(used$key[used$tr == 0]),
                               pre_wald_p = wald(m, keep = PRE, print = FALSE)$p)
}
es <- bind_rows(es); did <- bind_rows(dd)
write_csv(es, file.path(TAB_DIR, "ministry_es.csv")); write_csv(did, file.path(TAB_DIR, "ministry_did.csv"))
print(did %>% mutate(across(where(is.double), ~ round(., 3))), width = Inf)
