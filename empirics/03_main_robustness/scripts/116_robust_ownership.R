# 116_robust_ownership.R: the main field result by holder type and by ownership read from the holder's legal form (OW1,
# 9 Dec 2026; user request: state-owned vs other holders, firms and universities separately).
# Panel: data/processed/holder_ownership/ru_domestic_field_year_ownership.csv (process_holder_ownership.py), the
# official field panel split by the first holder's type and ownership (rule HN2); sums to the main panel exactly.
# Spec as the pre-registered test (25_analyze_patents_official.R): 35 WIPO fields, 2015-2025, n_frac, Ban_f = end-2023
# EU coverage (manuf, eu2022) z-scored, clustered by field; all three maps: industry (main), product-name and ALP
# (Lybbert-Zolas; field_ban_coverage_alp.csv from process_alp_map.py).
# Groups g: by type (university, research institute, firm, individual), firms by ownership (state, JSC, private), and
# ownership across organisations (state, JSC, private). For each g, a separate regression:
#   (1) E[P_gft] = exp( a_f + d_t + b_g Ban_f x Post_t )                                    Post_t = 1{t >= 2022}
#   (2) E[P_gft] = exp( a_f + d_{s(f),t} + b_g Ban_f x Post_t )                             sector x year FE
#   (3) as (1) without the map's least-covered quartile of fields (Q1, as 104_robust_three_maps.R)
#   (4) E[P_gft] = exp( a_f + d_t + sum_{t != 2021} b_gt Ban_f x 1{year = t} )              event study
# Pre-trend: joint test b_g2015 = ... = b_g2020 = 0, cluster Wald and pairs cluster bootstrap-t over fields (B = 999,
# as 38_robust_bootstrap_es.R). Differences between groups: stacked model
#   E[P_gft] = exp( a_fg + d_gt + b Ban_f x Post_t + sum_{g != ref} c_g Ban_f x Post_t x 1{g} ), clustered by field.
# Output: empirics/03_main_robustness/tables/ownership_did.csv, ownership_es.csv, ownership_diff.csv
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261209)
B <- 999
YEARS <- 2015:2025
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))

