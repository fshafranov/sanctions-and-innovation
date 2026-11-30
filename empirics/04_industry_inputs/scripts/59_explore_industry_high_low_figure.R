# 59_explore_industry_high_low_figure.R: fig76 from the tables of 58_robust_industry_high_low.R. Kept separate so that
# figure edits do not re-run the bootstrap. Event study of High (above-median ban coverage) vs Low industries, PPML
# (blue), OLS count level (grey) and OLS log(n) (orange), with the pooled effect and pre-trend p-values on each panel.
# Input : empirics/04_industry_inputs/tables/industry_high_low.csv, industry_high_low_es.csv
# Output: empirics/04_industry_inputs/figures/fig76_industry_high_low_es
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "industry_high_low.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "industry_high_low_es.csv"), show_col_types = FALSE)
EST <- c("PPML, count (main)", "OLS, count level", "OLS, log(n)")
stopifnot(setequal(res$estimator, EST), nrow(es) == 33)
COLS <- setNames(c("#0072B2", "grey30", "#D55E00"), EST)
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", paste("=", formatC(x, format = "f", digits = 3)))
lab <- res %>% mutate(estimator = factor(estimator, EST),
  txt = sprintf("High x Post: %.3g (SE %.2g), %+.1f%%\np %s (cluster), %s (RI)\npre-trend p: bootstrap %s, Wald %s",
                beta, se, pct, fmt_p(p), fmt_p(p_ri), fmt_p(pre_boot_p), fmt_p(pre_wald_p)))
p <- ggplot(es %>% mutate(estimator = factor(estimator, EST)), aes(year, beta, colour = estimator)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), size = 0.3) +
  geom_line(linewidth = 0.4, alpha = 0.6) +
  geom_label(data = lab, aes(x = 2014.7, y = Inf, label = txt), hjust = 0, vjust = 1.1, size = 3, show.legend = FALSE,
             fill = alpha("white", 0.85), linewidth = 0, colour = "grey15") +
  scale_colour_manual(values = COLS, guide = "none") +
  facet_wrap(~ estimator, nrow = 1, scales = "free_y") + scale_x_continuous(breaks = 2015:2025) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.45))) +
  labs(x = "Filing year", y = "High vs Low industries, base 2021",
       caption = sprintf(paste0("%d NACE 3-digit industries split at the median of EU ban coverage (end-2023): High = %d above, Low = %d below.",
                                "\nIndustry + year FE, base 2021, 95%% CIs clustered by industry. PPML and log OLS: log points, %% = exp(beta) - 1.",
                                "\nOLS count level: patents per industry and year, %% relative to the High industries' 2021 mean. RI: High labels permuted across industries.",
                                "\nPre-trend p: joint test of 2015-2020 coefficients, pairs cluster bootstrap-t (%d draws) and clustered Wald."),
                         res$industries[1], res$high[1], res$industries[1] - res$high[1], 499)) +
  theme_minimal(base_size = 11) + theme(panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0))
ggsave(file.path(FIG_DIR, "fig76_industry_high_low_es.png"), p, width = 14, height = 5.2, dpi = 200)
ggsave(file.path(FIG_DIR, "fig76_industry_high_low_es.pdf"), p, width = 14, height = 5.2)
