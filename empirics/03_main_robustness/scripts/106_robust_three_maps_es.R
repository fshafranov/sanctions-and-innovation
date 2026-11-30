# 106_robust_three_maps_es.R: event studies of the main field-level designs on three product-to-field maps (MAP3,
# 1 Dec 2026; user request). Maps: industry (main), text (product names), alp (Lybbert-Zolas crosswalk); coverage =
# EU ban coverage at end-2023 (manufactured goods), z-scored across the fields used.
# Families (PPML, SEs clustered by field, base 2021; pooled effect 2022-25 and lead Wald test, no bootstrap):
#   main      all holders, field + year FE and field + sector x year FE (2015-2025)
#   quartile  Q2, Q3, Q4 vs the least-covered quartile Q1, quartiles of each map (one regression, bin x year)
#   holder    firms, universities, research institutes, individuals separately (official-IPC holder panel)
#   firm      all firms, established firms (2017-2025), large established firms (2017-2025), non-firms; all 35 fields
#             and without the map's least-covered quartile (process_firm_panels.py)
# Output: empirics/03_main_robustness/tables/three_maps_es_all.csv (event-study coefficients),
#         three_maps_es_pooled.csv (pooled effects and lead tests)
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))
cov <- bind_rows(read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(field, map, coverage) %>%
  group_by(map) %>% mutate(q = ntile(coverage, 4)) %>% ungroup()
stopifnot(nrow(cov) == 105)
MAPS <- c("industry", "text", "alp")

tot <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% transmute(field, year, n = n_frac, unit = "all holders")
hol <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_holder_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, holder_type %in% c("firm", "university", "research", "individual")) %>%
  complete(field = 1:35, year = YEARS, holder_type, fill = list(n_frac = 0)) %>% transmute(field, year, n = n_frac, unit = paste0("holder:", holder_type))
grp <- read_csv(here("data", "processed", "firm_panels", "field_year_groups.csv"), show_col_types = FALSE) %>%
  filter(group %in% c("firms_all", "firms_estab", "firms_large", "nonfirm")) %>% group_by(group) %>%
  group_modify(~ .x %>% complete(field = 1:35, year = min(.x$year):2025, fill = list(n = 0))) %>% ungroup() %>% transmute(field, year, n, unit = paste0("group:", group))
panels <- bind_rows(tot, hol, grp)

prep <- function(u, mp, drop_q1 = FALSE) {
  cv <- cov %>% filter(map == mp, !drop_q1 | q > 1) %>% mutate(ban = as.numeric(scale(coverage)))
  panels %>% filter(unit == u) %>% inner_join(cv, by = "field") %>% mutate(post = as.integer(year >= 2022), sector = sector_of(field))
}
tidy_es <- function(m, info, pat = "ban") {
  broom::tidy(m) %>% transmute(term, year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>% bind_cols(info)
}
cont <- function(d, info, fe = "field + year") {
  me <- fepois(as.formula(paste("n ~ i(year, ban, ref = 2021) |", fe)), data = d, cluster = ~field)
  mp <- fepois(as.formula(paste("n ~ ban:post |", fe)), data = d, cluster = ~field)
  y0 <- min(d$year)
  leads <- paste0("^year::(", paste(y0:2020, collapse = "|"), "):ban$")
  list(es = tidy_es(me, info) %>% select(-term) %>% bind_rows(bind_cols(tibble(year = 2021L, beta = 0, se = 0), info)),
       pooled = bind_cols(info, tibble(beta = coef(mp)[["ban:post"]], se = se(mp)[["ban:post"]], p = pvalue(mp)[["ban:post"]],
                                       pre_wald_p = wald(me, keep = leads, print = FALSE)$p)))
}

out <- list()
for (mp in MAPS) {
  I <- function(fam, panel) tibble(map = mp, family = fam, panel = panel)
  d <- prep("all holders", mp)
  out <- c(out, list(cont(d, I("main", "Field and year FE")), cont(d, I("main", "Field and sector x year FE"), "field + sector^year")))
  # quartiles vs Q1
  dq <- d %>% mutate(q = factor(q))
  me <- fepois(n ~ i(year, q, ref = 2021, ref2 = 1) | field + year, data = dq, cluster = ~field)
  mp1 <- fepois(n ~ i(q, post, ref = 1) | field + year, data = dq, cluster = ~field)
  for (k in 2:4) {
    info <- I("quartile", paste0("Q", k, " vs Q1"))
    es <- broom::tidy(me) %>% filter(str_detect(term, paste0(":q::", k, "$"))) %>%
      transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>% bind_cols(info) %>%
      bind_rows(bind_cols(tibble(year = 2021L, beta = 0, se = 0), info))
    pre <- wald(me, keep = paste0("^year::20(1[5-9]|20):q::", k, "$"), print = FALSE)$p
    out <- c(out, list(list(es = es, pooled = bind_cols(info, tibble(beta = coef(mp1)[[paste0("q::", k, ":post")]],
                                                                     se = se(mp1)[[paste0("q::", k, ":post")]], p = pvalue(mp1)[[paste0("q::", k, ":post")]], pre_wald_p = pre)))))
  }
  for (h in c("firm", "university", "research", "individual")) out <- c(out, list(cont(prep(paste0("holder:", h), mp), I("holder", h))))
  for (g in c("firms_all", "firms_estab", "firms_large", "nonfirm")) {
    out <- c(out, list(cont(prep(paste0("group:", g), mp), I("firm", paste0(g, "|all fields"))),
                       cont(prep(paste0("group:", g), mp, drop_q1 = TRUE), I("firm", paste0(g, "|Q1 dropped")))))
  }
  cat(mp, "done\n")
}
es <- bind_rows(map(out, "es")); pooled <- bind_rows(map(out, "pooled"))
write_csv(es, file.path(TAB_DIR, "three_maps_es_all.csv"))
write_csv(pooled, file.path(TAB_DIR, "three_maps_es_pooled.csv"))
print(pooled %>% mutate(txt = sprintf("%+.3f (%.3f) pre %.2f", beta, se, pre_wald_p)) %>% select(family, panel, map, txt) %>%
        pivot_wider(names_from = map, values_from = txt), n = Inf, width = Inf)
