# 91_explore_priority2030.R: did the "Priority 2030" university programme drive the post-2021 growth of university
# patents? (P1, 28 Nov 2026; user request after the question why bio and other low-coverage fields grew.) No bootstrap.
# Units: universities holding Russian domestic invention patents (process_priority2030_match.py); participants =
# current programme list (no entry year; treated from 2021: decree 13 May 2021, applications June 2021, selection
# Sep-Oct 2021). Sample: units with >= 5 patents filed 2015-2019 and >= 1 filed 2020-2021 (drops name variants that
# stopped before the programme; renamed and merged participants are joined to their predecessors in processing).
# 1. Patents per university and year 2015-2025 (grants by filing year; 2024-25 grants so far), PPML, unit + year FE,
#    participant x year, base 2020; pooled post = 2021-2025; SEs clustered by university; pre-test = clustered Wald
#    on 2015-2019. Outcomes: all patents, patents in fields with ban coverage below / above the median (industry map,
#    fractional over fields).
# 2. Patent-level quality (OLS, unit + year FE, participant x post): forward citations within 3 years (filings to
#    2022), cites scientific literature, inventors, IPC subclasses.
# Output: empirics/08_what_grew_and_why/tables/p2030_totals.csv, p2030_es.csv, p2030_pooled.csv, p2030_quality.csv (figure: 92)
source(here::here("empirics", "common", "00_setup.R"))
u <- read_csv(here("data", "processed", "priority2030", "university_patents.csv"), show_col_types = FALSE,
              col_types = cols(fields = col_character(), p_group = col_character())) %>% filter(named)
fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023, map == "industry") %>% select(field, coverage)
stopifnot(nrow(fcov) == 35)
med <- median(fcov$coverage)
# fractional field split: share of each patent in low-coverage fields
fl <- u %>% select(reg_no, fields) %>% filter(!is.na(fields)) %>% separate_rows(fields, sep = "\\|") %>%
  mutate(field = as.integer(fields)) %>% left_join(fcov, by = "field") %>% group_by(reg_no) %>%
  summarise(low = mean(coverage < med), .groups = "drop")
u <- u %>% left_join(fl, by = "reg_no") %>% mutate(low = replace_na(low, 0), high = 1 - low)

act <- u %>% group_by(unit) %>% summarise(pre = sum(between(app_year, 2015, 2019)), mid = sum(between(app_year, 2020, 2021)))
keep <- act %>% filter(pre >= 5, mid >= 1) %>% pull(unit)
pan <- u %>% filter(unit %in% keep, between(app_year, 2015, 2025)) %>%
  group_by(unit, participant, app_year) %>% summarise(all = n(), low = sum(low), high = sum(high), .groups = "drop") %>%
  complete(nesting(unit, participant), app_year = 2015:2025, fill = list(all = 0, low = 0, high = 0)) %>%
  mutate(P = as.integer(participant), post = as.integer(app_year >= 2021))
stopifnot(!anyDuplicated(pan[c("unit", "app_year")]), nrow(pan) == length(keep) * 11)
cat(sprintf("universities: %d (participants %d); patents 2015-2025: %d\n", length(keep), n_distinct(pan$unit[pan$P == 1]), sum(pan$all)))

pan %>% group_by(participant, app_year) %>% summarise(across(c(all, low, high), sum), units = n(), .groups = "drop") %>%
  write_csv(file.path(TAB_DIR, "p2030_totals.csv")) %>% print(n = Inf)

es <- list(); po <- list()
for (y in c("all", "low", "high")) {
  me <- fepois(as.formula(paste(y, "~ i(app_year, P, ref = 2020) | unit + app_year")), pan, cluster = ~unit)
  mp <- fepois(as.formula(paste(y, "~ P:post | unit + app_year")), pan, cluster = ~unit)
  b <- coef(mp)[["P:post"]]
  po[[y]] <- tibble(outcome = y, beta = b, se = se(mp)[["P:post"]], p = pvalue(mp)[["P:post"]], pct = 100 * (exp(b) - 1),
                    pre_wald_p = wald(me, keep = "app_year::(2015|2016|2017|2018|2019):P", print = FALSE)$p, nobs = nobs(mp))
  es[[y]] <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2020L, beta = 0, se = 0)) %>% mutate(outcome = y)
}
po <- bind_rows(po); es <- bind_rows(es)
write_csv(po, file.path(TAB_DIR, "p2030_pooled.csv")); write_csv(es, file.path(TAB_DIR, "p2030_es.csv"))
print(po %>% mutate(across(where(is.double), ~ signif(., 3))), width = Inf)

# 2. quality, patent level
pq <- u %>% filter(unit %in% keep, between(app_year, 2015, 2025)) %>% mutate(P = as.integer(participant), post = as.integer(app_year >= 2021))
Q <- c(fwd3 = "fwd3", npl_any = "npl_any", team = "team", scope = "scope")
qu <- map_dfr(names(Q), function(v) {
  d <- pq %>% filter(!is.na(.data[[v]]), if (v == "fwd3") app_year <= 2022 else TRUE)
  m <- feols(as.formula(paste(v, "~ P:post | unit + app_year")), d, cluster = ~unit)
  tibble(measure = v, beta = coef(m)[["P:post"]], se = se(m)[["P:post"]], p = pvalue(m)[["P:post"]],
         mean_pre_participants = mean(d[[v]][d$P == 1 & d$app_year <= 2020]), nobs = nobs(m))
})
write_csv(qu, file.path(TAB_DIR, "p2030_quality.csv"))
print(qu %>% mutate(across(where(is.double), ~ signif(., 3))), width = Inf)
