# 54_robust_estimators.R: the main field test (both product -> field maps) and the industry design (IND1) with three
# estimators (RB19, user request
# 26 Nov 2026): PPML on counts (main), OLS on the count level, OLS on log(n) (no zeros in either main sample). Same panels as the final panel
# datasets (data/processed/final_panels/, main_sample == 1), unit + year FE, ban coverage end-2023 z-scored, SE
# clustered by field / industry; pooled Ban x Post and event study with base 2021.
# Output: empirics/03_main_robustness/tables/estimators.csv, estimators_es.csv; figures/fig69_estimators_es
source(here::here("empirics", "common", "00_setup.R"))
D <- here("data", "processed", "final_panels")
wipo <- read_csv(file.path(D, "wipo_field_panel.csv"), show_col_types = FALSE) %>% filter(main_sample == 1) %>%
  mutate(unit = field, y = n_frac)
PANELS <- list(
  "WIPO fields, industry map" = wipo,
  "WIPO fields, product-name map" = wipo %>% mutate(ban_z = ban_text_z),
  "NACE industries" = read_csv(file.path(D, "industry_panel.csv"), show_col_types = FALSE) %>%
    filter(main_sample == 1) %>% mutate(unit = nace3, y = n))
names(PANELS)[3] <- paste(n_distinct(PANELS[[3]]$unit), "NACE industries")   # one map only: coverage measured per industry
ESTIMATORS <- c("PPML, count (main)", "OLS, count level", "OLS, log(n)")
set.seed(20261126)
B <- 499   # pairs cluster bootstrap-t of the joint pre-test, as scripts 38 and 41 (few clusters: plain Wald over-rejects)
PRE <- "^year::(201[5-9]|2020):ban_z$"

fit <- function(d, est, rhs) {
  stopifnot(all(d$y > 0))   # no zeros: plain log
  d$ly <- log(d$y)
  f <- as.formula(paste(if (est == "OLS, log(n)") "ly" else "y", "~", rhs, "| unit + year"))
  if (est == "PPML, count (main)") fepois(f, data = d, cluster = ~unit) else feols(f, data = d, cluster = ~unit)
}
boot_pre <- function(d, est) {   # resample units, Wald of (b* - b) with the bootstrap vcov, p = share >= observed
  e <- fit(d, est, "i(year, ban_z, ref = 2021)")
  k <- grep(PRE, names(coef(e))); b <- coef(e)[k]
  W0 <- as.numeric(t(b) %*% solve(vcov(e)[k, k], b)) / length(k)
  ul <- unique(d$unit); dl <- split(d, d$unit)
  Ws <- replicate(B, {
    s <- sample(ul, replace = TRUE)
    dd <- bind_rows(lapply(seq_along(s), function(i) dl[[as.character(s[i])]] %>% mutate(unit = i)))
    tryCatch({
      mb <- fit(dd, est, "i(year, ban_z, ref = 2021)"); kb <- match(names(b), names(coef(mb)))
      if (anyNA(kb)) NA_real_ else { db <- coef(mb)[kb] - b; as.numeric(t(db) %*% solve(vcov(mb)[kb, kb], db)) / length(kb) }
    }, error = function(err) NA_real_)
  })
  mean(Ws >= W0, na.rm = TRUE)
}
res <- list(); es <- list()
for (pn in names(PANELS)) for (est in ESTIMATORS) {
  d <- PANELS[[pn]]
  m <- fit(d, est, "ban_z:post")
  e <- fit(d, est, "i(year, ban_z, ref = 2021)")
  ct <- coeftable(e)
  res[[length(res) + 1]] <- tibble(panel = pn, estimator = est, beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                   pre_wald_p = wald(e, keep = "year::(201[5-9]|2020)", print = FALSE)$p,
                                   pre_boot_p = boot_pre(d, est),
                                   mean_y_2021 = mean(d$y[d$year == 2021]), n = nobs(m))
  es[[length(es) + 1]] <- tibble(panel = pn, estimator = est, year = as.integer(str_extract(rownames(ct), "\\d{4}")),
                                 beta = ct[, 1], se = ct[, 2]) %>%
    bind_rows(tibble(panel = pn, estimator = est, year = 2021L, beta = 0, se = 0))
}
res <- bind_rows(res) %>% mutate(pct = ifelse(estimator == "OLS, count level", 100 * beta / mean_y_2021, 100 * (exp(beta) - 1)))
es <- bind_rows(es) %>% mutate(estimator = factor(estimator, levels = ESTIMATORS), panel = factor(panel, levels = names(PANELS)))
write_csv(res, file.path(TAB_DIR, "estimators.csv"))
write_csv(es, file.path(TAB_DIR, "estimators_es.csv"))
print(res %>% mutate(across(where(is.numeric), ~ round(., 4))), width = 200)

# Figure: WIPO fields with both maps in one panel (blue = industry map, orange = product-name map, as fig40/fig67);
# industries in their own panel (one coverage measure)
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", paste("=", formatC(x, format = "f", digits = 3)))
SERIES <- c("WIPO fields, industry map" = "Industry map (main)", "WIPO fields, product-name map" = "Product-name map")
COLS <- c("Industry map (main)" = "#0072B2", "Product-name map" = "#D55E00", "Industries (direct coverage)" = "grey30")
col_of <- function(panel) ifelse(panel %in% names(SERIES), SERIES[as.character(panel)], "Industries (direct coverage)")
fac_of <- function(panel) factor(ifelse(panel %in% names(SERIES), "35 WIPO fields", as.character(panel)),
                                 levels = c("35 WIPO fields", names(PANELS)[3]))
pd <- es %>% mutate(series = factor(col_of(panel), levels = names(COLS)), column = fac_of(panel))
lab <- res %>% mutate(series = factor(col_of(panel), levels = names(COLS)), column = fac_of(panel),
                      estimator = factor(estimator, levels = ESTIMATORS),
                      txt = sprintf("Effect %.3g (SE %.2g), p %s, %+.0f%%  |  pre-trend p: bootstrap %s, Wald %s",
                                    beta, se, fmt_p(p), pct, sub("= ", "", fmt_p(pre_boot_p)), sub("= ", "", fmt_p(pre_wald_p))),
                      row = ifelse(series == "Product-name map", 2.9, 1.4))
p <- ggplot(pd, aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.5), size = 0.25) +
  geom_label(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = row), hjust = 0, size = 2.8, show.legend = FALSE,
             fill = alpha("white", 0.85), label.size = 0, label.padding = unit(0.05, "lines")) +
  scale_colour_manual(values = COLS) +
  facet_grid(estimator ~ column, scales = "free_y") + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.35))) +   # room for the pooled-estimate text
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD)", colour = NULL,
       caption = paste("Unit + year FE, base 2021, 95% CIs clustered by field / industry. Industries: one measure (coverage computed per",
                       "industry from trade data).\nOLS level: patents per field or industry, % relative to the 2021 mean.",
                       "PPML and log OLS: % = exp(beta) - 1.\nEffect: pooled Ban x Post (p from clustered SE). Pre-trend p: joint test that all 2015-2020 coefficients are zero,\nby pairs cluster bootstrap-t (499 draws; reliable with 35 or 69 clusters) and by the plain clustered Wald test (over-rejects with few clusters).")) +
  theme_minimal(base_size = 11) +
  theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0),
        strip.text.y = element_text(angle = 0, hjust = 0))
ggsave(file.path(FIG_DIR, "fig69_estimators_es.png"), p, width = 12, height = 8.5, dpi = 200)
ggsave(file.path(FIG_DIR, "fig69_estimators_es.pdf"), p, width = 12, height = 8.5)
