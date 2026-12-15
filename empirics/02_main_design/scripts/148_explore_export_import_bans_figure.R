# 148_explore_export_import_bans_figure.R: event studies of export and import bans estimated jointly, for Total, EU
# and US (2023Q1 doses, HS 28-97), from the tables of 147_analyze_export_import_bans.R.
# fig161_export_import_bans_es    rows: Total, EU, US; columns: export-ban dose, import-ban dose (same regression);
#                                 colours: industry map (blue), product-name map (orange), ALP map (aqua); panel text:
#                                 pooled 2022-25 effect (SE), bootstrap and Wald pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "export_import_bans.csv"), show_col_types = FALSE) %>%
  filter(model == "joint", imp_sample == "manuf")
es <- read_csv(file.path(TAB_DIR, "export_import_bans_es.csv"), show_col_types = FALSE) %>%
  filter(model == "joint", imp_sample == "manuf")
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
G <- c(Total = "Total", EU = "EU", US = "US")
TT <- c(exp = "Export bans (supplier)", imp = "Import bans (share of world exports)")

e <- es %>% mutate(map = factor(M[map], M), group = factor(G[group], G), term = factor(TT[dose], TT),
                   x = year + (as.integer(map) - 2) * 0.17)
lab <- res %>% mutate(map = factor(M[map], M), group = factor(G[group], G), term = factor(TT[term], TT),
                      k = as.integer(map) - 1, txt = sprintf("%+.3f (%.3f); pre p boot %.2f, Wald %.2f", beta, se, pre_boot_p, pre_wald_p))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_grid(group ~ term) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Effect per SD of coverage, base 2021", colour = NULL,
       title = "Export and import bans in one regression, 2023Q1 coverage, three maps",
       caption = "PPML, field and year FE; export and import doses jointly; 95% CIs clustered by field. Pooled 2022-25 effect (SE); pre p: bootstrap-t and Wald tests of each dose's leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig161_export_import_bans_es", width = 11, height = 9)
