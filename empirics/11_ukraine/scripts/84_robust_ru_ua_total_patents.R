# 84_robust_ru_ua_total_patents.R: Russia and Ukraine compared on TOTAL domestic patents (inventions + utility models
# together), quarterly (UA6, 28 Nov 2026; user request: total patents, not inventions and utility models separately;
# no computationally intensive bootstrap or permutation inference for now).
# Counts: Russia = domestic inventions (process_ru_quarterly_panels.py) + domestic utility models without mass filers
# (process_ru_um_panels.py); Ukraine = domestic inventions + utility models (process_ua_panels.py). Fractional over fields.
# Treatment: Russia's EU ban coverage at end-2023 (z-scored), in both countries (Ukraine = placebo).
# Windows: pre from 2019Q4 (after Ukraine's fee increase of 19 July 2019, UA2) or from 2020Q3 (after the fee
# adjustment visible in Ukrainian utility models through 2020H1, UA5) or from 2021Q1 (Ukrainian high-coverage fields
# were still adjusting in 2020H2; only 2021 is flat; one lead, 2021H1) to 2021Q4; post 2022Q2-2024Q4; 2022Q1 dropped
# from the pooled estimate and kept as its own event-study bin. Half-year bins, base 2021H2.
# Specs: Russia, Ukraine (PPML, unit + quarter FE), Russia minus Ukraine (stacked: unit x country, country x quarter,
# unit x quarter FE); 35 WIPO fields (industry map, product-name map) and 69 NACE industries.
# Inference: SEs clustered by unit; pre-test = clustered Wald on the pre-period leads. No bootstrap, no RI.
# Output: empirics/11_ukraine/tables/ru_ua_total.csv, ru_ua_total_es.csv, ru_ua_total_quarterly.csv (figures: script 85)
source(here::here("empirics", "common", "00_setup.R"))
PROC <- here("data", "processed")
Q1 <- "2024Q4"
WINDOWS <- c("from 2019Q4" = "2019Q4", "from 2020Q3" = "2020Q3", "from 2021Q1" = "2021Q1")
per_of <- function(q) ifelse(q == "2022Q1", "2022Q1", paste0(substr(q, 1, 4), ifelse(substr(q, 6, 6) %in% c("1", "2"), "H1", "H2")))
PERS_ALL <- c("2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022Q1", "2022H1", "2022H2", "2023H1", "2023H2", "2024H1", "2024H2")

