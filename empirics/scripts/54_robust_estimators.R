# 54_robust_estimators.R: the main field test (both product -> field maps) and the industry design (IND1) with three
# estimators (RB19, user request
# 26 Nov 2026): PPML on counts (main), OLS on the count level, OLS on log(n) (no zeros in either main sample). Same panels as the final panel
# datasets (data/processed/final_panels/, main_sample == 1), unit + year FE, ban coverage end-2023 z-scored, SE
# clustered by field / industry; pooled Ban x Post and event study with base 2021.
# Output: empirics/results/tables/estimators.csv, estimators_es.csv; figures/fig69_estimators_es
source(here::here("empirics", "scripts", "00_setup.R"))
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

fit <- function(d, est, rhs) {
  stopifnot(all(d$y > 0))   # no zeros: plain log
  d$ly <- log(d$y)
  f <- as.formula(paste(if (est == "OLS, log(n)") "ly" else "y", "~", rhs, "| unit + year"))
  if (est == "PPML, count (main)") fepois(f, data = d, cluster = ~unit) else feols(f, data = d, cluster = ~unit)
}
res <- list(); es <- list()
for (pn in names(PANELS)) for (est in ESTIMATORS) {
  d <- PANELS[[pn]]
  m <- fit(d, est, "ban_z:post")
  e <- fit(d, est, "i(year, ban_z, ref = 2021)")
  ct <- coeftable(e)
  res[[length(res) + 1]] <- tibble(panel = pn, estimator = est, beta = coef(m)[[1]], se = se(m)[[1]], p = pvalue(m)[[1]],
                                   pre_wald_p = wald(e, keep = "year::(201[5-9]|2020)", print = FALSE)$p,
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
SERIES <- c("WIPO fields, industry map" = "Industry map (main)", "WIPO fields, product-name map" = "Product-name map")
COLS <- c("Industry map (main)" = "#0072B2", "Product-name map" = "#D55E00", "Industries (direct coverage)" = "grey30")
col_of <- function(panel) ifelse(panel %in% names(SERIES), SERIES[as.character(panel)], "Industries (direct coverage)")
fac_of <- function(panel) factor(ifelse(panel %in% names(SERIES), "35 WIPO fields", as.character(panel)),
                                 levels = c("35 WIPO fields", names(PANELS)[3]))
pd <- es %>% mutate(series = factor(col_of(panel), levels = names(COLS)), column = fac_of(panel))
lab <- res %>% mutate(series = factor(col_of(panel), levels = names(COLS)), column = fac_of(panel),
                      estimator = factor(estimator, levels = ESTIMATORS),
                      txt = sprintf("%.3g (SE %.2g), %+.0f%%", beta, se, pct),
                      row = ifelse(series == "Product-name map", 2.8, 1.4))
p <- ggplot(pd, aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.5), size = 0.25) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = row), hjust = 0, size = 3, show.legend = FALSE) +
  scale_colour_manual(values = COLS) +
  facet_grid(estimator ~ column, scales = "free_y") + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.3))) +   # room for the pooled-estimate text
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD)", colour = NULL,
       caption = paste("Unit + year FE, base 2021, 95% CIs clustered by field / industry. Industries: one measure (coverage computed per",
                       "industry from trade data).\nOLS level: patents per field or industry, % relative to the 2021 mean.",
                       "PPML and log OLS: % = exp(beta) - 1. Text: pooled Ban x Post.")) +
  theme_minimal(base_size = 11) +
  theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0),
        strip.text.y = element_text(angle = 0, hjust = 0))
ggsave(file.path(FIG_DIR, "fig69_estimators_es.png"), p, width = 11, height = 8, dpi = 200)
ggsave(file.path(FIG_DIR, "fig69_estimators_es.pdf"), p, width = 11, height = 8)
