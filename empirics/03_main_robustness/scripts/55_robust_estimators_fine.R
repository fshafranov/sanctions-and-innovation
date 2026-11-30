# 55_robust_estimators_fine.R: the estimator comparison of 54 (RB19) at finer levels (RB20, user request 26 Nov 2026):
#   IPC subclasses (>= 10 patents/yr on average in 2015-21, as script 27), coverage from the industry map (blue) and the
#   product-name map (orange), subclass + year FE; and the 69 NACE industry groups with industry + year FE (user, 26 Nov:
#   plain industry run, not within divisions; the within-division variant is in 41). Finer industries (NACE 4-digit
#   classes) are not possible: the Dorner-Harhoff tables that assign patents to industries stop at 3 digits.
# Estimators: PPML on counts (main), OLS on the count level, OLS on log(n) (no zeros in these samples). Coverage end-2023
# z-scored on the estimation units; SE clustered by subclass / industry; pre-trend: joint test of 2015-2020 by pairs
# cluster bootstrap-t (499 draws) and plain Wald.
# Output: empirics/03_main_robustness/tables/estimators_fine.csv, estimators_fine_es.csv (figure: 56_explore_estimators_fine_figure.R,
# separate so that figure changes do not re-run the bootstrap)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
B <- 499
YEARS <- 2015:2025
PRE <- "^year::(201[5-9]|2020):ban_z$"
ESTIMATORS <- c("PPML, count (main)", "OLS, count level", "OLS, log(n)")

# Panels ------------------------------------------------------------------------------------------------------
spat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(subclass, year = YEARS, fill = list(n_frac = 0, n_first = 0))
keep <- spat %>% filter(year <= 2021) %>% group_by(subclass) %>% summarise(avg = mean(n_frac)) %>% filter(avg >= 10) %>% pull(subclass)
scov <- read_csv(here("data", "processed", "map_variants", "subclass_coverage_maps.csv"), show_col_types = FALSE) %>%
  filter(subclass %in% keep, !is.na(field))
sub_panel <- function(mp) spat %>%
  inner_join(scov %>% filter(map == mp) %>% transmute(subclass, ban_z = as.numeric(scale(coverage))), by = "subclass") %>%
  mutate(unit = subclass, y = n_frac, post = as.integer(year >= 2022), group = "all")
ind <- read_csv(here("data", "processed", "final_panels", "industry_panel.csv"), show_col_types = FALSE) %>%
  filter(main_sample == 1) %>% mutate(unit = nace3, y = n, group = "all")
PANELS <- list("IPC subclasses, industry map" = sub_panel("industry"),
               "IPC subclasses, product-name map" = sub_panel("text"),
               "NACE industries" = ind)
FE <- c("IPC subclasses, industry map" = "unit + year", "IPC subclasses, product-name map" = "unit + year",
        "NACE industries" = "unit + year")

fit <- function(d, est, rhs, fe) {
  stopifnot(all(d$y > 0))   # no zeros: plain log
  d$ly <- log(d$y)
  f <- as.formula(paste(if (est == "OLS, log(n)") "ly" else "y", "~", rhs, "|", fe))
  if (est == "PPML, count (main)") fepois(f, data = d, cluster = ~unit) else feols(f, data = d, cluster = ~unit)
}
boot_pre <- function(d, est, fe) {   # as in 54: resample units, Wald of (b* - b), p = share >= observed
  e <- fit(d, est, "i(year, ban_z, ref = 2021)", fe)
  k <- grep(PRE, names(coef(e))); b <- coef(e)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k)
  ul <- unique(d$unit); dl <- split(d, d$unit)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[as.character(s[i])]] %>% mutate(unit = i)))
    tryCatch({
      mb <- fit(dd, est, "i(year, ban_z, ref = 2021)", fe); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(err) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}

res <- list(); es <- list()
for (pn in names(PANELS)) for (est in ESTIMATORS) {
  d <- PANELS[[pn]]; fe <- FE[[pn]]
  m <- fit(d, est, "ban_z:post", fe)
  e <- fit(d, est, "i(year, ban_z, ref = 2021)", fe)
  ct <- coeftable(e)
  res[[length(res) + 1]] <- tibble(panel = pn, estimator = est, beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                   pre_wald_p = wald(e, keep = "year::(201[5-9]|2020)", print = FALSE)$p,
                                   pre_boot_p = boot_pre(d, est, fe), units = n_distinct(d$unit),
                                   mean_y_2021 = mean(d$y[d$year == 2021]), n = nobs(m))
  es[[length(es) + 1]] <- tibble(panel = pn, estimator = est, year = as.integer(str_extract(rownames(ct), "\\d{4}")),
                                 beta = ct[, 1], se = ct[, 2]) %>%
    bind_rows(tibble(panel = pn, estimator = est, year = 2021L, beta = 0, se = 0))
  cat(pn, "|", est, "done\n")
}
res <- bind_rows(res) %>% mutate(pct = ifelse(estimator == "OLS, count level", 100 * beta / mean_y_2021, 100 * (exp(beta) - 1)))
es <- bind_rows(es) %>% mutate(estimator = factor(estimator, levels = ESTIMATORS))
write_csv(res, file.path(TAB_DIR, "estimators_fine.csv"))
write_csv(es, file.path(TAB_DIR, "estimators_fine_es.csv"))
print(res %>% select(panel, estimator, beta, se, p, pre_boot_p, pre_wald_p, n) %>% mutate(across(where(is.numeric), ~ round(., 4))), width = 200)

