# 146_explore_main_total_supplier_figure.R: event studies of the main field design with the new main dose (Total
# supplier export-ban coverage, 2023Q1), EU and US supplier coverage separately, and Total at end-2023, from the tables of 145_analyze_main_total_supplier.R.
# fig160_main_total_supplier_es   one panel per dose; colours: industry map (blue), product-name map (orange), ALP map
#                                 (aqua); panel text: pooled 2022-25 effect (SE), bootstrap and Wald pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "main_total_supplier.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "main_total_supplier_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
D <- unique(res$dose)

e <- es %>% mutate(map = factor(M[map], M), dose = factor(dose, D), x = year + (as.integer(map) - 2) * 0.17)
lab <- res %>% mutate(map = factor(M[map], M), dose = factor(dose, D), k = as.integer(map) - 1,
                      txt = sprintf("%+.3f (%.3f); pre p boot %.2f, Wald %.2f", beta, se, pre_boot_p, pre_wald_p))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~dose, ncol = 2) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
       title = "Main design with Total supplier export-ban coverage, three maps",
       caption = "PPML, field and year FE; 95% CIs clustered by field. Pooled 2022-25 effect (SE); pre p: bootstrap-t and Wald tests of the leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig160_main_total_supplier_es", width = 11, height = 7.5)