raw <- read_csv(here("data", "processed", "holder_ownership", "ru_domestic_field_year_ownership.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS)
GROUPS <- list(
  "Universities"         = quote(holder_type == "university"),
  "Research institutes"  = quote(holder_type == "research"),
  "Firms"                = quote(holder_type == "firm"),
  "Individuals"          = quote(holder_type == "individual"),
  "Firms: state"         = quote(holder_type == "firm" & own == "state"),
  "Firms: JSC"           = quote(holder_type == "firm" & own == "jsc"),
  "Firms: private"       = quote(holder_type == "firm" & own == "private"),
  "Organisations: state" = quote(holder_type != "individual" & own == "state"),
  "Organisations: JSC"   = quote(holder_type != "individual" & own == "jsc"),
  "Organisations: private" = quote(holder_type != "individual" & own == "private"))
grp_panel <- function(g) raw %>% filter(!!GROUPS[[g]]) %>% group_by(field, year) %>% summarise(y = sum(n_frac), .groups = "drop") %>%
  complete(field = 1:35, year = YEARS, fill = list(y = 0)) %>% mutate(group = g)
pan <- map_dfr(names(GROUPS), grp_panel)
tot <- raw %>% group_by(field, year) %>% summarise(y = sum(n_frac), .groups = "drop")

cov <- bind_rows(read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE),
                 read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage_alp.csv"), show_col_types = FALSE)) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023)
stopifnot(all(table(cov$map)[c("industry", "text", "alp")] == 35))
fban <- function(mp) cov %>% filter(map == mp) %>%
  transmute(field, ban = as.numeric(scale(coverage)), q1 = coverage <= quantile(coverage, 0.25))

# check: the summed panel reproduces the pre-registered estimate (industry map, -0.096)
m0 <- fepois(y ~ ban:post | field + year, tot %>% inner_join(fban("industry"), by = "field") %>% mutate(post = as.integer(year >= 2022)),
             cluster = ~field)
cat(sprintf("All holders, industry map: %.4f (SE %.4f)\n", coef(m0), se(m0)))
stopifnot(abs(coef(m0) - (-0.096)) < 0.002)

boot_pre <- function(d, m) {   # pairs cluster bootstrap-t of the joint pre-test (38_robust_bootstrap_es.R)
  b <- coef(m); pre <- grep("201[5-9]|2020", names(b))
  W0 <- as.numeric(t(b[pre]) %*% solve(vcov(m)[pre, pre], b[pre])) / length(pre)
  fl <- unique(d$field); dl <- split(d, d$field)
  W <- replicate(B, {
    smp <- sample(fl, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(smp), function(i) dl[[as.character(smp[i])]] %>% mutate(field = i)))
    tryCatch({
      mb <- fepois(y ~ i(year, ban, ref = 2021) | field + year, data = dd, cluster = ~field)
      bb <- coef(mb)[names(b)]
      as.numeric(t(bb[pre] - b[pre]) %*% solve(vcov(mb)[names(b), names(b)][pre, pre], bb[pre] - b[pre])) / length(pre)
    }, error = function(e) NA_real_)
  })
  c(wald_p = pchisq(W0 * length(pre), length(pre), lower.tail = FALSE), boot_p = mean(W >= W0, na.rm = TRUE),
    boot_ok = mean(!is.na(W)))
}

did <- list(); es <- list()
for (mp in c("industry", "text", "alp")) for (g in names(GROUPS)) {
  d <- pan %>% filter(group == g) %>% inner_join(fban(mp), by = "field") %>%
    mutate(post = as.integer(year >= 2022), sector = sector_of(field))
  r <- list(
    "field + year FE" = fepois(y ~ ban:post | field + year, d, cluster = ~field),
    "field + sector x year FE" = fepois(y ~ ban:post | field + sector^year, d, cluster = ~field),
    "without least-covered quartile" = fepois(y ~ ban:post | field + year, d %>% filter(!q1), cluster = ~field))
  me <- fepois(y ~ i(year, ban, ref = 2021) | field + year, d, cluster = ~field)
  pt <- boot_pre(d, me)
  did[[length(did) + 1]] <- imap_dfr(r, ~ tibble(spec = .y, beta = coef(.x)[[1]], se = se(.x)[[1]], n = nobs(.x))) %>%
    mutate(map = mp, group = g, patents_per_year_2015_21 = sum(d$y[d$year <= 2021]) / 7,
           pre_wald_p = pt[["wald_p"]], pre_boot_p = pt[["boot_p"]], boot_ok = pt[["boot_ok"]])
  es[[length(es) + 1]] <- broom::tidy(me, conf.int = TRUE) %>% mutate(year = as.integer(str_extract(term, "\\d{4}")), map = mp, group = g)
  cat(sprintf("%-9s %-24s %+.3f (%.3f)  pre-trend: Wald p %.3f, bootstrap p %.3f\n", mp, g, coef(r[[1]]), se(r[[1]]),
              pt[["wald_p"]], pt[["boot_p"]]))
}
did <- bind_rows(did); es <- bind_rows(es)
write_csv(did, file.path(TAB_DIR, "ownership_did.csv"))
write_csv(es, file.path(TAB_DIR, "ownership_es.csv"))

# differences between groups (each map): firms' ownership vs state firms; types vs universities; ownership vs state
diffs <- list(c("Firms: state", "Firms: JSC", "Firms: private"), c("Universities", "Research institutes", "Firms"),
              c("Organisations: state", "Organisations: JSC", "Organisations: private"))
dif <- map_dfr(c("industry", "text", "alp"), function(mp) map_dfr(diffs, function(gs) {
  d <- pan %>% filter(group %in% gs) %>% inner_join(fban(mp), by = "field") %>%
    mutate(post = as.integer(year >= 2022), g = factor(group, gs))
  m <- fepois(y ~ ban:post + ban:post:i(g, ref = gs[1]) | field^g + g^year, d, cluster = ~field)
  broom::tidy(m) %>% mutate(map = mp, reference = gs[1], term = str_replace(term, "ban:post:g::", "minus reference: "))
}))
write_csv(dif, file.path(TAB_DIR, "ownership_diff.csv"))
print(did %>% filter(map == "industry") %>% select(group, spec, beta, se, pre_wald_p, pre_boot_p) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = 40)
print(dif %>% mutate(across(where(is.double), ~ round(., 3))))
