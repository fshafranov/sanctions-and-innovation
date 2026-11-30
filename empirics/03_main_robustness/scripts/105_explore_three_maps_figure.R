# 105_explore_three_maps_figure.R: fig115, the main estimates on three product-to-field maps (MAP3, 30 Nov 2026), from
# the tables of 104_robust_three_maps.R. Left: event study of the main design for each map. Right: pooled effects of
# the main design, the quartile contrasts against the least-covered quartile, and the designs that drop that quartile
# (all holders, firms, established firms, large established firms, non-firms), by map.
# Output: empirics/03_main_robustness/figures/fig115_three_maps
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
res <- read_csv(file.path(TAB_DIR, "three_maps.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "three_maps_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)", `mean z` = "Mean of the three")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a", "grey30"), M)
es <- es %>% mutate(map = factor(M[map], M), x = year + (as.integer(map) - 2.5) * 0.12)
p1 <- ggplot(es, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.3) +
  scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL, subtitle = "Main design, all 35 fields") +
  theme_paper()
ROWS <- c("main|all holders" = "Main design", "Q2 vs Q1|all holders" = "Q2 vs least-covered Q1", "Q3 vs Q1|all holders" = "Q3 vs Q1",
          "Q4 vs Q1|all holders" = "Q4 vs Q1", "Q1 dropped|all holders" = "Q1 dropped: all holders", "Q1 dropped|firms_all" = "Q1 dropped: all firms",
          "Q1 dropped|firms_estab" = "Q1 dropped: established firms", "Q1 dropped|firms_large" = "Q1 dropped: large established firms",
          "Q1 dropped|nonfirm" = "Q1 dropped: non-firms")
d <- res %>% mutate(row = ROWS[paste(spec, group, sep = "|")]) %>% filter(!is.na(row)) %>%
  mutate(row = factor(row, rev(ROWS)), map = factor(M[map], M), y = as.numeric(row) + (2.5 - as.integer(map)) * 0.17)
p2 <- ggplot(d, aes(beta, y, colour = map)) +
  geom_vline(xintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_errorbar(aes(xmin = beta - 1.96 * se, xmax = beta + 1.96 * se), orientation = "y", width = 0, linewidth = 0.45) +
  geom_point(size = 1.3) +
  scale_y_continuous(breaks = seq_along(levels(d$row)), labels = levels(d$row)) +
  scale_colour_manual(values = COL) +
  labs(x = "Pooled effect 2022-25 (per SD; quartile rows: log difference)", y = NULL, colour = NULL, subtitle = "Pooled estimates") +
  theme_paper() + theme(panel.grid.major.y = element_blank())
p <- (p1 | p2) + plot_layout(guides = "collect", widths = c(1, 1.15)) +
  plot_annotation(title = "The main effect does not depend on the map; the variation among heavily banned fields does not carry it",
                  caption = "PPML, field and year FE; 95% CIs clustered by field. Coverage: EU export bans at end-2023, share of 2019-21 Western imports. Q1 = each map's least-covered quartile.",
                  theme = theme(plot.caption = element_text(hjust = 0), plot.title = element_text(size = 12))) &
  theme(legend.position = "bottom")
save_figure(p, "fig115_three_maps", width = 12, height = 5.8)
