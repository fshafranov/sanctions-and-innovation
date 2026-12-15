# 147_analyze_export_import_bans.R: export bans and import bans in the main field design, for Total, EU and US
# (user, 14 Dec 2026: "now do for export and imports"; groups "us, eu, total"), 2023Q1, three maps.
#
# Doses (field_sanctioner_coverage_2023q1.csv, process_sanctioner_coverage.py), group G in {Total, EU, US}:
#   Exp^G_f = sum_p w_pf sum_{c in G} M_cp b_cp / sum_p w_pf sum_{c in C} M_cp                 (rule V2, supplier)
#   Imp^G_f = sum_p w_pf sum_{c in G} X_cp b^imp_cp / sum_p w_pf X_World,p                     (rule V7, world)
#   M_cp = Russia's 2019-21 imports of p from coalition member c, X_cp = its exports of p to c, X_World,p = its exports
#   of p to all countries; b, b^imp = share of p that c bans for export to / import from Russia, day-weighted over
#   2023Q1 (V6); HS chapters 28-97 (manuf). Variant: import dose without HS 71 (gold, precious stones; V8). Each dose
#   z-scored across the 35 fields (per SD). US import coverage is about 0.1% (gold, diamonds) and zero without HS 71.
#
# Design as 145 (PPML, domestic invention patents with official IPC, fractional counts, field and year FE, 2015-2025,
# SEs clustered by field):
#   (I) import alone:  E[P_ft] = exp(alpha_f + gamma_t + delta Imp_f post_t)
#   (J) jointly:       E[P_ft] = exp(alpha_f + gamma_t + beta Exp_f post_t + delta Imp_f post_t)
#   event studies:     E[P_ft] = exp(alpha_f + gamma_t + sum_{s != 2021} beta_s Exp_f 1[t = s] + sum_{s != 2021} delta_s Imp_f 1[t = s])
#                      (and the import-only version)
# Pre-trend: leads 2015-2020 of each dose jointly zero, pairs cluster bootstrap-t (499 draws, as 141/145) and Wald.
# Output: empirics/02_main_design/tables/export_import_bans.csv, export_import_bans_es.csv
source(here::here("empirics", "common", "00_setup.R"))
YEARS <- 2015:2025
MAPS <- c("industry", "text", "alp")

fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0)) %>%
  transmute(field, year, y = n_frac, post = as.integer(year >= 2022))
q1 <- read_csv(here("data", "processed", "sanction_lists", "field_sanctioner_coverage_2023q1.csv"), show_col_types = FALSE)
z <- function(x) as.numeric(scale(x))
dose <- function(smp, fl, w, g, nm) q1 %>% filter(sample == smp, flow == fl, weighting == w, sanctioner == g) %>%
  group_by(map) %>% transmute(map, field, !!nm := z(coverage)) %>% ungroup()

set.seed(20261214)
B <- 499
LEAD <- "^year::(201[5-9]|2020):"
boot_pre <- function(d, f, vars) {   # bootstrap-t of the leads of each dose in vars (resample fields)
  e <- fepois(f, data = d, cluster = ~field)
  dl <- split(d, d$field); ul <- names(dl)
  ks <- lapply(vars, function(v) grep(paste0(LEAD, v, "$"), names(coef(e))))
  W0 <- sapply(ks, function(k) { b <- coef(e)[k]; as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k) })
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[s[i]]] %>% mutate(field = i)))
    tryCatch({
      mb <- fepois(f, data = dd, cluster = ~field)
      sapply(ks, function(k) {
        kb <- match(names(coef(e))[k], names(coef(mb)))
        if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - coef(e)[k]; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
      })
    }, error = function(err) rep(NA_real_, length(vars)))
  })
  Ws <- matrix(Ws, nrow = length(vars))
  setNames(sapply(seq_along(vars), function(i) mean(Ws[i, ] >= W0[i], na.rm = TRUE)), vars)
}
wald_p <- function(m, v) wald(m, keep = paste0(LEAD, v, "$"), print = FALSE)$p
tidy_es <- function(m, v) broom::tidy(m) %>% filter(str_detect(term, paste0(":", v, "$"))) %>%
  transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
  bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(dose = v)

SPECS <- tribble(~group, ~imp_sample,
                 "Total", "manuf", "EU", "manuf", "US", "manuf",
                 "Total", "manuf_no71", "EU", "manuf_no71")   # US import dose is zero without HS 71
res <- list(); es <- list()
for (i in seq_len(nrow(SPECS))) for (mp in MAPS) {
  g <- SPECS$group[i]; smp <- SPECS$imp_sample[i]
  d <- fpan %>% inner_join(dose("manuf", "export", "supplier", g, "exp") %>% filter(map == mp) %>% select(-map), by = "field") %>%
    inner_join(dose(smp, "import", "world", g, "imp") %>% filter(map == mp) %>% select(-map), by = "field")
  tag <- tibble(group = g, imp_sample = smp, map = mp, corr_exp_imp = with(distinct(d, field, exp, imp), cor(exp, imp)))
  # (I) import alone
  mi <- fepois(y ~ imp:post | field + year, data = d, cluster = ~field)
  fi <- y ~ i(year, imp, ref = 2021) | field + year
  ei <- fepois(fi, data = d, cluster = ~field)
  res[[length(res) + 1]] <- tag %>% mutate(model = "import alone", term = "imp", beta = coef(mi)[[1]], se = se(mi)[[1]],
                                           p = pvalue(mi)[[1]], pre_wald_p = wald_p(ei, "imp"), pre_boot_p = boot_pre(d, fi, "imp")[["imp"]])
  es[[length(es) + 1]] <- tidy_es(ei, "imp") %>% mutate(group = g, imp_sample = smp, map = mp, model = "import alone")
  # (J) export and import jointly
  mj <- fepois(y ~ exp:post + imp:post | field + year, data = d, cluster = ~field)
  fj <- y ~ i(year, exp, ref = 2021) + i(year, imp, ref = 2021) | field + year
  ej <- fepois(fj, data = d, cluster = ~field)
  bp <- boot_pre(d, fj, c("exp", "imp"))
  for (v in c("exp", "imp")) {
    k <- grep(paste0("^(", v, ":post|post:", v, ")$"), names(coef(mj)), value = TRUE)  # fixest may order the term either way
    res[[length(res) + 1]] <- tag %>% mutate(model = "joint", term = v, beta = coef(mj)[[k]], se = se(mj)[[k]],
                                             p = pvalue(mj)[[k]], pre_wald_p = wald_p(ej, v), pre_boot_p = bp[[v]])
    es[[length(es) + 1]] <- tidy_es(ej, v) %>% mutate(group = g, imp_sample = smp, map = mp, model = "joint")
  }
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "export_import_bans.csv"))
write_csv(es, file.path(TAB_DIR, "export_import_bans_es.csv"))
print(res %>% mutate(across(where(is.double), ~ round(., 3))) %>% select(-corr_exp_imp), n = Inf, width = Inf)
print(distinct(res, group, imp_sample, map, corr_exp_imp) %>% mutate(corr_exp_imp = round(corr_exp_imp, 2)), n = Inf)
