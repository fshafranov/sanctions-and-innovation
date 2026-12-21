# 166_analyze_input_relevant_patents.R: the main field design with clinical methods taken out of the outcome (rule
# PT1, 21 Dec 2026; user request after the health decomposition: rerun the main design without clinical methods).
# Clinical methods (treatment, surgery, diagnosis of patients; patentable in Russia, excluded at the EPO by EPC Art.
# 53(c)) carry about half of the post-2022 rise in the health fields and need no imported product, so they lie outside
# the import-cut mechanism. Classification: process_patent_types.py (titles, HT1 classifier, medical IPC context);
# precision 0.96, recall 0.92 against 260 hand-labelled test titles (check_patent_type_labels.py).
#
# Outcomes (fractional domestic invention patents, official IPC, field x filing year; ru_domestic_field_year_types.csv):
#   all             every patent (= the main outcome of 145; reproduces its estimate, asserted)
#   input           all minus clinical methods (treatment and diagnosis)                        <- PT1 main
#   input, strict   all minus clinical treatment only (diagnosis kept)
#   input, broad    all minus every medical-context method that is not a production process (upper bound on clinical)
#   clinical        clinical methods only
# Dose: Total supplier export-ban coverage in 2023Q1 (DOSE2), three maps, z-scored over all 35 fields (also in the
#   sample without health, so coefficients are per SD of the same dose).
# Samples: all 35 fields; without the health fields 13-16.
# Design as 145: PPML, field and year FE, 2015-2025, SEs clustered by field:
#   E[P_ft] = exp(alpha_f + gamma_t + beta Cov_f post_t)                          (pooled, post = 2022 on)
#   E[P_ft] = exp(alpha_f + gamma_t + sum_{s != 2021} beta_s Cov_f 1[t = s])      (event study, base 2021)
# Pre-trend: joint test that the leads 2015-2020 are zero, pairs cluster bootstrap-t (499 draws, as 145) and plain Wald.
# Output: empirics/02_main_design/tables/input_relevant.csv, input_relevant_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")
HEALTH <- 13:16
OUTCOMES <- c("all" = "n_all", "input" = "n_input", "input, strict" = "n_input_strict",
              "input, broad" = "n_input_broad", "clinical" = "n_clinical")

pan <- read_csv(here("data", "processed", "patent_types", "ru_domestic_field_year_types.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS) %>%
  mutate(across(starts_with("n_"), ~ replace_na(., 0)), post = as.integer(year >= 2022))
stopifnot(nrow(pan) == 35 * length(YEARS))
cov <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", flow == "export", weighting == "supplier", sanctioner == "Total") %>%
  group_by(map) %>% mutate(ban = as.numeric(scale(coverage))) %>% ungroup() %>% select(map, field, ban)
stopifnot(nrow(cov) == 3 * 35)

set.seed(20261221)
B <- 499
boot_pre <- function(d) {   # as 145: resample fields, Wald of (b* - b) with the bootstrap-sample vcov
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
for (smp in c("all 35 fields", "without health fields 13-16")) for (oc in names(OUTCOMES)) for (mp in MAPS) {
  d <- pan %>% transmute(field, year, post, y = .data[[OUTCOMES[[oc]]]]) %>%
    inner_join(cov %>% filter(map == mp) %>% select(field, ban), by = "field")
  if (smp != "all 35 fields") d <- d %>% filter(!field %in% HEALTH)
  m <- fepois(y ~ ban:post | field + year, data = d, cluster = ~field)
  me <- fepois(y ~ i(year, ban, ref = 2021) | field + year, data = d, cluster = ~field)
  pre <- d %>% filter(year <= 2021) %>% summarise(y = sum(y) / n_distinct(year))
  post <- d %>% filter(year >= 2022, year <= 2024) %>% summarise(y = sum(y) / n_distinct(year))
  res[[length(res) + 1]] <- tibble(sample = smp, outcome = oc, map = mp, beta = coef(m)[[1]], se = se(m)[[1]],
                                   p = pvalue(m)[[1]],
                                   pre_wald_p = wald(me, keep = "^year::(201[5-9]|2020):ban$", print = FALSE)$p,
                                   pre_boot_p = boot_pre(d), n_fields = n_distinct(d$field), n = nobs(m),
                                   patents_per_year_2015_21 = pre$y, patents_per_year_2022_24 = post$y)
  es[[length(es) + 1]] <- broom::tidy(me) %>%
    transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(sample = smp, outcome = oc, map = mp)
}
res <- bind_rows(res); es <- bind_rows(es)

# the "all" outcome on all 35 fields must reproduce the main estimate of 145
m145 <- read_csv(file.path(TAB_DIR, "main_total_supplier.csv"), show_col_types = FALSE) %>%
  filter(dose == "Total supplier, 2023Q1 (main)") %>% select(map, beta145 = beta)
chk <- res %>% filter(sample == "all 35 fields", outcome == "all") %>% inner_join(m145, by = "map")
stopifnot(nrow(chk) == 3, max(abs(chk$beta - chk$beta145)) < 1e-6)

write_csv(res, file.path(TAB_DIR, "input_relevant.csv"))
write_csv(es, file.path(TAB_DIR, "input_relevant_es.csv"))
print(res %>% select(sample, outcome, map, beta, se, p, pre_wald_p, pre_boot_p) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
