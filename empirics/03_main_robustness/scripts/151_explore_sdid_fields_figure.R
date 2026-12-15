# 151_explore_sdid_fields_figure.R: yearly dose slope of the per-field synthetic DiD gaps (14 Dec 2026), from the tables
# of 150_robust_sdid_fields.R.
# fig162_sdid_fields_es   one panel per donor pool; colours: industry map (blue), product-name map (orange), ALP map
#                         (aqua); panel text: cross-field slope of the per-field effect (SE) and Wald pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "sdid_fields_dose_es.csv"), show_col_types = FALSE)
dose <- read_csv(file.path(TAB_DIR, "sdid_fields_dose.csv"), show_col_types = FALSE) %>% filter(weights == "none")
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
P <- c("same field" = "Donors: same field abroad (main)", "same field, no CN/TR" = "Same field abroad, without China and Turkey",
       "same field, no UA" = "Same field abroad, without Ukraine",
       "all fields" = "Donors: all fields abroad")

e <- es %>% mutate(map = factor(M[map], M), pool = factor(P[pool], P), x = year + (as.integer(map) - 2) * 0.17)
lab <- dose %>% left_join(distinct(es, pool, map, pre_wald_p), by = c("pool", "map")) %>%
  mutate(map = factor(M[map], M), pool = factor(P[pool], P), k = as.integer(map) - 1,
         txt = sprintf("%+.3f (%.3f); pre p Wald %.2f", b, se, pre_wald_p))
p <- ggplot(e, aes(x, b, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = b - 1.96 * se, ymax = b + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~pool, ncol = 2) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Russia-minus-synthetic gap per SD of coverage", colour = NULL,
       title = "Synthetic DiD per field from other countries' patents: gap by Total supplier ban coverage (2023Q1)",
       caption = "Yearly OLS slope of the 35 per-field gaps on coverage, 95% CIs clustered by field. Text: slope of the per-field 2022-24 effect (HC1 SE); Wald test of the 2015-21 slopes.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig162_sdid_fields_es", width = 11, height = 7.5)
