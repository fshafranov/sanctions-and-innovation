# 121_robust_q1_drivers.R: how much of the main coefficient does each holder group's post-war patenting carry? (QD1,
# 9 Dec 2026; user request: who drives the results in the least-covered fields Q1). Counterfactual decomposition on
# the main specification, all three maps (industry, product-name, ALP).
# Panel: empirics/08_what_grew_and_why/tables/q1_field_year_group.csv (120_explore_q1_drivers.py): field x year x
# holder group, fractional domestic inventions, 2015-2025 (sums to the official field panel).
# Main estimate:            E[P_ft] = exp( a_f + d_t + b Ban_f x Post_t ),  P_ft = sum_g P_gft
# Counterfactual for g, A:  replace P_gft for t >= 2022 in Q1 fields by g's own 2015-21 mean in that field,
#                           Pbar_gf = mean_{t <= 2021} P_gft (g's Q1 patenting does not change after the war);
#                    B:     the same in all fields (g's patenting does not change anywhere).
# Contribution of g = b - b_cf (share of b = (b - b_cf) / b). Also: all groups frozen in Q1 (Q1 has no post-war
# change at all). PPML, field and year FE, Ban_f = end-2023 EU coverage z-scored, clustered by field.
# Output: empirics/08_what_grew_and_why/tables/q1_drivers_decomposition.csv
source(here::here("empirics", "common", "00_setup.R"))
p <- read_csv(file.path(TAB_DIR, "q1_field_year_group.csv"), show_col_types = FALSE)
q1 <- read_csv(file.path(TAB_DIR, "q1_fields.csv"), show_col_types = FALSE)
groups <- sort(unique(p$group))

est <- function(d) {
  m <- fepois(y ~ ban:post | field + year, d %>% group_by(field, year, ban, post) %>% summarise(y = sum(y), .groups = "drop"),
              cluster = ~field)
  c(beta = coef(m)[[1]], se = se(m)[[1]])
}
freeze <- function(d, rows) {   # rows: logical, cells whose post-war values are replaced by their 2015-21 mean
  d %>% group_by(field, group) %>% mutate(pre = mean(y[year <= 2021])) %>% ungroup() %>%
    mutate(y = if_else(rows & year >= 2022, pre, y)) %>% select(-pre)
}
out <- map_dfr(c("industry", "text", "alp"), function(mp) {
  qf <- q1 %>% filter(map == mp)
  d <- p %>% filter(map == mp) %>% select(field, year, group, y = patents) %>%
    complete(field = 1:35, year = 2015:2025, group = groups, fill = list(y = 0)) %>%
    inner_join(qf %>% transmute(field, ban = as.numeric(scale(coverage)), q1), by = "field") %>%
    mutate(post = as.integer(year >= 2022))
  b0 <- est(d)
  r <- bind_rows(
    tibble(counterfactual = "none (main estimate)", group = "all", beta = b0[["beta"]], se = b0[["se"]]),
    { b <- est(freeze(d, d$q1)); tibble(counterfactual = "A: frozen in Q1", group = "all groups", beta = b[["beta"]], se = b[["se"]]) },
    map_dfr(groups, function(g) {
      a <- est(freeze(d, d$q1 & d$group == g)); bb <- est(freeze(d, d$group == g))
      tibble(counterfactual = c("A: frozen in Q1", "B: frozen in all fields"), group = g,
             beta = c(a[["beta"]], bb[["beta"]]), se = c(a[["se"]], bb[["se"]]))
    }))
  r %>% mutate(map = mp, contribution = b0[["beta"]] - beta, share_of_beta = contribution / b0[["beta"]])
})
write_csv(out, file.path(TAB_DIR, "q1_drivers_decomposition.csv"))
print(out %>% mutate(across(where(is.double), ~ round(., 3))) %>% arrange(map, counterfactual, desc(abs(contribution))), n = 60)
