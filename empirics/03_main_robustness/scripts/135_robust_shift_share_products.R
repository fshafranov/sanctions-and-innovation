# 135_robust_shift_share_products.R: the shift-share reading of ban coverage at the level of the shocks, i.e. traded
# products (SS1, 9 Dec 2026; user request: Bartik / Borusyak-Hull-Jaravel view of coverage on the maps we have).
# Shocks b_p: share of HS07 product p under the 2022 EU bans at end-2023 (process_expected_coverage.py), for the 4,058
# products with 2019-21 Western imports in HS 28-97. Strata: HS chapters (hs2), as in the recentering.
#
# (1) First stage at product level: did banned products' imports fall relative to unbanned products of the same
#     chapter, by source? PPML, years 2015-2024, product FE and chapter x year FE, SEs clustered by HS heading (hs4):
#       E[M_pkt] = exp(alpha_p + lambda_{hs2(p),t} + sum_{s != 2021} pi_s b_p 1[t = s])        (event study)
#       E[M_pkt] = exp(alpha_p + lambda_{hs2(p),t} + pi b_p post_t)                            (pooled 2022-24)
#     k = imports from the West (sanctioning coalition as in ru_imports: group "west"), China, other countries, total.
#     Also without chapter x year FE (year FE only), to show what the within-chapter comparison changes.
# (2) Shock-level balance (Borusyak, Hull and Jaravel 2022): are bans related to pre-war trends of the products?
#       b_p = delta g_p + lambda_{hs2(p)} + e_p,   weighted by W_p (2019-21 Western imports), clustered by hs4,
#     g_p standardised: (a) growth of Western imports 2015-17 -> 2019-21 (log of the means, products positive in both),
#     (b) growth of domestic patenting 2015-17 -> 2019-21 in the fields the product links to, g_p = sum_f w_pf g_f, on
#     each of the three maps. With and without chapter FE.
# Output: empirics/03_main_robustness/tables/shift_share_first_stage.csv, shift_share_first_stage_es.csv,
#         shift_share_balance.csv
source(here::here("empirics", "common", "00_setup.R"))

shocks <- read_csv(here("data", "processed", "expected_coverage", "product_shocks.csv"),
                   col_types = cols(hs07 = "c", hs2 = "c", hs4 = "c"))
imp <- arrow::read_parquet(here("data", "processed", "ru_imports", "ru_imports_hs6.parquet")) %>%
  rename(hs07 = hs6) %>% filter(hs07 %in% shocks$hs07, between(year, 2015, 2024)) %>%
  pivot_wider(names_from = group, values_from = v, values_fill = 0) %>%
  complete(hs07 = shocks$hs07, year = 2015:2024, fill = list(west = 0, china = 0, other = 0)) %>%
  mutate(total = west + china + other) %>%
  inner_join(shocks %>% select(hs07, hs2, hs4, b), by = "hs07") %>%
  mutate(post = as.integer(year >= 2022))

# ---- (1) first stage ---------------------------------------------------------------------------------------------
fs <- list(); fs_es <- list()
for (k in c("west", "china", "other", "total")) {
  for (fe in c("chapter x year FE", "year FE")) {
    rhs_fe <- if (fe == "year FE") "hs07 + year" else "hs07 + hs2^year"
    m <- fepois(as.formula(paste(k, "~ b:post |", rhs_fe)), data = imp, cluster = ~hs4)
    fs[[length(fs) + 1]] <- tibble(source = k, fe = fe, pi = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                   n = nobs(m))
    me <- fepois(as.formula(paste(k, "~ i(year, b, ref = 2021) |", rhs_fe)), data = imp, cluster = ~hs4)
    pre_p <- wald(me, keep = "^year::201[5-9]:b$|^year::2020:b$", print = FALSE)$p
    fs_es[[length(fs_es) + 1]] <- broom::tidy(me) %>%
      transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
      bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(source = k, fe = fe, pre_wald_p = pre_p)
  }
}
fs <- bind_rows(fs) %>% mutate(pct = 100 * (exp(pi) - 1))
write_csv(fs, file.path(TAB_DIR, "shift_share_first_stage.csv"))
write_csv(bind_rows(fs_es), file.path(TAB_DIR, "shift_share_first_stage_es.csv"))
print(fs, width = Inf)

# ---- (2) balance -------------------------------------------------------------------------------------------------
pre_imp <- imp %>% filter(year %in% c(2015:2017, 2019:2021)) %>%
  mutate(win = if_else(year <= 2017, "a", "b")) %>% group_by(hs07, win) %>% summarise(m = mean(west), .groups = "drop") %>%
  pivot_wider(names_from = win, values_from = m) %>% filter(a > 0, b > 0) %>% transmute(hs07, g_imports = log(b / a))

fpat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% c(2015:2017, 2019:2021)) %>% mutate(win = if_else(year <= 2017, "a", "b")) %>%
  group_by(field, win) %>% summarise(m = mean(n_frac), .groups = "drop") %>%
  pivot_wider(names_from = win, values_from = m) %>% transmute(field, g = log(b / a))
link <- map_dfr(c("industry", "text", "alp"), function(mp) {
  read_csv(here("data", "processed", "hs_field_maps", paste0("hs07_field_", mp, ".csv")), col_types = cols(hs07 = "c")) %>%
    inner_join(fpat, by = "field") %>% group_by(hs07) %>% summarise(g = sum(w * g) / sum(w), .groups = "drop") %>%
    mutate(var = paste0("g_patents_", mp))
}) %>% pivot_wider(names_from = var, values_from = g)

bal_d <- shocks %>% left_join(pre_imp, by = "hs07") %>% left_join(link, by = "hs07")
bal <- map_dfr(c("g_imports", "g_patents_industry", "g_patents_text", "g_patents_alp"), function(v) {
  d <- bal_d %>% filter(!is.na(.data[[v]])) %>% mutate(x = as.numeric(scale(.data[[v]])))
  map_dfr(c("chapter FE", "none"), function(fe) {
    fml <- if (fe == "none") b ~ x else b ~ x | hs2
    m <- feols(fml, data = d, weights = ~W, cluster = ~hs4)
    tibble(variable = v, fe = fe, delta = coef(m)[["x"]], se = se(m)[["x"]], p = pvalue(m)[["x"]], n = nobs(m))
  })
})
write_csv(bal, file.path(TAB_DIR, "shift_share_balance.csv"))
print(bal, width = Inf)
