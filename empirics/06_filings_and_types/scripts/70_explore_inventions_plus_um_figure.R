# 70_explore_inventions_plus_um_figure.R: fig86 from the tables of 69_robust_inventions_plus_um.R (kept separate so
# that figure edits do not re-run the bootstrap). Event studies of inventions, utility models and their sum, for the
# 35 WIPO fields (industry map) and the 69 NACE industries; pooled effect and pre-trend p-values on each panel.
# Input : empirics/06_filings_and_types/tables/inventions_plus_um.csv, inventions_plus_um_es.csv, inventions_plus_um_types.csv
# Output: empirics/06_filings_and_types/figures/fig86_inventions_plus_um
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "inventions_plus_um.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "inventions_plus_um_es.csv"), show_col_types = FALSE)
ty <- read_csv(file.path(TAB_DIR, "inventions_plus_um_types.csv"), show_col_types = FALSE)
stopifnot(nrow(res) == 9)
SER <- c(sum = "Inventions + utility models", inv = "Inventions", um = "Utility models")
COLS <- c("Inventions + utility models" = "grey15", "Inventions" = "#0072B2", "Utility models" = "#56B4E9")
UNITS <- c("35 WIPO fields, industry map", "69 NACE industries")
prep <- function(x) x %>% filter(units %in% UNITS) %>% mutate(series = factor(SER[outcome], SER), units = factor(units, UNITS))
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", paste("=", formatC(x, format = "f", digits = 3)))
eqp <- ty %>% distinct(units, p_equal)
lab <- prep(res) %>% arrange(units, series) %>% group_by(units) %>% mutate(k = row_number()) %>% ungroup() %>%
  mutate(txt = sprintf("%s: %.3f (SE %.3f), %+.1f%%, p %s, RI %s; pre-trend p: boot %s, Wald %s",
                       series, beta, se, pct, fmt_p(p), fmt_p(p_ri), fmt_p(pre_boot_p), fmt_p(pre_wald_p)))
lab2 <- eqp %>% filter(units %in% UNITS) %>% mutate(units = factor(units, UNITS), k = 4,
                                                   txt = sprintf("Equal effect for inventions and utility models: p %s", fmt_p(p_equal)))
p <- ggplot(prep(es), aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.5), size = 0.25) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.7, show.legend = FALSE) +
  geom_text(data = lab2, aes(x = 2014.6, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.7,
            colour = "grey30", inherit.aes = FALSE) +
  facet_wrap(~ units, ncol = 2, scales = "free_y") + scale_colour_manual(values = COLS) +
  scale_x_continuous(breaks = 2015:2025) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.55))) +
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD), base 2021", colour = NULL,
       caption = paste0("Russian domestic patents granted, by filing year: inventions (main panels) and utility models (Rospatent API; devices only),",
                        " each with mass filers dropped.\nPPML, unit + year FE, 2015-2025, EU ban coverage end-2023 z-scored; 95% CIs clustered by unit.",
                        " RI: coverage permuted across units. Equality test: stacked by type, unit x type and type x year FE.",
                        "\nPre-trend p: joint test of 2015-2020 coefficients, pairs cluster bootstrap-t (499 draws) and clustered Wald.")) +
  theme_minimal(base_size = 11) + theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0),
                                        axis.text.x = element_text(size = 8))
ggsave(file.path(FIG_DIR, "fig86_inventions_plus_um.png"), p, width = 14, height = 6, dpi = 180)
ggsave(file.path(FIG_DIR, "fig86_inventions_plus_um.pdf"), p, width = 14, height = 6)
