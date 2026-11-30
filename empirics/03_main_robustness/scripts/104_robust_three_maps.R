# 104_robust_three_maps.R: the key field-level estimates with a third, published product-to-field map (MAP3, 30 Nov 2026;
# user request after the industry and product-name maps diverged among heavily banned fields). The ALP map (Lybbert and
# Zolas 2014; process_alp_map.py) links products to IPC subclasses by text mining patent abstracts.
# Maps: industry (main, pre-registered), text (product names), alp; plus "mean z" = the average of the three z-scored
# coverages (a simple combined measure that averages out map-specific errors).
# Specs (PPML, field + year FE, 2015-2025 unless stated; SEs clustered by field; lead Wald test, no bootstrap):
#   main            coverage (z) x post, all 35 fields, and its event study (base 2021)
#   sector FE       field + sector x year FE
#   quartiles       Q2, Q3, Q4 vs the least-covered quartile Q1 (quartiles of that map)
#   Q1 dropped      continuous, the map's least-covered quartile dropped (variation among heavily banned fields)
#   firm channel    Q1 dropped, for all firms, established firms (2017-2025), large established firms, non-firms
# Output: empirics/03_main_robustness/tables/three_maps.csv, three_maps_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))
cov <- bind_rows(read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(field, map, coverage)
stopifnot(nrow(cov) == 105)
cov <- bind_rows(cov, cov %>% group_by(map) %>% mutate(z = as.numeric(scale(coverage))) %>% group_by(field) %>%
                   summarise(coverage = mean(z), .groups = "drop") %>% mutate(map = "mean z"))
MAPS <- c("industry", "text", "alp", "mean z")
main <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>% transmute(field, year, n = n_frac, group = "all holders")
grp <- read_csv(here("data", "processed", "firm_panels", "field_year_groups.csv"), show_col_types = FALSE) %>%
  filter(group %in% c("firms_all", "firms_estab", "firms_large", "nonfirm"))
grp <- grp %>% group_by(group) %>% group_modify(~ .x %>% complete(field = 1:35, year = min(.x$year):2025, fill = list(n = 0))) %>% ungroup()
panels <- bind_rows(main, grp)

prep <- function(g, mp, drop_q1 = FALSE) {
  cv <- cov %>% filter(map == mp) %>% mutate(q = ntile(coverage, 4))
  if (drop_q1) cv <- cv %>% filter(q > 1)
  cv <- cv %>% mutate(ban = as.numeric(scale(coverage)))
  panels %>% filter(group == g) %>% inner_join(cv, by = "field") %>% mutate(post = as.integer(year >= 2022), sector = sector_of(field))
}
lead_p <- function(me) wald(me, keep = "^year::20(1[5-9]|20):ban$", print = FALSE)$p
rw <- function(m, term, info, pre = NA_real_) bind_cols(info, tibble(beta = coef(m)[[term]], se = se(m)[[term]], p = pvalue(m)[[term]], pre_wald_p = pre))

res <- list(); es <- list()
for (mp in MAPS) {
  I <- function(s, g = "all holders") tibble(map = mp, spec = s, group = g)
  d <- prep("all holders", mp)
  m <- fepois(n ~ ban:post | field + year, data = d, cluster = ~field)
  me <- fepois(n ~ i(year, ban, ref = 2021) | field + year, data = d, cluster = ~field)
  res[[length(res) + 1]] <- rw(m, "ban:post", I("main"), lead_p(me))
  es[[length(es) + 1]] <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(map = mp)
  res[[length(res) + 1]] <- rw(fepois(n ~ ban:post | field + sector^year, data = d, cluster = ~field), "ban:post", I("sector x year FE"))
  mq <- fepois(n ~ i(q, post, ref = 1) | field + year, data = d %>% mutate(q = factor(q)), cluster = ~field)
  for (k in 2:4) res[[length(res) + 1]] <- rw(mq, paste0("q::", k, ":post"), I(paste0("Q", k, " vs Q1")))
  for (g in c("all holders", "firms_all", "firms_estab", "firms_large", "nonfirm")) {
    d1 <- prep(g, mp, drop_q1 = TRUE)
    m1 <- fepois(n ~ ban:post | field + year, data = d1, cluster = ~field)
    me1 <- fepois(n ~ i(year, ban, ref = 2021) | field + year, data = d1, cluster = ~field)
    res[[length(res) + 1]] <- rw(m1, "ban:post", I("Q1 dropped", g), lead_p(me1))
  }
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "three_maps.csv"))
write_csv(es, file.path(TAB_DIR, "three_maps_es.csv"))
print(res %>% mutate(txt = sprintf("%+.3f (%.3f)%s", beta, se, ifelse(is.na(pre_wald_p), "", sprintf(" pre %.2f", pre_wald_p)))) %>%
        select(spec, group, map, txt) %>% pivot_wider(names_from = map, values_from = txt), n = Inf, width = Inf)
