# 69_robust_inventions_plus_um.R: the main field and industry tests on ALL Russian domestic technical patents,
# inventions + utility models (user request 26 Nov 2026), with heterogeneity by type.
# Outcomes per unit-year: inventions (main panels: grants by filing year, mass filers dropped), utility models
# (process_ru_um_panels.py: grants by filing year, one mass filer dropped), and their sum.
#   (1) PPML, unit + year FE, 2015-2025, Ban (end-2023 coverage, z-scored) x Post (2022+), base 2021, for each outcome;
#   (2) stacked by type (unit x type x year): unit x type + type x year FE, Ban x Post x type; Wald test of equal
#       effects across types (clustered by unit).
# Units: 35 WIPO fields (industry map main, product-name map) and the 69 NACE industries of script 41.
# Inference: SEs clustered by unit; RI (Ban permuted across units, R draws); event-study pre-tests (2015-2020 leads):
#     clustered Wald and pairs cluster bootstrap-t (B draws).
# Output: empirics/06_filings_and_types/tables/inventions_plus_um.csv, inventions_plus_um_es.csv, inventions_plus_um_types.csv
#         (figure: script 70, fig86)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
B <- 499
R <- 1000
YRS <- 2015:2025
LEADS <- "^year::(201[5-9]|2020):ban$"

fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(unit = field, map, coverage)
inv_f <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  transmute(unit = field, year, inv = n_frac)
um_f <- read_csv(here("data", "processed", "ru_um_panels", "ru_um_field_year.csv"), show_col_types = FALSE) %>%
  group_by(unit = field, year) %>% summarise(um = sum(n_frac), .groups = "drop")
ipat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
icov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE)
ikeep <- ipat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
icov <- icov %>% filter(west_imports > 0, nace3 %in% ikeep$nace3) %>% transmute(unit = nace3, coverage)
stopifnot(nrow(icov) == 69)
inv_i <- ipat %>% transmute(unit = nace3, year, inv = n)
um_i <- read_csv(here("data", "processed", "ru_um_panels", "ru_um_industry_year.csv"), show_col_types = FALSE) %>%
  transmute(unit = nace3, year, um = n)

build <- function(inv, um, cov) {
  d <- expand_grid(unit = cov$unit, year = YRS) %>% left_join(inv, by = c("unit", "year")) %>%
    left_join(um, by = c("unit", "year")) %>% mutate(across(c(inv, um), ~ replace_na(., 0)), sum = inv + um) %>%
    inner_join(cov %>% mutate(ban = as.numeric(scale(coverage))), by = "unit") %>% mutate(post = as.integer(year >= 2022))
  stopifnot(nrow(d) == nrow(cov) * length(YRS), !anyDuplicated(d[c("unit", "year")]), all(d$sum > 0))
  d
}
boot_pre <- function(f, d, m) {
  k <- grep(LEADS, names(coef(m))); b <- coef(m)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(m)[k, k], b)) / length(k)
  ul <- unique(d$unit); dl <- split(d, d$unit)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[as.character(s[i])]] %>% mutate(unit = i)))
    tryCatch({
      mb <- fepois(f, data = dd, cluster = ~unit); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(e) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}
ri <- function(f, d, b0) {
  u <- distinct(d, unit, ban)
  bs <- replicate(R, {
    dd <- d %>% select(-ban) %>% inner_join(u %>% mutate(ban = sample(ban)), by = "unit")
    tryCatch(coef(fepois(f, data = dd))[["ban:post"]], error = function(e) NA_real_)
  })
  mean(abs(bs) >= abs(b0), na.rm = TRUE)
}
est <- function(d, y, units) {
  d <- d %>% mutate(n = .data[[y]])
  fp <- n ~ ban:post | unit + year; fe <- n ~ i(year, ban, ref = 2021) | unit + year
  mp <- fepois(fp, data = d, cluster = ~unit); me <- fepois(fe, data = d, cluster = ~unit)
  b <- coef(mp)[["ban:post"]]
  res <- tibble(units = units, outcome = y, beta = b, se = se(mp)[[1]], p = pvalue(mp)[[1]], p_ri = ri(fp, d, b),
                pct = 100 * (exp(b) - 1), pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = boot_pre(fe, d, me),
                mean_n_2021 = mean(d$n[d$year == 2021]), share_of_sum_2021 = sum(d$n[d$year == 2021]) / sum(d$sum[d$year == 2021]),
                n_units = n_distinct(d$unit), nobs = nobs(mp))
  es <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(units = units, outcome = y)
  cat(sprintf("%-32s %-4s beta %6.3f (%.3f) p %.3f RI %.3f | pre: Wald %.3f boot %.3f | share %.2f\n", units, y, b, res$se,
              res$p, res$p_ri, res$pre_wald_p, res$pre_boot_p, res$share_of_sum_2021))
  list(res = res, es = es)
}
stacked <- function(d, units) {
  s <- d %>% select(unit, year, ban, post, inv, um) %>% pivot_longer(c(inv, um), names_to = "type", values_to = "n")
  m <- fepois(n ~ ban:post:i(type) | unit^type + type^year, data = s, cluster = ~unit)
  w <- wald(m, keep = "ban:post", print = FALSE)
  eq <- tryCatch({ v <- vcov(m); b <- coef(m); dlt <- b[1] - b[2]; z <- dlt / sqrt(v[1, 1] + v[2, 2] - 2 * v[1, 2]); 2 * pnorm(-abs(z)) },
                 error = function(e) NA_real_)
  tibble(units = units, type = sub(".*type::", "", names(coef(m))), beta = unname(coef(m)), se = unname(se(m)),
         p = unname(pvalue(m)), p_equal = eq)
}

runs <- list(); types <- list()
for (mp_ in c("industry", "text")) {
  cv <- fcov %>% filter(map == mp_) %>% select(unit, coverage); stopifnot(nrow(cv) == 35)
  lab <- ifelse(mp_ == "industry", "35 WIPO fields, industry map", "35 WIPO fields, product-name map")
  d <- build(inv_f, um_f, cv)
  for (y in c("inv", "um", "sum")) runs[[length(runs) + 1]] <- est(d, y, lab)
  types[[length(types) + 1]] <- stacked(d, lab)
}
d <- build(inv_i, um_i, icov)
for (y in c("inv", "um", "sum")) runs[[length(runs) + 1]] <- est(d, y, "69 NACE industries")
types[[length(types) + 1]] <- stacked(d, "69 NACE industries")

res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es")); ty <- bind_rows(types)
stopifnot(nrow(res) == 9, nrow(ty) == 6)
write_csv(res, file.path(TAB_DIR, "inventions_plus_um.csv"))
write_csv(es, file.path(TAB_DIR, "inventions_plus_um_es.csv"))
write_csv(ty, file.path(TAB_DIR, "inventions_plus_um_types.csv"))
print(res %>% select(units, outcome, beta, se, p, p_ri, pct, pre_wald_p, pre_boot_p, share_of_sum_2021) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
print(ty %>% mutate(across(where(is.double), ~ round(., 3))))
