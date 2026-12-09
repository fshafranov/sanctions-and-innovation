# 118_analyze_listing_event_study.R: do Western entity listings change the patenting of the listed Russian organisations?
# (EL1, 9 Dec 2026; user request, after Zhang, Liu and Liu 2026, who find more but lower-quality patents in Chinese
# fields exposed to the US Entity List). Exploratory, not pre-specified.
# Panel: data/processed/listed_holders/unit_year_panel.csv (process_listed_holders.py): organisation x filing year,
# domestic inventions; unit = all name variants of one listed organisation, else one normalised holder name.
# Sample: units with >= 3 inventions filed 2008-13; years 2008-2024 (2025 filings incomplete in the register);
# organisations listed without a known year ("undated", mostly SDN-only) are dropped.
# Treatment: L_i = first year on the US Entity List or SDN, EU or UK list. Units first listed after 2024 are not yet
# treated in the sample period and join the comparison group (cohort "never" below).
# Staggered PPML event study, Sun and Abraham (2021) interaction weights (fixest::sunab), relative years binned at -8
# and +2, base -1, clustered by unit:
#   E[P_it] = exp( a_i + d_{type(i),t} [+ g_{field(i),t}] + sum_{k != -1} b_k 1{t - L_i = k} )
#   A  comparison = never listed; holder type x year FE
#   B  A + main WIPO field (2008-13) x year FE
#   C  B, cohorts 2022-24 only
#   D  within ever-listed organisations: cohorts 2022-24 vs organisations first listed 2025-26; year FE
#   by group: B within one ownership group (state / JSC / private; rule HN2) or one holder type (firm / research /
#   university), comparison = never-listed units of the same group
# ATT = sunab aggregate over post periods. Pre-trend: Wald test that the aggregated leads k = -8..-2 are jointly zero,
# with the covariance of the cohort-specific leads aggregated by the same weights (share of treated observations of
# each cohort at k).
# Output: empirics/13_entity_listings/tables/listing_att.csv, listing_es.csv, listing_sample.csv
source(here::here("empirics", "common", "00_setup.R"))

u <- read_csv(here("data", "processed", "listed_holders", "unit_year_panel.csv"), show_col_types = FALSE) %>%
  filter(n_2008_13 >= 3, status != "undated", year <= 2024) %>%
  mutate(cohort = if_else(status == "dated" & list_year <= 2024, list_year, 10000),
         rel = if_else(cohort == 10000, -1000, pmax(pmin(year - cohort, 2), -8)))
samp <- u %>% filter(year == 2010) %>% count(htype, own, listed = cohort < 10000, cohort_2022_24 = cohort %in% 2022:2024)
write_csv(samp, file.path(TAB_DIR, "listing_sample.csv"))
print(samp, n = 40)

agg_wald <- function(m, dat) {
  V <- vcov(m); b <- m$coefficients[colnames(V)]
  nm <- grep("^rel::-[2-8]:cohort", names(b), value = TRUE)
  d <- tibble(nm = nm, k = as.integer(sub("rel::(-?\\d+):.*", "\\1", nm)), c = sub(".*cohort::", "", nm))
  if (!is.null(m$obs_selection$obsRemoved)) dat <- dat[m$obs_selection$obsRemoved, ]
  obs <- dat %>% count(k = rel, c = as.character(cohort), name = "w")
  d <- inner_join(d, obs, by = c("k", "c"))
  ks <- sort(unique(d$k)); A <- matrix(0, length(ks), length(b), dimnames = list(ks, names(b)))
  for (i in seq_along(ks)) { s <- d[d$k == ks[i], ]; A[i, s$nm] <- s$w / sum(s$w) }
  ba <- A %*% b; st <- drop(t(ba) %*% solve(A %*% V %*% t(A)) %*% ba)
  pchisq(st, length(ks), lower.tail = FALSE)
}
fit <- function(d, fe, spec, group = "all") {
  m <- fepois(as.formula(paste("pat ~ sunab(cohort, rel) |", fe)), d, cluster = ~unit)
  at <- summary(m, agg = "ATT")$coeftable["ATT", ]
  list(att = tibble(spec = spec, group = group, att = at[[1]], se = at[[2]], pre_wald_p = agg_wald(m, d),
                    treated = n_distinct(d$unit[d$cohort < 10000]), comparison = n_distinct(d$unit[d$cohort == 10000]),
                    n = nobs(m)),
       es = as_tibble(iplot(m, only.params = TRUE)$prms) %>% transmute(rel = x, estimate, ci_low, ci_high, spec = spec, group = group))
}
FE_A <- "unit + htype^year"; FE_B <- "unit + htype^year + main_field^year"
uD <- u %>% filter(status == "dated", list_year >= 2022) %>%
  mutate(cohort = if_else(list_year > 2024, 10000, list_year), rel = if_else(cohort == 10000, -1000, pmax(pmin(year - cohort, 2), -8)))
res <- list(fit(u, FE_A, "A: vs never listed"), fit(u, FE_B, "B: A + field x year FE"),
            fit(u %>% filter(cohort %in% c(2022:2024, 10000)), FE_B, "C: B, cohorts 2022-24"),
            fit(uD, "unit + year", "D: listed 2022-24 vs listed 2025-26"))
for (g in c("state", "jsc", "private")) res[[length(res) + 1]] <- fit(u %>% filter(own == g), FE_B, "B by ownership", g)
for (g in c("firm", "research", "university")) {
  dg <- u %>% filter(htype == g)
  if (n_distinct(dg$unit[dg$cohort < 10000]) >= 10) res[[length(res) + 1]] <- fit(dg, "unit + main_field^year", "B by holder type", g)
  else cat(sprintf("holder type %s: only %d listed units, not estimated\n", g, n_distinct(dg$unit[dg$cohort < 10000])))
}
att <- map_dfr(res, "att"); es <- map_dfr(res, "es")
write_csv(att, file.path(TAB_DIR, "listing_att.csv")); write_csv(es, file.path(TAB_DIR, "listing_es.csv"))
print(att %>% mutate(across(where(is.double), ~ round(., 3))), n = 20)
