# 71_robust_dualuse_2022.R: the main tests with the 2022 dual-use ban added to ban coverage (rule DU2, RB21;
# not pre-specified). Treatments, each end-2023 and z-scored across units (process_dualuse_2022.py):
#   ban         : main coverage (EU annexes; reproduces the main estimates)
#   union_broad : ban or dual-use, broad (any CN line of the HS code listed in the correlation table; upper bound)
#   union_narrow: ban or dual-use, narrow (HS codes listed as a whole)
#   du_broad    : dual-use alone (broad)
#   ban + added : ban and the coverage dual-use adds (union_broad - ban) in one model, both z-scored
# Units and outcome as the main designs: 35 WIPO fields (industry map main, product-name map; domestic inventions,
# official IPC, 2015-2025) and the 69 NACE industries. PPML, unit + year FE (fields also sector x year FE for the
# union), base 2021, SEs clustered by unit; RI (coverage permuted across units, R draws); event-study pre-test on
# 2015-2020 leads: clustered Wald and pairs cluster bootstrap-t (B draws).
# Output: empirics/03_main_robustness/tables/dualuse_2022.csv, dualuse_2022_es.csv (figure: script 72, fig87)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
B <- 499
R <- 1000
YRS <- 2015:2025
LEADS <- "^year::(201[5-9]|2020):z$"
SECTOR <- function(f) case_when(f <= 8 ~ 1L, f <= 13 ~ 2L, f <= 24 ~ 3L, f <= 32 ~ 4L, TRUE ~ 5L)

fdu <- read_csv(here("data", "processed", "dualuse_2022", "field_coverage_du.csv"), show_col_types = FALSE) %>% filter(year == 2023)
idu <- read_csv(here("data", "processed", "dualuse_2022", "industry_coverage_du.csv"), show_col_types = FALSE) %>% filter(year == 2023)
fp <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% transmute(unit = field, year, n = n_frac)
ipat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
ikeep <- ipat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
icov0 <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(west_imports > 0, nace3 %in% ikeep$nace3)
stopifnot(nrow(icov0) == 69)
ip <- ipat %>% filter(year %in% YRS) %>% transmute(unit = nace3, year, n = n)

build <- function(p, cov) {
  d <- expand_grid(unit = cov$unit, year = YRS) %>% left_join(p, by = c("unit", "year")) %>% mutate(n = replace_na(n, 0)) %>%
    inner_join(cov %>% mutate(added = cov_union_broad - coverage,
                              across(c(coverage, cov_union_broad, cov_union_narrow, du_broad, added), ~ as.numeric(scale(.)), .names = "z_{.col}")),
               by = "unit") %>% mutate(post = as.integer(year >= 2022), sector = SECTOR(unit))
  stopifnot(nrow(d) == nrow(cov) * length(YRS), !anyDuplicated(d[c("unit", "year")]))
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
est <- function(d, tr, units, fe = "unit + year", fe_lab = "unit + year") {
  d <- d %>% mutate(z = .data[[paste0("z_", tr)]])
  fp_ <- as.formula(paste("n ~ z:post |", fe)); fe_ <- as.formula(paste("n ~ i(year, z, ref = 2021) |", fe))
  mp <- fepois(fp_, data = d, cluster = ~unit); me <- fepois(fe_, data = d, cluster = ~unit)
  b <- coef(mp)[["z:post"]]
  u <- distinct(d, unit, sector, z)
  bs <- replicate(R, {
    pz <- if (fe_lab == "sector x year") u %>% group_by(sector) %>% mutate(z = sample(z)) %>% ungroup() else u %>% mutate(z = sample(z))
    dd <- d %>% select(-z) %>% inner_join(pz %>% select(unit, z), by = "unit")
    tryCatch(coef(fepois(fp_, data = dd))[["z:post"]], error = function(e) NA_real_)
  })
  res <- tibble(units = units, treatment = tr, fe = fe_lab, beta = b, se = se(mp)[[1]], p = pvalue(mp)[[1]],
                p_ri = mean(abs(bs) >= abs(b), na.rm = TRUE), pct = 100 * (exp(b) - 1),
                pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = boot_pre(fe_, d, me),
                sd_raw = sd(distinct(d, unit, .keep_all = TRUE)[[tr]]), n_units = n_distinct(d$unit))
  es <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(units = units, treatment = tr, fe = fe_lab)
  cat(sprintf("%-30s %-14s %-14s beta %6.3f (%.3f) p %.3f RI %.3f | pre: Wald %.3f boot %.3f\n", units, tr, fe_lab, b, res$se, res$p,
              res$p_ri, res$pre_wald_p, res$pre_boot_p))
  list(res = res, es = es)
}
joint <- function(d, units) {
  m <- fepois(n ~ z_coverage:post + z_added:post | unit + year, data = d, cluster = ~unit)
  tibble(units = units, treatment = c("ban (joint)", "added by dual-use (joint)"), fe = "unit + year",
         beta = unname(coef(m)), se = unname(se(m)), p = unname(pvalue(m)), pct = 100 * (exp(unname(coef(m))) - 1))
}

TRS <- c("coverage", "cov_union_broad", "cov_union_narrow", "du_broad")
runs <- list(); js <- list()
for (mp in c("industry", "text")) {
  lab <- ifelse(mp == "industry", "35 WIPO fields, industry map", "35 WIPO fields, product-name map")
  cv <- fdu %>% filter(map == mp) %>% transmute(unit = field, coverage, cov_union_broad, cov_union_narrow, du_broad)
  stopifnot(nrow(cv) == 35)
  d <- build(fp, cv)
  for (tr in TRS) runs[[length(runs) + 1]] <- est(d, tr, lab)
  for (tr in c("coverage", "cov_union_broad")) runs[[length(runs) + 1]] <- est(d, tr, lab, "unit + sector^year", "sector x year")
  js[[length(js) + 1]] <- joint(d, lab)
}
cv <- idu %>% filter(nace3 %in% icov0$nace3) %>% transmute(unit = nace3, coverage, cov_union_broad, cov_union_narrow, du_broad)
stopifnot(nrow(cv) == 69)
d <- build(ip, cv)
for (tr in TRS) runs[[length(runs) + 1]] <- est(d, tr, "69 NACE industries")
js[[length(js) + 1]] <- joint(d, "69 NACE industries")

res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es")); jt <- bind_rows(js)
stopifnot(nrow(res) == 16, nrow(jt) == 6)
main <- res %>% filter(units == "35 WIPO fields, industry map", treatment == "coverage", fe == "unit + year")
stopifnot(abs(main$beta - (-0.0962)) < 0.001)  # reproduces the main estimate (patents_official.csv)
write_csv(bind_rows(res, jt), file.path(TAB_DIR, "dualuse_2022.csv"))
write_csv(es, file.path(TAB_DIR, "dualuse_2022_es.csv"))
print(res %>% select(units, treatment, fe, beta, se, p, p_ri, pct, pre_wald_p, pre_boot_p) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
print(jt %>% mutate(across(where(is.double), ~ round(., 3))))
