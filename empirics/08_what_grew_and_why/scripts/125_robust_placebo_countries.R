# 125_robust_placebo_countries.R: placebo - Russia's ban coverage applied to each other country (QC2, 9 Dec 2026; user
# request). If the Russian estimate reflected world field trends, other countries would show it too.
# Panels as 123_analyze_q1_other_countries.R: national offices (12 countries with full Google Patents coverage; Russia
# from the Rospatent register) and PCT applications by applicant country (34 countries + Russia, one source); filing
# years 2015-2024. For each country c separately (Russia included for reference), the main specification:
#   E[P_cft] = exp( a_f + d_t + b_c Ban_f x Post_t )                                   Post_t = 1{t >= 2022}
#   E[P_cft] = exp( a_f + d_t + sum_{t != 2021} b_ct Ban_f x 1{year = t} )             event study
#   E[P_cft] = exp( a_f + d_t + q_c Q1_f x Post_t )                                    least-covered quartile
# Ban_f = Russia's end-2023 EU coverage (manuf, eu2022) z-scored, three maps; PPML; clustered by field (35).
# Pre-trend: cluster Wald of b_c2015..b_c2020 = 0.
# Output: empirics/08_what_grew_and_why/tables/placebo_countries_did.csv, placebo_countries_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2024

ru <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% transmute(country = "RU", field, year, n = n_frac)
tot <- read_csv(here("data", "processed", "country_field_panel", "country_year_totals.csv"), show_col_types = FALSE)
bad <- tot %>% filter(year %in% YEARS, `break`) %>% distinct(office) %>% pull(office)
nat <- read_csv(here("data", "processed", "country_field_panel", "country_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, !office %in% c(bad, "RU", "UA", "BY", "IR", "KZ")) %>% rename(country = office) %>% bind_rows(ru)
pct <- read_csv(here("data", "processed", "country_field_panel", "pct_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, !country %in% c("UA", "BY"))
big <- pct %>% filter(year <= 2021) %>% group_by(country) %>% summarise(n = sum(n) / 7) %>% filter(n >= 200 | country == "RU") %>% pull(country)
pct <- pct %>% filter(country %in% big)
panels <- list("national offices" = nat, "PCT" = pct)

cov <- bind_rows(read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>%
  group_by(map) %>% mutate(ban = as.numeric(scale(coverage)), q1 = as.integer(coverage <= quantile(coverage, 0.25))) %>% ungroup()

did <- list(); es <- list()
for (src in names(panels)) for (cc in sort(unique(panels[[src]]$country))) for (mp in c("industry", "text", "alp")) {
  d <- panels[[src]] %>% filter(country == cc) %>% complete(field = 1:35, year = YEARS, fill = list(n = 0, country = cc)) %>%
    inner_join(cov %>% filter(map == mp) %>% select(field, ban, q1), by = "field") %>% mutate(post = as.integer(year >= 2022))
  r <- tryCatch({
    m <- fepois(n ~ ban:post | field + year, d, cluster = ~field)
    mq <- fepois(n ~ q1:post | field + year, d, cluster = ~field)
    me <- fepois(n ~ i(year, ban, ref = 2021) | field + year, d, cluster = ~field)
    pre <- grep("201[5-9]|2020", names(coef(me)))
    w <- wald(me, keep = paste(names(coef(me))[pre], collapse = "|"), print = FALSE)
    list(did = tibble(source = src, country = cc, map = mp, beta = coef(m)[[1]], se = se(m)[[1]], q1_beta = coef(mq)[[1]],
                      q1_se = se(mq)[[1]], pre_wald_p = w$p, patents_per_year = sum(d$n) / length(YEARS)),
         es = broom::tidy(me, conf.int = TRUE) %>% mutate(year = as.integer(str_extract(term, "\\d{4}")), source = src, country = cc, map = mp))
  }, error = function(e) { message(src, " ", cc, " ", mp, ": ", conditionMessage(e)); NULL })
  if (!is.null(r)) { did[[length(did) + 1]] <- r$did; es[[length(es) + 1]] <- r$es }
}
did <- bind_rows(did); es <- bind_rows(es)
write_csv(did, file.path(TAB_DIR, "placebo_countries_did.csv")); write_csv(es, file.path(TAB_DIR, "placebo_countries_es.csv"))
print(did %>% filter(map == "industry") %>% arrange(source, beta) %>% mutate(across(where(is.double), ~ round(., 3))), n = 60)
cat("\nShare of placebo countries with a Ban x Post estimate at or below Russia's (by source and map):\n")
print(did %>% group_by(source, map) %>% summarise(ru = beta[country == "RU"], rank_share = mean(beta[country != "RU"] <= ru[1]),
                                                  n_placebo = sum(country != "RU"), .groups = "drop"))
