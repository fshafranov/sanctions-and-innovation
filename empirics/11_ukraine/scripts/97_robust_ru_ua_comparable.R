# 97_robust_ru_ua_comparable.R: Russia and Ukraine compared in ways that allow for a different war shock and for
# structurally different patents (UA8, 30 Nov 2026; user request: approaches A-D; no bootstrap or permutation
# inference for now).
# Samples (process_ru_ua_comparable.py): "inv" = domestic inventions (same legal scope in both countries);
#   "um_device" = Russian utility models (devices only by law) + Ukrainian device-type utility models (method, use and
#   substance utility models dropped, UM2); "both" = the two together.
# Treatment: Russia's EU ban coverage at end-2023, z-scored, in both countries (Ukraine = placebo).
# Approaches:
#   A parallel   : the same PPML design in each country separately; holder-type x quarter and unit x holder-type FE
#                  (holder mix differs: Ukraine has more universities and individuals).
#   B triple     : stacked Russia + Ukraine, coverage x post x Russia; FE unit x holder x country, holder x country x
#                  quarter, unit x quarter (absorbs every field shock common to both countries, incl. common war demand).
#   C war control: Russia only, adding Ukraine's own post-2022 change in the same field (z-scored log change of the
#                  quarterly rate, post 2022Q2-24Q4 vs the window's pre-period, same sample) x post: a field-level
#                  measure of what a war without sanctions did. Reports coverage with and without the control.
#   D shares     : equal-weighted within-country field shares (half-year bins, holders pooled), relative to the field's
#                  pre-period share; OLS, unit + period FE; Russia, Ukraine and the stacked difference (unit x country,
#                  country x period, unit x period FE). Removes country-wide shocks (war, fee changes, mobilisation)
#                  and the dominance of large fields in PPML.
# Units: 35 WIPO fields (industry map, product-name map), 69 NACE industries. Windows: pre from 2019Q4, 2020Q3 or
# 2021Q1 (UA2, UA5, UA6: Ukraine's 2019 fee increase and the 2020 drop in substance-type utility models), to 2021Q4;
# post 2022Q2-2024Q4; 2022Q1 dropped from pooled estimates and kept as its own event-study bin; base 2021H2.
# Inference: SEs clustered by unit; pre-test = clustered Wald on the leads before 2021H2.
# Output: empirics/11_ukraine/tables/ru_ua_comparable.csv, ru_ua_comparable_es.csv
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

raw <- list(
  fields = read_csv(file.path(PROC, "ru_ua_comparable", "field_quarter.csv"), show_col_types = FALSE) %>% rename(unit = field),
  industries = read_csv(file.path(PROC, "ru_ua_comparable", "industry_quarter.csv"), show_col_types = FALSE) %>% rename(unit = nace3))
sample_of <- function(p, s) {
  if (s == "both") p <- p %>% mutate(sample = "both") else p <- p %>% filter(sample == s)
  p %>% group_by(country, holder, unit, quarter) %>% summarise(n = sum(n), .groups = "drop")
}

# country x holder x unit x quarter panel for one window, zeros filled within holder types present in the country
prep <- function(p, cov, q0) {
  QS <- sort(unique(p$quarter[p$quarter >= q0 & p$quarter <= Q1]))
  pers <- PERS_ALL[PERS_ALL >= per_of(q0)]
  hold <- p %>% filter(quarter %in% QS) %>% group_by(country, holder) %>% summarise(m = sum(n), .groups = "drop") %>% filter(m >= 50)
  out <- p %>% filter(unit %in% cov$unit, quarter %in% QS) %>% semi_join(hold, by = c("country", "holder")) %>%
    complete(nesting(country, holder), unit = cov$unit, quarter = QS, fill = list(n = 0)) %>%
    inner_join(cov %>% mutate(ban = as.numeric(scale(coverage))), by = "unit") %>%
    mutate(post = as.integer(quarter >= "2022Q2"), per = factor(per_of(quarter), pers), ru = as.integer(country == "Russia"))
  stopifnot(!anyDuplicated(out[c("country", "holder", "unit", "quarter")]), !anyNA(out$per))
  out
}

