# 72_explore_dualuse_2022_figure.R: fig87 from the tables of 71_robust_dualuse_2022.R (kept separate so that figure
# edits do not re-run the bootstrap). Event studies with four treatments (EU annexes = main; annexes + dual-use broad;
# annexes + dual-use narrow; dual-use alone), unit + year FE, for the 35 fields (both maps) and the 69 industries.
# Input : empirics/03_main_robustness/tables/dualuse_2022.csv, dualuse_2022_es.csv
# Output: empirics/03_main_robustness/figures/fig87_dualuse_2022
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "dualuse_2022.csv"), show_col_types = FALSE) %>% filter(fe == "unit + year", !is.na(p_ri))
es <- read_csv(file.path(TAB_DIR, "dualuse_2022_es.csv"), show_col_types = FALSE) %>% filter(fe == "unit + year")
TR <- c(coverage = "EU annexes (main)", cov_union_broad = "Annexes + dual-use, broad", cov_union_narrow = "Annexes + dual-use, narrow",
        du_broad = "Dual-use alone, broad")
COLS <- c("EU annexes (main)" = "#0072B2", "Annexes + dual-use, broad" = "#D55E00", "Annexes + dual-use, narrow" = "#E69F00",
          "Dual-use alone, broad" = "grey45")
UNITS <- c("35 WIPO fields, industry map", "35 WIPO fields, product-name map", "69 NACE industries")
stopifnot(nrow(res) == 12)
prep <- function(x) x %>% mutate(series = factor(TR[treatment], TR), units = factor(units, UNITS))
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", paste("=", formatC(x, format = "f", digits = 3)))
lab <- prep(res) %>% arrange(units, series) %>% group_by(units) %>% mutate(k = row_number()) %>% ungroup() %>%
  mutate(txt = sprintf("%s: %.3f (%.3f), p %s, RI %s; pre: boot %s", series, beta, se, fmt_p(p), fmt_p(p_ri), fmt_p(pre_boot_p)))
p <- ggplot(prep(es), aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.6), size = 0.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * (k - 1)), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~ units, ncol = 3, scales = "free_y") + scale_colour_manual(values = COLS) +
  scale_x_continuous(breaks = seq(2015, 2025, 2)) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.6))) +
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD), base 2021", colour = NULL,
       caption = paste0("Russian domestic inventions, PPML, unit + year FE, 2015-2025; coverage at end-2023, z-scored; 95% CIs clustered by unit.",
                        "\nDual-use: Article 2 ban (24 Feb 2022) of Annex I items of Reg. 2021/821, linked to customs codes with the Commission's",
                        " correlation table (January 2023). Broad: any CN line of the HS code listed (upper bound); narrow: HS codes listed whole.",
                        "\nRI: coverage permuted across units. Pre: joint test of 2015-2020 coefficients, pairs cluster bootstrap-t (499 draws).")) +
  theme_minimal(base_size = 10) + theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0))
ggsave(file.path(FIG_DIR, "fig87_dualuse_2022.png"), p, width = 15, height = 6, dpi = 180)
ggsave(file.path(FIG_DIR, "fig87_dualuse_2022.pdf"), p, width = 15, height = 6)
