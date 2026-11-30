# 56_explore_estimators_fine_figure.R: fig70 from the tables of 55_robust_estimators_fine.R (RB20). Kept separate so that
# changes to the figure take seconds and do not re-run the bootstrap. Same layout as fig69: IPC subclasses with both
# maps (blue industry map, orange product-name map), NACE industries (industry + year FE) next to them; rows = estimators.
# Input : empirics/03_main_robustness/tables/estimators_fine.csv, estimators_fine_es.csv
# Output: empirics/03_main_robustness/figures/fig70_estimators_fine_es
source(here::here("empirics", "common", "00_setup.R"))
ESTIMATORS <- c("PPML, count (main)", "OLS, count level", "OLS, log(n)")
res <- read_csv(file.path(TAB_DIR, "estimators_fine.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "estimators_fine_es.csv"), show_col_types = FALSE)
stopifnot(setequal(unique(res$panel), c("IPC subclasses, industry map", "IPC subclasses, product-name map", "NACE industries")))

units <- setNames(res$units, res$panel)
COL1 <- paste(units[["IPC subclasses, industry map"]], "IPC subclasses")
COL2 <- paste(units[["NACE industries"]], "NACE industries")
SERIES <- c("IPC subclasses, industry map" = "Industry map (main)", "IPC subclasses, product-name map" = "Product-name map",
            "NACE industries" = "Industries (direct coverage)")
COLS <- c("Industry map (main)" = "#0072B2", "Product-name map" = "#D55E00", "Industries (direct coverage)" = "grey30")
prep <- function(x) x %>% mutate(series = factor(SERIES[panel], levels = names(COLS)),
                                 column = factor(ifelse(panel == "NACE industries", COL2, COL1), levels = c(COL1, COL2)),
                                 estimator = factor(estimator, levels = ESTIMATORS))
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", formatC(x, format = "f", digits = 3))
lab <- prep(res) %>%
  mutate(p_txt = ifelse(p < 0.001, "< 0.001", paste("=", formatC(p, format = "f", digits = 3))),
         txt = sprintf("Effect %.3g (SE %.2g), p %s, %+.0f%%  |  pre-trend p: bootstrap %s, Wald %s",
                       beta, se, p_txt, pct, fmt_p(pre_boot_p), fmt_p(pre_wald_p)),
         row = ifelse(series == "Product-name map", 2.9, 1.4))

p <- ggplot(prep(es), aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.5), size = 0.25) +
  geom_label(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = row), hjust = 0, size = 2.8, show.legend = FALSE,
             fill = alpha("white", 0.85), linewidth = 0, label.padding = unit(0.05, "lines")) +
  scale_colour_manual(values = COLS) +
  facet_grid(estimator ~ column, scales = "free_y") + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.35))) +
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD)", colour = NULL,
       caption = paste0("Subclasses: >= 10 patents/yr in 2015-21, subclass + year FE (product-name map: ",
                        units[["IPC subclasses, product-name map"]], " with coverage). Industries: NACE groups, industry + year FE.",
                        "\nBase 2021, 95% CIs clustered by subclass / industry. OLS level: patents per unit, % relative to the 2021 mean.",
                        " PPML and log OLS: % = exp(beta) - 1.",
                        "\nEffect: pooled Ban x Post. Pre-trend p: joint test of 2015-2020 coefficients, pairs cluster bootstrap-t",
                        " (499 draws) and plain clustered Wald.")) +
  theme_minimal(base_size = 11) +
  theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0),
        strip.text.y = element_text(angle = 0, hjust = 0))
ggsave(file.path(FIG_DIR, "fig70_estimators_fine_es.png"), p, width = 12, height = 8.5, dpi = 200)
ggsave(file.path(FIG_DIR, "fig70_estimators_fine_es.pdf"), p, width = 12, height = 8.5)