fcov <- read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(unit = field, map, coverage)
ipat <- read_csv(file.path(PROC, "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
ikeep <- ipat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
icov <- read_csv(file.path(PROC, "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(west_imports > 0, nace3 %in% ikeep$nace3) %>% transmute(unit = nace3, coverage)
stopifnot(nrow(icov) == 69)
tot <- function(...) bind_rows(...) %>% group_by(unit, quarter) %>% summarise(n = sum(n), .groups = "drop")
ru_f <- tot(read_csv(file.path(PROC, "ru_quarterly", "ru_inv_field_quarter.csv"), show_col_types = FALSE) %>% rename(unit = field),
            read_csv(file.path(PROC, "ru_um_panels", "ru_um_field_quarter.csv"), show_col_types = FALSE) %>% rename(unit = field))
ru_i <- tot(read_csv(file.path(PROC, "ru_quarterly", "ru_inv_industry_quarter.csv"), show_col_types = FALSE) %>% rename(unit = nace3),
            read_csv(file.path(PROC, "ru_um_panels", "ru_um_industry_quarter.csv"), show_col_types = FALSE) %>% rename(unit = nace3))
ua_f <- read_csv(file.path(PROC, "ua_panels", "ua_field_quarter.csv"), show_col_types = FALSE) %>% transmute(unit = field, quarter, n = n_frac) %>% tot()
ua_i <- read_csv(file.path(PROC, "ua_panels", "ua_industry_quarter.csv"), show_col_types = FALSE) %>% transmute(unit = nace3, quarter, n) %>% tot()

# totals by quarter (all fields), for the descriptive figure
bind_rows(ru_f %>% mutate(country = "Russia"), ua_f %>% mutate(country = "Ukraine")) %>%
  group_by(country, quarter) %>% summarise(n = sum(n), .groups = "drop") %>% filter(quarter >= "2015Q1", quarter <= Q1) %>%
  write_csv(file.path(TAB_DIR, "ru_ua_total_quarterly.csv"))

prep <- function(p, cov, q0) {
  QS <- sort(unique(ru_f$quarter[ru_f$quarter >= q0 & ru_f$quarter <= Q1]))
  pers <- PERS_ALL[PERS_ALL >= per_of(q0)]
  out <- p %>% filter(unit %in% cov$unit, quarter %in% QS) %>%
    complete(unit = cov$unit, quarter = QS, fill = list(n = 0)) %>%
    inner_join(cov %>% mutate(ban = as.numeric(scale(coverage))), by = "unit") %>%
    mutate(post = as.integer(quarter >= "2022Q2"), per = factor(per_of(quarter), pers))
  stopifnot(nrow(out) == nrow(cov) * length(QS), !anyDuplicated(out[c("unit", "quarter")]), !anyNA(out$per))
  out
}
est <- function(d, q0, units, country, triple = FALSE) {
  leads <- setdiff(levels(d$per)[levels(d$per) < "2021H2"], character(0))
  if (triple) {
    d <- d %>% mutate(bru = ban * ru); v <- "bru"
    fp <- n ~ bru:post | unit^ru + ru^quarter + unit^quarter
    fe <- n ~ i(per, bru, ref = "2021H2") | unit^ru + ru^quarter + unit^quarter
  } else {
    v <- "ban"
    fp <- n ~ ban:post | unit + quarter
    fe <- n ~ i(per, ban, ref = "2021H2") | unit + quarter
  }
  term <- paste0(v, ":post")
  mp <- fepois(fp, data = d %>% filter(quarter != "2022Q1"), cluster = ~unit)
  me <- fepois(fe, data = d, cluster = ~unit)
  keep <- paste0("^per::(", paste(leads, collapse = "|"), "):", v, "$")
  b <- coef(mp)[[term]]
  res <- tibble(window = names(WINDOWS)[WINDOWS == q0], units = units, country = country, beta = b, se = se(mp)[[term]],
                p = pvalue(mp)[[term]], pct = 100 * (exp(b) - 1), pre_wald_p = wald(me, keep = keep, print = FALSE)$p,
                n_leads = length(leads), n_units = n_distinct(d$unit), mean_n_pre = mean(d$n[d$quarter <= "2021Q4"]), nobs = nobs(mp))
  es <- broom::tidy(me) %>% transmute(per = str_extract(term, "20\\d\\d(H\\d|Q1)"), beta = estimate, se = std.error) %>%
    bind_rows(tibble(per = "2021H2", beta = 0, se = 0)) %>% mutate(window = res$window, units = units, country = country)
  cat(sprintf("%-12s %-28s %-22s beta %6.3f (%.3f) p %.3f | pre Wald %.3f\n", res$window, units, country, b, res$se, res$p, res$pre_wald_p))
  list(res = res, es = es)
}

runs <- list()
for (q0 in WINDOWS) {
  for (mp_ in c("industry", "text")) {
    cv <- fcov %>% filter(map == mp_) %>% select(unit, coverage)
    stopifnot(nrow(cv) == 35)
    tag <- ifelse(mp_ == "industry", "fields (industry map)", "fields (product-name map)")
    r <- prep(ru_f, cv, q0); u <- prep(ua_f, cv, q0)
    runs <- c(runs, list(est(r, q0, tag, "Russia"), est(u, q0, tag, "Ukraine"),
                         est(bind_rows(r %>% mutate(ru = 1L), u %>% mutate(ru = 0L)), q0, tag, "Russia minus Ukraine", triple = TRUE)))
  }
  r <- prep(ru_i, icov, q0); u <- prep(ua_i, icov, q0)
  runs <- c(runs, list(est(r, q0, "industries", "Russia"), est(u, q0, "industries", "Ukraine"),
                       est(bind_rows(r %>% mutate(ru = 1L), u %>% mutate(ru = 0L)), q0, "industries", "Russia minus Ukraine", triple = TRUE)))
}
res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es"))
stopifnot(nrow(res) == 27)
write_csv(res, file.path(TAB_DIR, "ru_ua_total.csv"))
write_csv(es, file.path(TAB_DIR, "ru_ua_total_es.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
