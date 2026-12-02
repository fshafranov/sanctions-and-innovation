# 112_robust_isic4_spillovers.R: industry counterpart of the subclass "own vs rest of field" check of script 34 (SP4,
# 2 Dec 2026; user request), on ISIC Rev. 4 four-digit manufacturing classes (process_isic4_panel.py; patents assigned
# to classes with the Lybbert-Zolas ALP crosswalk, the only patent-industry table at four digits).
# Sample: classes with Western imports and >= 10 patents a year in 2015-19 (as the 3-digit industry design), 2015-2025.
# Model: n_it = exp(b * Own_i x Post + g * Rest_i x Post + class FE + year FE), PPML; Own and Rest in units of 10 pp of
#   coverage (as script 34). Rest = import-weighted coverage of the other classes in the class's ISIC 3-digit group
#   (classes without a sibling dropped) or 2-digit division. Also own coverage alone with class + group x year and
#   class + division x year FE (within-group comparisons). OLS on log(1 + n) alongside. SEs clustered by class.
#   Pre-trends: Wald test of the 2015-2020 leads in the event-study version (base 2021; plain Wald, few clusters).
# Output: empirics/07_spillovers/tables/isic4_spillovers.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
P <- here("data", "processed", "isic4_panel")
pat <- read_csv(file.path(P, "isic4_year_patents.csv"), show_col_types = FALSE, col_types = cols(isic4 = "c"))
cov <- read_csv(file.path(P, "isic4_ban_coverage.csv"), show_col_types = FALSE,
                col_types = cols(isic4 = "c", group3 = "c", division = "c"))
keep <- pat %>% filter(between(year, 2015, 2019)) %>% group_by(isic4) %>% summarise(m = mean(n)) %>% filter(m >= 10)
d0 <- pat %>% filter(year %in% YEARS, isic4 %in% keep$isic4) %>% complete(isic4, year = YEARS, fill = list(n = 0)) %>%
  inner_join(cov, by = "isic4") %>%
  mutate(post = as.integer(year >= 2022), own = 10 * coverage, rg = 10 * rest_group, rd = 10 * rest_division,
         ly = log1p(n))
stopifnot(!anyDuplicated(d0[c("isic4", "year")]))
cat("classes:", n_distinct(d0$isic4), "| with a sibling in the 3-digit group:", n_distinct(d0$isic4[!is.na(d0$rg)]), "\n")

fit <- function(fml, d, est) if (est == "PPML") fepois(fml, data = d, cluster = ~isic4) else feols(fml, data = d, cluster = ~isic4)
lead_p <- function(rhs_es, fe, d, est, lhs) {
  m <- fit(as.formula(paste(lhs, "~", rhs_es, "|", fe)), d, est)
  wald(m, keep = "^year::20(1[5-9]|20):", print = FALSE)$p
}
SPECS <- list(
  list(spec = "own only", rhs = "own:post", es = "i(year, own, ref = 2021)", fe = "isic4 + year", sub = function(d) d),
  list(spec = "own + rest of 3-digit group", rhs = "own:post + rg:post", es = "i(year, own, ref = 2021) + i(year, rg, ref = 2021)",
       fe = "isic4 + year", sub = function(d) filter(d, !is.na(rg))),
  list(spec = "own + rest of division", rhs = "own:post + rd:post", es = "i(year, own, ref = 2021) + i(year, rd, ref = 2021)",
       fe = "isic4 + year", sub = function(d) filter(d, !is.na(rd))),
  list(spec = "own only, group x year FE", rhs = "own:post", es = NA, fe = "isic4 + group3^year", sub = function(d) d),
  list(spec = "own only, division x year FE", rhs = "own:post", es = NA, fe = "isic4 + division^year", sub = function(d) d))
res <- map_dfr(SPECS, function(s) map_dfr(c("PPML", "OLS log(1+n)"), function(est) {
  d <- s$sub(d0); lhs <- if (est == "PPML") "n" else "ly"
  m <- fit(as.formula(paste(lhs, "~", s$rhs, "|", s$fe)), d, est)
  pre <- if (is.na(s$es)) NA_real_ else lead_p(s$es, s$fe, d, est, lhs)
  broom::tidy(m) %>% transmute(spec = s$spec, estimator = est, term = gsub("post:|:post", "", term), beta = estimate,
                               se = std.error, p = p.value, pre_wald_p_all_leads = pre, n_classes = n_distinct(d$isic4))
}))
res <- res %>% mutate(term = recode(term, own = "own coverage", rg = "rest of 3-digit group", rd = "rest of division"))
write_csv(res, file.path(TAB_DIR, "isic4_spillovers.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
