# 123_analyze_q1_other_countries.R: did the least-covered fields (Q1, mostly health) grow after 2022 in other countries
# too, or only in Russia? (QC1, 9 Dec 2026; user request: the counterfactual for Q1.) All three maps.
# Panels: Russia = official Rospatent field panel (domestic inventions by filing year, n_frac; the main outcome);
# other countries = resident applications at their national offices by filing year and WIPO field, Google Patents
# (process_country_field_panel.py). Offices with coverage breaks are dropped. Years 2015-2024 (2025 incomplete).
# Comparison groups: all comparison offices; non-sanctioning offices (CN, IN, TR, BR, IR, KZ). UA and BY are excluded
# (war-affected / co-sanctioned).
# (1) Q1 share of each country's patents by year (descriptive; table for the figure script).
# (2) Triple difference, country c, field f, year t, Russia indicator R_c, Post_t = 1{t >= 2022}:
#     E[P_cft] = exp( a_cf + d_ct + g_ft + b Ban_f x Post_t x R_c )
#     g_ft absorbs any field-year shock common to all countries (e.g. a global rise of health patenting), so b is the
#     Russia-specific ban gradient. Compare with the within-Russia estimate on the same years,
#     E[P_ft] = exp( a_f + d_t + b0 Ban_f x Post_t ).
# (3) As (2) with Q1_f (least-covered quartile of the map) in place of Ban_f: Q1's Russia-specific post-war growth.
# (2b) As (2) with country x sector x year FE (WIPO sectors) instead of country x year: the Russian gradient within sectors.
# (4) Event study of (2) and (2b): E[P_cft] = exp( a_cf + d_ct + g_ft + sum_{t != 2021} b_t Ban_f x 1{year = t} x R_c ).
# Second source: PCT applications by applicant country (process_country_field_panel.py), Russia and all others from the
# same database; countries with >= 200 PCT applications a year in 2015-21; "non-sanctioning" = not EU, G7 or allies.
# Ban_f = end-2023 EU coverage (manuf, eu2022), z-scored; PPML; clustered by field (35 clusters).
# Output: empirics/08_what_grew_and_why/tables/q1_countries_share.csv, q1_countries_did.csv, q1_countries_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2024
NONSANC <- c("CN", "IN", "TR", "BR", "IR", "KZ")

