# 92_explore_priority2030_figure.R: fig104, Priority 2030 participants vs other universities (P1), from the tables of
# 91_explore_priority2030.R. (a) patents per year, absolute, by group, in low- and high-coverage fields; (b) event study,
# participant x year (PPML, base 2020) for all patents and the two field groups, pooled effect and pre-trend Wald p.
# Output: empirics/08_what_grew_and_why/figures/fig104_priority2030
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(patchwork))
tt <- read_csv(file.path(TAB_DIR, "p2030_totals.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "p2030_es.csv"), show_col_types = FALSE)
po <- read_csv(file.path(TAB_DIR, "p2030_pooled.csv"), show_col_types = FALSE)
G <- c(`TRUE` = "Priority 2030 participants", `FALSE` = "Other universities")
O <- c(all = "All patents", low = "Fields with low ban coverage", high = "Fields with high ban coverage")
a <- tt %>% pivot_longer(c(all, low, high), names_to = "o") %>%
  mutate(g = factor(G[as.character(participant)], G), o = factor(O[o], O))
pa <- ggplot(a, aes(app_year, value, colour = g)) +
  annotate("rect", xmin = 2020.5, xmax = 2021.5, ymin = -Inf, ymax = Inf, fill = "grey93") +
  geom_line(linewidth = 0.8) + geom_point(size = 1) + facet_wrap(~ o, nrow = 1) +
  scale_colour_manual(values = setNames(c("#0072B2", "#D55E00"), G)) +
  scale_x_continuous(breaks = seq(2015, 2025, 2)) + scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  labs(title = "(a) Patents per year", x = NULL, y = "Patents", colour = NULL) + theme_paper()
fmt <- function(p) ifelse(p < 0.001, "<0.001", sprintf("%.3f", p))
lab <- po %>% mutate(o = factor(O[outcome], O), txt = sprintf("Pooled 2021-25: %.3f (%.3f), %+.0f%%, p %s\nPre-trend Wald p %s", beta, se, pct, fmt(p), fmt(pre_wald_p)))
pb <- ggplot(es %>% mutate(o = factor(O[outcome], O)), aes(year, beta)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2020.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), colour = "#0072B2", size = 0.25) +
  geom_text(data = lab, aes(x = 2014.8, y = Inf, label = txt), hjust = 0, vjust = 1.3, size = 2.5) +
  facet_wrap(~ o, nrow = 1) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.35))) +
  labs(title = "(b) Participants relative to other universities", x = "Filing year", y = "PPML coefficient, base 2020") + theme_paper()
p <- pa / pb + plot_annotation(caption = paste0(
  "Russian domestic invention patents of universities (first holder), by filing year; 2024-25: grants so far. 333 universities with >= 5 patents in 2015-19 ",
  "and >= 1 in 2020-21; participants (117) = current\nPriority 2030 list (no entry year), renamed and merged universities joined to predecessors. ",
  "Low/high ban coverage: below/above the median field (industry map), fractional. PPML, university + year FE, SEs clustered by university.\n",
  "Shaded: 2021, programme start (decree May, selection Sep-Oct). Pre-trend: clustered Wald test of 2015-2019 (no bootstrap)."),
  theme = theme(plot.caption = element_text(hjust = 0, size = 8)))
save_figure(p, "fig104_priority2030", width = 12, height = 8)