tidy_es <- function(m, v, info) {
  broom::tidy(m) %>% filter(str_detect(term, paste0(":", v, "$"))) %>%
    transmute(per = str_extract(term, "20\\d\\d(H\\d|Q1)"), beta = estimate, se = std.error) %>%
    bind_rows(tibble(per = "2021H2", beta = 0, se = 0)) %>% bind_cols(info)
}
lead_keep <- function(d, v) {
  leads <- levels(d$per)[levels(d$per) < "2021H2"]
  list(n = length(leads), re = paste0("^per::(", paste(leads, collapse = "|"), "):", v, "$"))
}
row_of <- function(mp, me, term, v, d, info, extra = list()) {
  lk <- lead_keep(d, v)
  b <- coef(mp)[[term]]
  bind_cols(info, tibble(beta = b, se = se(mp)[[term]], p = pvalue(mp)[[term]], pct = 100 * (exp(b) - 1),
                         pre_wald_p = if (is.null(me)) NA_real_ else wald(me, keep = lk$re, print = FALSE)$p, n_leads = lk$n,
                         n_units = n_distinct(d$unit), nobs = nobs(mp)), if (length(extra)) as_tibble(extra) else NULL)
}

# A and B: PPML with holder fixed effects
est_ppml <- function(d, info, triple = FALSE) {
  if (triple) {
    d <- d %>% mutate(bru = ban * ru); v <- "bru"
    fp <- n ~ bru:post | unit^holder^ru + ru^holder^quarter + unit^quarter
    fe <- n ~ i(per, bru, ref = "2021H2") | unit^holder^ru + ru^holder^quarter + unit^quarter
  } else {
    v <- "ban"
    fp <- n ~ ban:post | unit^holder + holder^quarter
    fe <- n ~ i(per, ban, ref = "2021H2") | unit^holder + holder^quarter
  }
  mp <- fepois(fp, data = d %>% filter(quarter != "2022Q1"), cluster = ~unit)
  me <- fepois(fe, data = d, cluster = ~unit)
  list(res = row_of(mp, me, paste0(v, ":post"), v, d, info), es = tidy_es(me, v, info))
}

# C: Russia with Ukraine's own field change as a war-demand control
est_war <- function(d, info) {
  pre <- d$quarter <= "2021Q4"; pst <- d$quarter >= "2022Q2"
  w <- d %>% filter(country == "Ukraine") %>% group_by(unit) %>%
    summarise(rate_pre = sum(n[quarter <= "2021Q4"]) / n_distinct(quarter[quarter <= "2021Q4"]),
              rate_post = sum(n[quarter >= "2022Q2"]) / n_distinct(quarter[quarter >= "2022Q2"]), .groups = "drop") %>%
    mutate(war = as.numeric(scale(log((rate_post + 0.5) / (rate_pre + 0.5))))) %>% select(unit, war)
  r <- d %>% filter(country == "Russia") %>% inner_join(w, by = "unit")
  m0 <- fepois(n ~ ban:post | unit^holder + holder^quarter, data = r %>% filter(quarter != "2022Q1"), cluster = ~unit)
  mp <- fepois(n ~ ban:post + war:post | unit^holder + holder^quarter, data = r %>% filter(quarter != "2022Q1"), cluster = ~unit)
  me <- fepois(n ~ i(per, ban, ref = "2021H2") + i(per, war, ref = "2021H2") | unit^holder + holder^quarter, data = r, cluster = ~unit)
  wt <- grep("war", names(coef(mp)), value = TRUE)
  stopifnot(length(wt) == 1)
  extra <- list(beta_no_control = coef(m0)[["ban:post"]], war_beta = coef(mp)[[wt]], war_se = se(mp)[[wt]],
                war_p = pvalue(mp)[[wt]], corr_ban_war = cor(distinct(r, unit, ban, war)$ban, distinct(r, unit, ban, war)$war))
  list(res = row_of(mp, me, "ban:post", "ban", r, info, extra), es = tidy_es(me, "ban", info))
}

