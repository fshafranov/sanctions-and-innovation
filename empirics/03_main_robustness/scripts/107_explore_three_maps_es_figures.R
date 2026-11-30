# 107_explore_three_maps_es_figures.R: event-study figures on three product-to-field maps (MAP3, 1 Dec 2026), from the
# tables of 106_robust_three_maps_es.R. Colours: industry map (blue, main), product-name map (orange), ALP map (aqua).
# Panel text: pooled effect 2022-25 (SE) and the Wald test of the leads, one line per map.
# fig116_three_maps_main      main design: field + year FE; field + sector x year FE
# fig117_three_maps_quartiles Q2, Q3, Q4 vs the least-covered quartile (quartiles of each map)
# fig118_three_maps_holders   firms, universities, research institutes, individuals
# fig119_three_maps_firms     all firms, established, large established, non-firms; all fields / least-covered quartile dropped
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "three_maps_es_all.csv"), show_col_types = FALSE)
pl <- read_csv(file.path(TAB_DIR, "three_maps_es_pooled.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)

draw <- function(fam, labs_panel, name, title, width, height, rows = NULL, ncol = NULL, ylim = c(-0.45, 0.35)) {
  f <- function(x) {
    x <- x %>% filter(family == fam) %>% mutate(map = factor(M[map], M))
    if (is.null(rows)) x %>% mutate(col = factor(labs_panel[panel], labs_panel))
    else x %>% separate(panel, c("pc", "pr"), sep = "\\|") %>% mutate(col = factor(labs_panel[pc], labs_panel), row = factor(rows[pr], rows))
  }
  e <- f(es) %>% mutate(x = year + (as.integer(map) - 2) * 0.17)
  lab <- f(pl) %>% mutate(txt = sprintf("%+.3f (%.3f); pre p %.2f", beta, se, pre_wald_p), k = as.integer(map) - 1)
  p <- ggplot(e, aes(x, beta, colour = map)) +
    geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
    geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
    geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
    geom_point(size = 1.2) +
    geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
    scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
    scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) + coord_cartesian(ylim = ylim) +
    labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL, title = title,
         caption = "PPML; 95% CIs clustered by field. Coverage: EU export bans at end-2023, share of 2019-21 Western imports. Pooled effect 2022-25 (SE); pre p: Wald test of the leads.") +
    theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
  p <- if (is.null(rows)) p + facet_wrap(~col, ncol = ncol) else p + facet_grid(row ~ col)
  save_figure(p, name, width = width, height = height)
}

draw("main", c("Field and year FE" = "Field and year FE (pre-registered)", "Field and sector x year FE" = "Field and sector x year FE"),
     "fig116_three_maps_main", "Main design on three product-to-field maps", 10, 4.6, ylim = c(-0.18, 0.15))
draw("quartile", c("Q2 vs Q1" = "Quartile 2 vs least-covered quartile", "Q3 vs Q1" = "Quartile 3 vs least-covered", "Q4 vs Q1" = "Quartile 4 (most covered) vs least-covered"),
     "fig117_three_maps_quartiles", "Patents by ban-coverage quartile on three maps", 12, 5, ylim = c(-0.6, 0.4))
draw("holder", c(firm = "Firms", university = "Universities", research = "Research institutes", individual = "Individuals"),
     "fig118_three_maps_holders", "Main design by holder type on three maps", 12, 6, ylim = c(-0.27, 0.22))
draw("firm", c(firms_all = "All firms", firms_estab = "Firms established 2012-16", firms_large = "Large established firms", nonfirm = "Non-firms"),
     "fig119_three_maps_firms", "Firm groups on three maps, with and without the least-covered quartile", 12.5, 7.5,
     rows = c("all fields" = "All 35 fields", "Q1 dropped" = "Least-covered quartile dropped"))
