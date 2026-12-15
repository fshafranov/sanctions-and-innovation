# 157_explore_subclass_total_no_health_figure.R: event studies of the subclass-level main design with Total supplier
# coverage in 2023Q1, all subclasses and without the health subclasses (14 Dec 2026), from 156_robust_subclass_total_no_health.R.
# fig167_subclass_total_no_health_es  one panel per sample; colours: industry map (blue), product-name map (orange),
#                                     ALP map (aqua); panel text: pooled 2022-25 effect (SE) and Wald pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "subclass_total_no_health.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "subclass_total_no_health_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
S <- unique(res$sample)
e <- es %>% mutate(map = factor(M[map], M), sample = factor(sample, S), x = year + (as.integer(map) - 2) * 0.17)
lab <- res %>% mutate(map = factor(M[map], M), sample = factor(sample, S), k = as.integer(map) - 1,
                      txt = sprintf("%+.3f (%.3f); pre p Wald %.2f; %d subclasses", beta, se, pre_wald_p, n_subclasses))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~sample, ncol = 2) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
       title = "Subclass-level main design, Total supplier ban coverage (2023Q1): all subclasses and without health",
       caption = "PPML, subclass and year FE; 95% CIs clustered by subclass. Pooled 2022-25 effect (SE); Wald test of the leads 2015-2020.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig167_subclass_total_no_health_es", width = 11, height = 4.8)