ru <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% transmute(office = "RU", field, year, n = n_frac)
tot <- read_csv(here("data", "processed", "country_field_panel", "country_year_totals.csv"), show_col_types = FALSE)
bad <- tot %>% filter(year %in% YEARS, `break`) %>% distinct(office) %>% pull(office)
cat("Google offices dropped for coverage breaks (Russia comes from Rospatent):", paste(bad, collapse = ", "), "\n")
oth <- read_csv(here("data", "processed", "country_field_panel", "country_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, office != "RU", !office %in% c(bad, "UA", "BY"))
pan <- bind_rows(ru, oth) %>% complete(office, field = 1:35, year = YEARS, fill = list(n = 0)) %>%
  mutate(R = as.integer(office == "RU"), post = as.integer(year >= 2022))
cat("offices used:", paste(sort(unique(pan$office)), collapse = ", "), "\n")

cov <- bind_rows(read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>%
  group_by(map) %>% mutate(ban = as.numeric(scale(coverage)), q1 = as.integer(coverage <= quantile(coverage, 0.25))) %>% ungroup()

SANC <- c("US", "CA", "GB", "JP", "KR", "AU", "NZ", "CH", "NO", "IS", "LI", "TW", "SG", "AT", "BE", "BG", "HR", "CY", "CZ",
          "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI",
          "ES", "SE", "UA", "BY")   # sanctioning (EU, G7 and allies) plus Ukraine and Belarus, left out of "non-sanctioning"
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))

# PCT: Russia and all others from one source; countries with >= 200 PCT applications a year on average in 2015-21
pct <- read_csv(here("data", "processed", "country_field_panel", "pct_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS, !country %in% c("UA", "BY")) %>% rename(office = country)
big <- pct %>% filter(year <= 2021) %>% group_by(office) %>% summarise(n = sum(n) / 7) %>% filter(n >= 200 | office == "RU") %>% pull(office)
pct <- pct %>% filter(office %in% big) %>% complete(office, field = 1:35, year = YEARS, fill = list(n = 0)) %>%
  mutate(R = as.integer(office == "RU"), post = as.integer(year >= 2022))
cat("PCT countries used:", length(big), "\n")

panels <- list("national offices (Russia: Rospatent)" = list(d = pan, nonsanc = NONSANC),
               "PCT applications (all countries)" = list(d = pct, nonsanc = setdiff(big, SANC)))
share <- imap_dfr(panels, function(P, src) map_dfr(c("industry", "text", "alp"), function(mp)
  P$d %>% inner_join(cov %>% filter(map == mp) %>% select(field, q1), by = "field") %>%
    mutate(grp = if_else(R == 1, office, "others")) %>%
    group_by(office, year) %>% summarise(q1_share = sum(n * q1) / sum(n), n = sum(n), .groups = "drop") %>% mutate(map = mp, source = src)))
write_csv(share, file.path(TAB_DIR, "q1_countries_share.csv"))

did <- list(); es <- list()
for (src in names(panels)) for (mp in c("industry", "text", "alp")) for (cmp in c("all", "non-sanctioning")) {
  d <- panels[[src]]$d %>% filter(cmp == "all" | office %in% c("RU", panels[[src]]$nonsanc)) %>%
    inner_join(cov %>% filter(map == mp) %>% select(field, ban, q1), by = "field") %>% mutate(sector = sector_of(field))
  m_ru <- fepois(n ~ ban:post | field + year, d %>% filter(R == 1), cluster = ~field)
  m_o <- fepois(n ~ ban:post | office^field + office^year, d %>% filter(R == 0), cluster = ~field)
  m_b <- fepois(n ~ ban:post:R | office^field + office^year + field^year, d, cluster = ~field)
  m_s <- fepois(n ~ ban:post:R | office^field + office^sector^year + field^year, d, cluster = ~field)
  m_q <- fepois(n ~ q1:post:R | office^field + office^year + field^year, d, cluster = ~field)
  ms <- list(m_ru, m_o, m_b, m_s, m_q)
  did[[length(did) + 1]] <- tibble(source = src, map = mp, comparison = cmp,
    spec = c("Russia only: Ban x Post", "Other countries: Ban x Post (placebo)", "Triple diff: Ban x Post x Russia",
             "Triple diff + Russia sector x year FE", "Triple diff: Q1 x Post x Russia"),
    beta = map_dbl(ms, ~ coef(.x)[[1]]), se = map_dbl(ms, ~ se(.x)[[1]]), offices = n_distinct(d$office))
  for (fe in c("office^year", "office^sector^year")) {
    me <- fepois(as.formula(paste("n ~ i(year, banR, ref = 2021) | office^field +", fe, "+ field^year")),
                 d %>% mutate(banR = ban * R), cluster = ~field)
    pre <- grep("201[5-9]|2020", names(coef(me)))
    w <- wald(me, keep = paste(names(coef(me))[pre], collapse = "|"), print = FALSE)
    es[[length(es) + 1]] <- broom::tidy(me, conf.int = TRUE) %>%
      mutate(year = as.integer(str_extract(term, "\\d{4}")), source = src, map = mp, comparison = cmp,
             fe = if_else(fe == "office^year", "country x year", "country x sector x year"), pre_wald_p = w$p)
  }
}
did <- bind_rows(did); es <- bind_rows(es)
write_csv(did, file.path(TAB_DIR, "q1_countries_did.csv")); write_csv(es, file.path(TAB_DIR, "q1_countries_es.csv"))
print(did %>% mutate(across(where(is.double), ~ round(., 3))) %>% select(-offices) %>%
        pivot_wider(names_from = c(map), values_from = c(beta, se)), n = 40, width = 250)
print(share %>% filter(map == "industry", source == names(panels)[1]) %>% select(office, year, q1_share) %>% mutate(q1_share = round(q1_share, 3)) %>%
        pivot_wider(names_from = office, values_from = q1_share), width = 200)