# D: equal-weighted relative shares by half-year
est_share <- function(d, info, triple = FALSE) {
  s <- d %>% group_by(country, ru, unit, ban, per) %>% summarise(n = sum(n), .groups = "drop") %>%
    group_by(country, per) %>% mutate(share = n / sum(n)) %>% ungroup() %>%
    mutate(post = as.integer(as.character(per) >= "2022H1" & per != "2022Q1"))
  base <- s %>% filter(as.character(per) <= "2021H2") %>% group_by(country, unit) %>% summarise(s0 = mean(share), .groups = "drop")
  s <- s %>% inner_join(base, by = c("country", "unit")) %>% filter(s0 > 0) %>% mutate(y = share / s0 - 1)
  if (triple) {
    s <- s %>% mutate(bru = ban * ru); v <- "bru"
    fp <- y ~ bru:post | unit^ru + ru^per + unit^per
    fe <- y ~ i(per, bru, ref = "2021H2") | unit^ru + ru^per + unit^per
  } else {
    v <- "ban"
    fp <- y ~ ban:post | unit + per
    fe <- y ~ i(per, ban, ref = "2021H2") | unit + per
  }
  mp <- feols(fp, data = s %>% filter(per != "2022Q1"), cluster = ~unit)
  me <- feols(fe, data = s, cluster = ~unit)
  r <- row_of(mp, me, paste0(v, ":post"), v, s %>% mutate(per = per), info) %>% mutate(pct = 100 * beta)
  list(res = r, es = tidy_es(me, v, info))
}

runs <- list()
for (smp in c("inv", "um_device", "both")) for (q0 in WINDOWS) {
  wname <- names(WINDOWS)[WINDOWS == q0]
  specs <- list(list(tag = "fields (industry map)", p = raw$fields, cov = fcov %>% filter(map == "industry") %>% select(unit, coverage)),
                list(tag = "fields (product-name map)", p = raw$fields, cov = fcov %>% filter(map == "text") %>% select(unit, coverage)),
                list(tag = "industries", p = raw$industries, cov = icov))
  for (sp in specs) {
    d <- prep(sample_of(sp$p, smp), sp$cov, q0)
    I <- function(method, country) tibble(method = method, sample = smp, units = sp$tag, window = wname, country = country)
    runs <- c(runs, list(
      est_ppml(d %>% filter(country == "Russia"), I("A parallel", "Russia")),
      est_ppml(d %>% filter(country == "Ukraine"), I("A parallel", "Ukraine")),
      est_ppml(d, I("B triple", "Russia minus Ukraine"), triple = TRUE),
      est_war(d, I("C war control", "Russia")),
      est_share(d %>% filter(country == "Russia"), I("D shares", "Russia")),
      est_share(d %>% filter(country == "Ukraine"), I("D shares", "Ukraine")),
      est_share(d, I("D shares", "Russia minus Ukraine"), triple = TRUE)))
    r <- bind_rows(map(tail(runs, 7), "res"))
    cat(sprintf("%-9s %-12s %-26s", smp, wname, sp$tag),
        paste(sprintf("%s %s %+.3f (%.3f) pre %.2f", substr(r$method, 1, 1), substr(r$country, 1, 2), r$beta, r$se, r$pre_wald_p), collapse = " | "), "\n")
  }
}
res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es"))
stopifnot(nrow(res) == 3 * 3 * 3 * 7)
write_csv(res, file.path(TAB_DIR, "ru_ua_comparable.csv"))
write_csv(es, file.path(TAB_DIR, "ru_ua_comparable_es.csv"))
