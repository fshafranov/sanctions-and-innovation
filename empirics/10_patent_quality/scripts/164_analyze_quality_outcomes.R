# 164_analyze_quality_outcomes.R: the main field design (Total supplier export-ban coverage in 2023Q1, three maps) with
# quality-weighted patent counts as outcomes (18 Dec 2026; user request: run the "next step" of the 28 Nov quality note,
# i.e. does the ban effect hold for cited / top-decile patents or only for marginal ones; motivated by Chinese evidence of
# more but lower-quality patents). All fields and without the health fields 13-16 (memory: health drives the result).
#
# Outcomes (data/processed/patent_quality/field_year_quality.csv, process_patent_quality.py; fractional field weights as
# the main count panel, n equals the main n_frac):
#   n          all domestic invention patents (the main outcome; 2015-2025, and 2015-2023 as the citation window)
#   q_cited    patents with at least one forward citation within 3 years of filing
#   q_top10    patents in the top decile of 3-year citations within filing year x first field (with many zeros nearly
#              equal to q_cited before 2019)
#   q_cit3     sum of 3-year forward citations;  q_cit3x  the same without self-citations
#   q_npl      patents citing scientific (non-patent) literature;  q_newcomb  patents with a new IPC-subclass pair
#   Citation outcomes exist for filings to 2023 only (3-year window), so their panel is 2015-2023 (post = 2022, 2023).
#
# Two specifications for each quality outcome Q (PPML, field and year FE, SEs clustered by field):
#   count: E[Q_ft] = exp(alpha_f + gamma_t + beta Cov_f post_t)
#   share: E[Q_ft] = exp(alpha_f + gamma_t + beta Cov_f post_t + log n_ft)      (n_ft as exposure, coefficient 1)
#          beta = effect on the quality share Q/n, i.e. on the count of quality patents relative to all patents.
#   Event studies replace beta Cov_f post_t by sum_{s != 2021} beta_s Cov_f 1[t = s].
# Pre-trend: leads 2015-2020 jointly zero, pairs cluster bootstrap-t (499 draws, as 145) and plain Wald.
# Dose: field_sanctioner_coverage_2023q1.csv, manuf, export, supplier weighting, Total; z-scored across the fields of
#   the sample (per SD), as in 145 (all fields) and 156 (re-standardised in the sample without health).
# Output: empirics/10_patent_quality/tables/quality_outcomes.csv, quality_outcomes_es.csv (figure: 165)
source(here::here("empirics", "common", "00_setup.R"))
MAPS <- c("industry", "text", "alp")
HEALTH <- 13:16

q <- read_csv(here("data", "processed", "patent_quality", "field_year_quality.csv"), show_col_types = FALSE) %>%
  rename(field = unit) %>% filter(year %in% 2015:2025)
stopifnot(n_distinct(q$field) == 35, nrow(q) == 35 * 11)
cov <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "supplier", sanctioner == "Total") %>% select(map, field, coverage)

OUT <- tribble(
  ~outcome,    ~label,                                   ~last,
  "n",         "All patents, 2015-25 (main)",            2025,
  "n",         "All patents, 2015-23",                   2023,
  "q_cited",   "Cited patents (3 years)",                2023,
  "q_top10",   "Top-decile cited patents",               2023,
  "q_cit3",    "Forward citations (3 years)",            2023,
  "q_cit3x",   "Forward citations, no self-citations",   2023,
  "q_npl",     "Science-linked patents",                 2025,
  "q_newcomb", "Patents with a new subclass pair",       2025)
SAMPLES <- list("all fields" = function(d) d, "without health (fields 13-16)" = function(d) filter(d, !field %in% HEALTH))

set.seed(20261218)
B <- 499
LEADS <- "^year::(201[5-9]|2020):ban$"
fit <- function(d, es, share) {
  rhs <- if (es) "i(year, ban, ref = 2021)" else "ban:post"
  fepois(as.formula(paste("y ~", rhs, "| field + year")), data = d, cluster = ~field,
         offset = if (share) ~log(n) else NULL)
}
boot_pre <- function(d, share) {   # resample fields, Wald of (b* - b) with the bootstrap vcov; p = share >= observed
  e <- fit(d, TRUE, share); k <- grep(LEADS, names(coef(e))); b <- coef(e)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k)
  dl <- split(d, d$field); ul <- names(dl)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[s[i]]] %>% mutate(field = i)))
    tryCatch({
      mb <- fit(dd, TRUE, share); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(err) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}

res <- list(); es <- list()
for (sm in names(SAMPLES)) for (mp in MAPS) for (i in seq_len(nrow(OUT))) for (share in c(FALSE, TRUE)) {
  o <- OUT[i, ]
  if (share && o$outcome == "n") next
  cv <- SAMPLES[[sm]](cov %>% filter(map == mp)) %>% mutate(ban = as.numeric(scale(coverage)))
  d <- q %>% filter(year <= o$last) %>% transmute(field, year, n, y = .data[[o$outcome]], post = as.integer(year >= 2022)) %>%
    inner_join(cv %>% select(field, ban), by = "field")
  m <- fit(d, FALSE, share); me <- fit(d, TRUE, share)
  spec <- if (share) "share" else "count"
  res[[length(res) + 1]] <- tibble(sample = sm, map = mp, outcome = o$outcome, label = o$label, spec = spec,
    years = paste0("2015-", o$last), beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
    pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = boot_pre(d, share),
    share_2021 = sum(d$y[d$year == 2021]) / sum(d$n[d$year == 2021]), n_fields = n_distinct(d$field), nobs = nobs(m))
  es[[length(es) + 1]] <- broom::tidy(me) %>%
    transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>%
    mutate(sample = sm, map = mp, outcome = o$outcome, label = o$label, spec = spec)
  message(sm, " | ", mp, " | ", o$label, " | ", spec)
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "quality_outcomes.csv"))
write_csv(es, file.path(TAB_DIR, "quality_outcomes_es.csv"))
print(res %>% select(-nobs) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
