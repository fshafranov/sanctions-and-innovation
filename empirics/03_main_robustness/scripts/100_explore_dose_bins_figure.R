# 100_explore_dose_bins_figure.R: fig111, event studies by coverage quartile relative to the least-covered quartile
# (CD1, 30 Nov 2026), from the tables of 99_robust_dose_bins.R. Columns: quartiles 2-4 vs quartile 1; rows: PPML (main)
# and OLS on log counts; colours: industry map (blue, main) and product-name map (orange). Panel text: pooled effect
# (SE) and the Wald pre-test of that quartile's leads.
# Output: empirics/03_main_robustness/figures/fig111_dose_bins_es
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "dose_bins_es.csv"), show_col_types = FALSE) %>% filter(bins == 4)
pb <- read_csv(file.path(TAB_DIR, "dose_bins.csv"), show_col_types = FALSE) %>% filter(bins == 4, bin > 1)
M <- c(industry = "Industry map", text = "Product-name map")
B <- c(`2` = "Quartile 2 vs 1", `3` = "Quartile 3 vs 1", `4` = "Quartile 4 (most covered) vs 1")
E <- c(PPML = "PPML (main)", `OLS log` = "OLS, log patents")
lab <- pb %>% left_join(es %>% distinct(map, estimator, bin, pre_wald_p_bin), by = c("map", "estimator", "bin")) %>%
  mutate(txt = sprintf("%+.3f (%.3f); pre p %.2f", beta, se, pre_wald_p_bin), k = as.integer(map == "text"))
f <- function(x) x %>% mutate(map = factor(M[map], M), bin = factor(B[as.character(bin)], B), estimator = factor(E[estimator], E))
p <- ggplot(f(es), aes(year + ifelse(map == M[1], -0.12, 0.12), beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.5) +
  geom_point(size = 1.5) +
  geom_text(data = f(lab), aes(x = 2014.6, y = Inf, label = txt, vjust = 1.5 + 1.5 * k), hjust = 0, size = 2.6, show.legend = FALSE) +
  facet_grid(estimator ~ bin) +
  scale_colour_manual(values = setNames(c("#2a78d6", "#eb6834"), M)) +
  scale_x_continuous(breaks = seq(2015, 2025, 2)) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.3))) +
  labs(x = NULL, y = "Difference from the least-covered quartile, base 2021", colour = NULL,
       title = "Patents by ban-coverage quartile, relative to the least-covered fields",
       caption = "35 WIPO fields in quartiles of EU ban coverage (end-2023); field and year FE; 95% CIs clustered by field. Pooled effect 2022-25 (SE); pre p: Wald test of that quartile's leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig111_dose_bins_es", width = 11, height = 6.5)
