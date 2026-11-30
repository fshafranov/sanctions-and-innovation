# 83_explore_ukraine_placebo_q_figure.R: fig98 from the tables of 82_robust_ukraine_placebo_quarterly.R (kept separate so
# that figure edits do not re-run the bootstrap). Rows: 35 WIPO fields (industry map) and 69 NACE industries. Columns:
# Russia, Ukraine (placebo: Russia's ban coverage), Russia minus Ukraine (stacked triple difference). Series:
# inventions (blue) and utility models (orange). Half-year bins, base 2021H2; 2022Q1 is its own (transition) bin.
# Effect, RI p and both pre-trend p-values printed on each panel.
# Input : empirics/11_ukraine/tables/ukraine_placebo_q.csv, ukraine_placebo_q_es.csv
# Output: empirics/11_ukraine/figures/fig98_ukraine_placebo_quarterly
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "ukraine_placebo_q.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "ukraine_placebo_q_es.csv"), show_col_types = FALSE)
stopifnot(nrow(res) == 18)
PERS <- c("2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022Q1", "2022H1", "2022H2", "2023H1", "2023H2", "2024H1", "2024H2")
U <- c("fields (industry map)" = "35 WIPO fields (industry map)", industries = "69 NACE industries")
C <- c(Russia = "Russia", Ukraine = "Ukraine (placebo)", "Russia minus Ukraine" = "Russia minus Ukraine")
O <- c(invention = "Inventions", utility_model = "Utility models")
pick <- function(x) x %>% filter(units %in% names(U), outcome %in% names(O)) %>%
  mutate(units = factor(U[units], U), country = factor(C[country], C), outcome = factor(O[outcome], O))
e <- pick(es) %>% mutate(x = match(per, PERS) + ifelse(outcome == "Inventions", -0.15, 0.15))
stopifnot(!anyNA(e$x))
fmt <- function(p) ifelse(p < 0.001, "<0.001", sprintf("%.3f", p))
lab <- pick(res) %>% arrange(units, country, outcome) %>% group_by(units, country) %>% mutate(k = row_number()) %>% ungroup() %>%
  mutate(txt = sprintf("%s: %.3f (%.3f), RI p %s; pre: boot %s, Wald %s", outcome, beta, se, fmt(p_ri), fmt(pre_boot_p), fmt(pre_wald_p)))
p <- ggplot(e, aes(x, beta, colour = outcome)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 5.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), size = 0.18) +
  geom_text(data = lab, aes(x = 0.6, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.2, show.legend = FALSE) +
  facet_grid(units ~ country, scales = "free_y") +
  scale_colour_manual(values = c(Inventions = "#0072B2", `Utility models` = "#D55E00")) +
  scale_x_continuous(breaks = seq_along(PERS), labels = PERS) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.55))) +
  labs(x = "Filing half-year (2019H2 = 2019Q4 only; 2022Q1 = transition quarter)", y = "Coefficient on Russia's ban coverage (per SD), base 2021H2",
       colour = NULL,
       caption = paste0("PPML, unit + quarter FE (triple difference: unit x country, country x quarter, unit x quarter FE), quarterly panels 2019Q4-2024Q4; ",
                        "95% CIs clustered by unit.\nTreatment: Russia's EU ban coverage at end-2023 (z-scored) in both countries. Pooled effect: post = 2022Q2-2024Q4, ",
                        "2022Q1 dropped. RI: coverage permuted across units (1,000 draws).\nPre: joint test of the 2019H2-2021H1 coefficients, pairs cluster bootstrap-t ",
                        "(499 draws) and clustered Wald. Ukraine's window starts after its fee increase of 19 July 2019.")) +
  theme_paper() + theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 7))
save_figure(p, "fig98_ukraine_placebo_quarterly", width = 12, height = 7.5)
