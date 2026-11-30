# 82_robust_ukraine_placebo_quarterly.R: the Ukraine placebo and the Russia-minus-Ukraine triple difference of script 65,
# re-estimated on the clean Ukrainian window with quarterly panels (UA5, 28 Nov 2026; user request). Script 65's yearly
# version mixed the war with the Ukrainian fee increase of 19 July 2019 (UA2), which halved domestic filings.
# Window: 2019Q4-2024Q4 (pre 2019Q4-2021Q4, after the fee increase; post 2022Q2-2024Q4; 2022Q1 = transition quarter,
# dropped from the pooled estimate, its own bin in the event study).
# Treatment: Russia's EU ban coverage at end-2023 (z-scored), as in script 65 and the main design.
# (A) Ukraine alone: PPML, unit + quarter FE, Ban x Post; inventions, utility models, both.
# (B) Russia on the same window: domestic inventions (grants by filing quarter, process_ru_quarterly_panels.py) and
#     domestic utility models (process_ru_um_panels.py, quarterly).
# (C) Stacked triple difference: unit x country + country x quarter + unit x quarter FE, Ban x Post x Russia
#     (inventions vs inventions; utility models vs utility models).
# Units: 35 WIPO fields (industry map main; product-name map for inventions), 69 NACE industries (IND1 sample).
# Event study: half-year bins (2019H2 = 2019Q4 only; 2022Q1 alone), base 2021H2; pre-test on the 2019H2-2021H1 leads:
#     clustered Wald and pairs cluster bootstrap-t (B draws). RI: Ban permuted across units (R draws). SEs by unit.
# Output: empirics/11_ukraine/tables/ukraine_placebo_q.csv, ukraine_placebo_q_es.csv (figure: script 83, fig98)
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261128)
B <- 499
R <- 1000
Q0 <- "2019Q4"; Q1 <- "2024Q4"
LEADS <- "^per::(2019H2|2020H1|2020H2|2021H1):(ban|bru)$"
PROC <- here("data", "processed")

per_of <- function(q) ifelse(q == "2022Q1", "2022Q1", paste0(substr(q, 1, 4), ifelse(substr(q, 6, 6) %in% c("1", "2"), "H1", "H2")))
PERS <- c("2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022Q1", "2022H1", "2022H2", "2023H1", "2023H2", "2024H1", "2024H2")

