# 65_robust_ukraine_placebo.R: Ukraine as a placebo and comparison country for the Russian ban design (rule UA1).
# Russia's EU ban coverage cannot affect Ukrainian inventors through the sanctions; if Ukrainian patenting in the
# same fields / industries moves with Russia's coverage after 2022, the Russian estimate picks up something common to
# both wartime economies (or to the technologies) rather than the bans.
# (A) Ukraine alone: PPML, unit + year FE, 2015-2024, Ban (Russia's coverage, z-scored) x Post (2022+), base 2021;
#     domestic inventions (main), utility models, both. Units: 35 WIPO fields (industry map main, product-name map),
#     69 NACE industries (the sample of script 41).
# (B) Russia on the same window and outcome type: domestic FILINGS (published applications + fast grants, script 45's
#     panel; Ukraine's records are filings too) and grants by filing year (main panel) for reference; Russian domestic
#     utility models (process_ru_um_panels.py; devices only, mass filer dropped).
# (C) Stacked triple difference: Russia (filings) and Ukraine (inventions), unit x country + country x year +
#     unit x year FE: Ban x Post x Russia, i.e. the Russian effect net of what the same units did in Ukraine; and the
#     same with utility models in both countries.
# Inference: SEs clustered by unit; RI (Ban permuted across units, R draws); event-study pre-tests (2015-2020 leads):
#     clustered Wald and pairs cluster bootstrap-t (B draws).
# Output: empirics/11_ukraine/tables/ukraine_placebo.csv, ukraine_placebo_es.csv (figure: script 66, fig81)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
B <- 499
R <- 1000
YRS <- 2015:2024
LEADS <- "^year::(201[5-9]|2020):(ban|bru)$"

