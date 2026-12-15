# 145_analyze_main_total_supplier.R: the main field design with the new main dose (14 Dec 2026, user): Total supplier
# export-ban coverage in force in 2023Q1, on the three maps; with the EU list including Annex VII Part B and Annex II
# (rules B6, B7). Variant: Total supplier at end-2023 (rule DOSE variant). No list weighting (user, 14 Dec 2026).
# US and EU separately (user, 14 Dec 2026: "us, eu,
# total"): the same supplier formula with G = US or G = EU (each group's own bans on its own sales, over the field's
# imports from the whole coalition), 2023Q1, each z-scored on its own; they add up to Total with UK and Other.
#
# Dose (field_sanctioner_coverage_2023q1.csv, process_sanctioner_coverage.py, rules V2 and V6):
#   Cov_f = sum_p w_pf sum_{c in Total} M_cp b_cp / sum_p w_pf sum_{c in C} M_cp
#   M_cp = Russia's 2019-21 imports of product p (HS 2007, chapters 28-97) from coalition member c, b_cp = share of p
#   that c bans for export (day-weighted over 1 Jan - 31 Mar 2023), w_pf = map weight; Total = US, EU, UK, Japan,
#   South Korea, Taiwan; C = the whole coalition (unparsed members ban nothing but stay in the denominator).
#   z-scored across the 35 fields (per SD).
#
# Design as script 25 (pre-registered) and 141: PPML, domestic invention patents with official IPC, fractional counts,
# field and year FE, 2015-2025, SEs clustered by field:
#   E[P_ft] = exp(alpha_f + gamma_t + beta Cov_f post_t)                          (pooled, post = 2022 on)
#   E[P_ft] = exp(alpha_f + gamma_t + sum_{s != 2021} beta_s Cov_f 1[t = s])      (event study, base 2021)
# Pre-trend: joint test that the leads 2015-2020 are zero, pairs cluster bootstrap-t (499 draws, as 141) and plain Wald.
# Output: empirics/02_main_design/tables/main_total_supplier.csv, main_total_supplier_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")

fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(field, year, y = n_frac, post = as.integer(year >= 2022))
q1 <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE)
ye <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage.csv"), show_col_types = FALSE) %>%
  filter(date == "2023-12-31")
pick <- function(d, w, s) d %>% filter(sample == "manuf", flow == "export", weighting == w, sanctioner == s) %>%
  select(map, field, coverage)
DOSES <- list(
  "Total supplier, 2023Q1 (main)" = pick(q1, "supplier", "Total"),
  "EU supplier, 2023Q1" = pick(q1, "supplier", "EU"),
  "US supplier, 2023Q1" = pick(q1, "supplier", "US"),
  "Total supplier, end-2023" = pick(ye, "supplier", "Total"))
cov <- bind_rows(DOSES, .id = "dose") %>% group_by(dose, map) %>% mutate(ban = as.numeric(scale(coverage))) %>% ungroup()

set.seed(20261214)
B <- 499
boot_pre <- function(d) {   # resample fields, Wald of (b* - b) with the bootstrap-sample vcov; p = share >= observed
  f <- y ~ i(year, ban, ref = 2021) | field + year
  e <- fepois(f, data = d, cluster = ~field)
  k <- grep("^year::(201[5-9]|2020):ban$", names(coef(e))); b <- coef(e)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k)
  dl <- split(d, d$field); ul <- names(dl)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[s[i]]] %>% mutate(field = i)))
    tryCatch({
      mb <- fepois(f, data = dd, cluster = ~field); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(err) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}

res <- list(); es <- list()
for (ds in names(DOSES)) for (mp in MAPS) {
  d <- fpan %>% inner_join(cov %>% filter(dose == ds, map == mp) %>% select(field, ban, coverage), by = "field")
  m <- fepois(y ~ ban:post | field + year, data = d, cluster = ~field)
  me <- fepois(y ~ i(year, ban, ref = 2021) | field + year, data = d, cluster = ~field)
  res[[length(res) + 1]] <- tibble(dose = ds, map = mp, beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                   pre_wald_p = wald(me, keep = "^year::(201[5-9]|2020):ban$", print = FALSE)$p,
                                   pre_boot_p = boot_pre(d), mean_cov = mean(distinct(d, field, coverage)$coverage),
                                   sd_cov = sd(distinct(d, field, coverage)$coverage), n = nobs(m))
  es[[length(es) + 1]] <- broom::tidy(me) %>%
    transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(dose = ds, map = mp)
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "main_total_supplier.csv"))
write_csv(es, file.path(TAB_DIR, "main_total_supplier_es.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
print(cov %>% select(dose, map, field, coverage) %>% pivot_wider(names_from = dose, values_from = coverage) %>%
        group_by(map) %>% summarise(corr_us_eu = cor(`US supplier, 2023Q1`, `EU supplier, 2023Q1`),
                                    corr_us_total = cor(`US supplier, 2023Q1`, `Total supplier, 2023Q1 (main)`)))