# ---- data ----------------------------------------------------------------------------------------------------
fcov <- read_csv(file.path(PROC, "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(unit = field, map, coverage)
ipat <- read_csv(file.path(PROC, "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
ikeep <- ipat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
icov <- read_csv(file.path(PROC, "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(west_imports > 0, nace3 %in% ikeep$nace3) %>% transmute(unit = nace3, coverage)
stopifnot(nrow(icov) == 69)
ua_f <- read_csv(file.path(PROC, "ua_panels", "ua_field_quarter.csv"), show_col_types = FALSE) %>%
  group_by(obj_type, unit = field, quarter) %>% summarise(n = sum(n_frac), .groups = "drop")
ua_f <- bind_rows(ua_f, ua_f %>% group_by(unit, quarter) %>% summarise(n = sum(n), .groups = "drop") %>% mutate(obj_type = "both"))
ua_i <- read_csv(file.path(PROC, "ua_panels", "ua_industry_quarter.csv"), show_col_types = FALSE) %>% transmute(obj_type, unit = nace3, quarter, n)
ua_i <- bind_rows(ua_i, ua_i %>% group_by(unit, quarter) %>% summarise(n = sum(n), .groups = "drop") %>% mutate(obj_type = "both"))
ru_f <- read_csv(file.path(PROC, "ru_quarterly", "ru_inv_field_quarter.csv"), show_col_types = FALSE) %>% rename(unit = field)
ru_i <- read_csv(file.path(PROC, "ru_quarterly", "ru_inv_industry_quarter.csv"), show_col_types = FALSE) %>% rename(unit = nace3)
ru_uf <- read_csv(file.path(PROC, "ru_um_panels", "ru_um_field_quarter.csv"), show_col_types = FALSE) %>% rename(unit = field)
ru_ui <- read_csv(file.path(PROC, "ru_um_panels", "ru_um_industry_quarter.csv"), show_col_types = FALSE) %>% rename(unit = nace3)
QS <- sort(unique(ru_f$quarter[ru_f$quarter >= Q0 & ru_f$quarter <= Q1]))
stopifnot(length(QS) == 21)

prep <- function(p, cov) {
  out <- p %>% filter(unit %in% cov$unit, quarter %in% QS) %>% select(unit, quarter, n) %>%
    complete(unit = cov$unit, quarter = QS, fill = list(n = 0)) %>%
    inner_join(cov %>% mutate(ban = as.numeric(scale(coverage))), by = "unit") %>%
    mutate(post = as.integer(quarter >= "2022Q2"), per = factor(per_of(quarter), PERS))
  stopifnot(nrow(out) == nrow(cov) * length(QS), !anyDuplicated(out[c("unit", "quarter")]), !anyNA(out$per))
  out
}

# ---- estimation helpers (as script 65) ------------------------------------------------------------------------
boot_pre <- function(f, d, m) {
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
    fp <- n ~ bru:post | unit^ru + ru^quarter + unit^quarter
    fe <- n ~ i(per, bru, ref = "2021H2") | unit^ru + ru^quarter + unit^quarter
    term <- "bru:post"
  } else {
    d <- d %>% mutate(ru = 0L)
    fp <- n ~ ban:post | unit + quarter
    fe <- n ~ i(per, ban, ref = "2021H2") | unit + quarter
    term <- "ban:post"
  }
  dp <- d %>% filter(quarter != "2022Q1")
  mp <- fepois(fp, data = dp, cluster = ~unit); me <- fepois(fe, data = d, cluster = ~unit)
  b <- coef(mp)[[term]]
  res <- tibble(label = label, units = units, country = country, outcome = outcome, beta = b, se = se(mp)[[term]],
                p = pvalue(mp)[[term]], p_ri = ri(fp, dp, b, term), pct = 100 * (exp(b) - 1),
                pre_wald_p = wald(me, keep = LEADS, print = FALSE)$p, pre_boot_p = boot_pre(fe, d, me),
                n_units = n_distinct(d$unit), mean_n_pre = mean(d$n[d$quarter <= "2021Q4"]), nobs = nobs(mp))
  es <- broom::tidy(me) %>% transmute(per = str_extract(term, "20\\d\\d(H\\d|Q1)"), beta = estimate, se = std.error) %>%
    bind_rows(tibble(per = "2021H2", beta = 0, se = 0)) %>%
    mutate(label = label, units = units, country = country, outcome = outcome)
  cat(sprintf("%-60s beta %6.3f (%.3f) p %.3f RI %.3f | pre: Wald %.3f boot %.3f\n", label, b, res$se, res$p, res$p_ri,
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
    if (mp_ == "text" && ot == "utility_model") next
    runs[[length(runs) + 1]] <- est(prep(ua_f %>% filter(obj_type == ot), cv), paste("Ukraine", ot, tag), tag, "Ukraine", ot)
  }
  runs[[length(runs) + 1]] <- est(prep(ru_f, cv), paste("Russia invention", tag), tag, "Russia", "invention")
  st <- bind_rows(prep(ru_f, cv) %>% mutate(ru = 1L), prep(ua_f %>% filter(obj_type == "invention"), cv) %>% mutate(ru = 0L))
  runs[[length(runs) + 1]] <- est(st, paste("Russia minus Ukraine, inventions", tag), tag, "Russia minus Ukraine", "invention", triple = TRUE)
  if (mp_ == "industry") {
    runs[[length(runs) + 1]] <- est(prep(ru_uf, cv), paste("Russia utility_model", tag), tag, "Russia", "utility_model")
    st <- bind_rows(prep(ru_uf, cv) %>% mutate(ru = 1L), prep(ua_f %>% filter(obj_type == "utility_model"), cv) %>% mutate(ru = 0L))
    runs[[length(runs) + 1]] <- est(st, paste("Russia minus Ukraine, utility models", tag), tag, "Russia minus Ukraine", "utility_model", triple = TRUE)
  }
}
for (ot in c("invention", "utility_model", "both")) {
  runs[[length(runs) + 1]] <- est(prep(ua_i %>% filter(obj_type == ot), icov), paste("Ukraine", ot, "industries"), "industries", "Ukraine", ot)
}
runs[[length(runs) + 1]] <- est(prep(ru_i, icov), "Russia invention industries", "industries", "Russia", "invention")
st <- bind_rows(prep(ru_i, icov) %>% mutate(ru = 1L), prep(ua_i %>% filter(obj_type == "invention"), icov) %>% mutate(ru = 0L))
runs[[length(runs) + 1]] <- est(st, "Russia minus Ukraine, inventions, industries", "industries", "Russia minus Ukraine", "invention", triple = TRUE)
runs[[length(runs) + 1]] <- est(prep(ru_ui, icov), "Russia utility_model industries", "industries", "Russia", "utility_model")
st <- bind_rows(prep(ru_ui, icov) %>% mutate(ru = 1L), prep(ua_i %>% filter(obj_type == "utility_model"), icov) %>% mutate(ru = 0L))
runs[[length(runs) + 1]] <- est(st, "Russia minus Ukraine, utility models, industries", "industries", "Russia minus Ukraine", "utility_model", triple = TRUE)

res <- bind_rows(map(runs, "res")); es <- bind_rows(map(runs, "es"))
stopifnot(nrow(res) == 18)
write_csv(res, file.path(TAB_DIR, "ukraine_placebo_q.csv"))
write_csv(es, file.path(TAB_DIR, "ukraine_placebo_q_es.csv"))
print(res %>% select(label, beta, se, p, p_ri, pct, pre_wald_p, pre_boot_p, mean_n_pre) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf, width = Inf)