# ---- data ----------------------------------------------------------------------------------------------------
fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(unit = field, map, coverage)
ua_f <- read_csv(here("data", "processed", "ua_panels", "ua_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% group_by(obj_type, unit = field, year) %>% summarise(n = sum(n_frac), .groups = "drop")
ua_f <- bind_rows(ua_f, ua_f %>% group_by(unit, year) %>% summarise(n = sum(n), .groups = "drop") %>% mutate(obj_type = "both"))
ru_fil <- read_csv(here("data", "processed", "filings_panel", "ru_filings_field_year_origin.csv"), show_col_types = FALSE) %>%
  filter(origin == "domestic", year %in% YRS) %>% group_by(unit = field, year) %>% summarise(n = sum(n_frac), .groups = "drop")
ru_gr <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% transmute(unit = field, year, n = n_frac)
ipat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
icov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE)
ikeep <- ipat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
icov <- icov %>% filter(west_imports > 0, nace3 %in% ikeep$nace3) %>% transmute(unit = nace3, coverage)
stopifnot(nrow(icov) == 69)
ua_i <- read_csv(here("data", "processed", "ua_panels", "ua_industry_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% transmute(obj_type, unit = nace3, year, n)
ua_i <- bind_rows(ua_i, ua_i %>% group_by(unit, year) %>% summarise(n = sum(n), .groups = "drop") %>% mutate(obj_type = "both"))
ru_i <- ipat %>% filter(year %in% YRS) %>% transmute(unit = nace3, year, n)
ru_umf <- read_csv(here("data", "processed", "ru_um_panels", "ru_um_field_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% group_by(unit = field, year) %>% summarise(n = sum(n_frac), .groups = "drop")
ru_umi <- read_csv(here("data", "processed", "ru_um_panels", "ru_um_industry_year.csv"), show_col_types = FALSE) %>%
  filter(year %in% YRS) %>% transmute(unit = nace3, year, n)
# Russian industry FILINGS: field-level filings are not available by subclass; industries use grants (main panel)

prep <- function(p, cov) {
  out <- p %>% filter(unit %in% cov$unit) %>% complete(unit = cov$unit, year = YRS, fill = list(n = 0)) %>%
    inner_join(cov %>% mutate(ban = as.numeric(scale(coverage))), by = "unit") %>% mutate(post = as.integer(year >= 2022))
  stopifnot(nrow(out) == nrow(cov) * length(YRS), !anyDuplicated(out[c("unit", "year")]))
  out
}

# ---- estimation helpers -----------------------------------------------------------------------------------------
boot_pre <- function(f, d, m, var) {
  k <- grep(LEADS, names(coef(m))); b <- coef(m)[k]
  if (length(k) == 0) return(NA_real_)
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
ri <- function(f, d, b0, term) {
  u <- distinct(d, unit, ban)
  bs <- replicate(R, {
    dd <- d %>% select(-ban) %>% inner_join(u %>% mutate(ban = sample(ban)), by = "unit") %>% mutate(bru = ban * ru)
    tryCatch(coef(fepois(f, data = dd))[[term]], error = function(e) NA_real_)
  })
  mean(abs(bs) >= abs(b0), na.rm = TRUE)
}
est <- function(d, label, units, country, outcome, triple = FALSE) {
  if (triple) {
    d <- d %>% mutate(bru = ban * ru)
    fp <- n ~ bru:post | unit^ru + ru^year + unit^year
    fe <- n ~ i(year, bru, ref = 2021) | unit^ru + ru^year + unit^year
    term <- "bru:post"
  } else {
    d <- d %>% mutate(ru = 0L)
    fp <- n ~ ban:post | unit + year
    fe <- n ~ i(year, ban, ref = 2021) | unit + year
    term <- "ban:post"
  }
  mp <- fepois(fp, data = d, cluster = ~unit); me <- fepois(fe, data = d, cluster = ~unit)
  b <- coef(mp)[[term]]
  res <- tibble(label = label, units = units, country = country, outcome = outcome, beta = b, se = se(mp)[[term]],
                p = pvalue(mp)[[term]], p_ri = ri(fp, d, b, term), pct = 100 * (exp(b) - 1),
                pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = boot_pre(fe, d, me),
                n_units = n_distinct(d$unit), mean_n = mean(d$n[d$year <= 2021]), nobs = nobs(mp))
  es <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "\\d{4}")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>%
    mutate(label = label, units = units, country = country, outcome = outcome)
  cat(sprintf("%-55s beta %6.3f (%.3f) p %.3f RI %.3f | pre: Wald %.3f boot %.3f\n", label, b, res$se, res$p, res$p_ri,
              res$pre_wald_p, res$pre_boot_p))
  list(res = res, es = es)
}

# ---- run ---------------------------------------------------------------------------------------------------------
runs <- list()
for (mp_ in c("industry", "text")) {
  cv <- fcov %>% filter(map == mp_) %>% select(unit, coverage)
  stopifnot(nrow(cv) == 35)
  tag <- ifelse(mp_ == "industry", "fields (industry map)", "fields (product-name map)")
  for (ot in c("invention", "utility_model", "both")) {
    if (mp_ == "text" && ot != "invention") next
    runs[[length(runs) + 1]] <- est(prep(ua_f %>% filter(obj_type == ot) %>% select(-obj_type), cv),
                                    paste("Ukraine", ot, tag), tag, "Ukraine", ot)
  }
  runs[[length(runs) + 1]] <- est(prep(ru_fil, cv), paste("Russia filings", tag), tag, "Russia", "filings")
  runs[[length(runs) + 1]] <- est(prep(ru_gr, cv), paste("Russia grants", tag), tag, "Russia", "grants")
  st <- bind_rows(prep(ru_fil, cv) %>% mutate(ru = 1L), prep(ua_f %>% filter(obj_type == "invention") %>% select(-obj_type), cv) %>% mutate(ru = 0L))
  runs[[length(runs) + 1]] <- est(st, paste("Russia minus Ukraine", tag), tag, "Russia minus Ukraine", "filings vs inventions", triple = TRUE)
  if (mp_ == "industry") {
    runs[[length(runs) + 1]] <- est(prep(ru_umf, cv), paste("Russia utility models", tag), tag, "Russia", "utility_model")
    st <- bind_rows(prep(ru_umf, cv) %>% mutate(ru = 1L), prep(ua_f %>% filter(obj_type == "utility_model") %>% select(-obj_type), cv) %>% mutate(ru = 0L))
    runs[[length(runs) + 1]] <- est(st, paste("Russia minus Ukraine, utility models", tag), tag, "Russia minus Ukraine", "utility models", triple = TRUE)
  }
}
for (ot in c("invention", "utility_model", "both")) {
  runs[[length(runs) + 1]] <- est(prep(ua_i %>% filter(obj_type == ot) %>% select(-obj_type), icov),
                                  paste("Ukraine", ot, "industries"), "industries", "Ukraine", ot)
}
runs[[length(runs) + 1]] <- est(prep(ru_i, icov), "Russia grants industries", "industries", "Russia", "grants")
st <- bind_rows(prep(ru_i, icov) %>% mutate(ru = 1L), prep(ua_i %>% filter(obj_type == "invention") %>% select(-obj_type), icov) %>% mutate(ru = 0L))
runs[[length(runs) + 1]] <- est(st, "Russia minus Ukraine industries", "industries", "Russia minus Ukraine", "grants vs inventions", triple = TRUE)
runs[[length(runs) + 1]] <- est(prep(ru_umi, icov), "Russia utility models industries", "industries", "Russia", "utility_model")
st <- bind_rows(prep(ru_umi, icov) %>% mutate(ru = 1L), prep(ua_i %>% filter(obj_type == "utility_model") %>% select(-obj_type), icov) %>% mutate(ru = 0L))
runs[[length(runs) + 1]] <- est(st, "Russia minus Ukraine, utility models, industries", "industries", "Russia minus Ukraine", "utility models", triple = TRUE)

res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es"))
stopifnot(nrow(res) == 19)
write_csv(res, file.path(TAB_DIR, "ukraine_placebo.csv"))
write_csv(es, file.path(TAB_DIR, "ukraine_placebo_es.csv"))
print(res %>% select(label, beta, se, p, p_ri, pct, pre_wald_p, pre_boot_p, mean_n) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
