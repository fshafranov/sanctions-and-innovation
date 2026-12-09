# 117_explore_ownership_figure.R: event studies of the main field design by holder type and ownership (OW1, 9 Dec 2026),
# from the tables of 116_robust_ownership.R (no estimation here). Industry map blue, product-name orange, ALP aqua; panel
# text: Ban x Post (SE) and the joint pre-trend p (cluster Wald / pairs bootstrap-t) for each map, patents per year.
# fig130_ownership_by_type        universities, research institutes, firms, individuals
# fig131_ownership_by_owner       firms by ownership (state, JSC, private) and organisations by ownership
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "ownership_es.csv"), show_col_types = FALSE)
did <- read_csv(file.path(TAB_DIR, "ownership_did.csv"), show_col_types = FALSE) %>% filter(spec == "field + year FE")
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)

plot_groups <- function(groups, file, ncol) {
  e <- es %>% filter(group %in% groups) %>%
    bind_rows(expand_grid(group = groups, map = names(M)) %>% mutate(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0)) %>%
    mutate(group = factor(group, groups), map = factor(M[map], M), x = year + c(-0.22, 0, 0.22)[as.integer(map)])
  lab <- did %>% filter(group %in% groups) %>% group_by(group) %>% arrange(match(map, names(M))) %>%
    summarise(txt = paste0(sprintf("%s %+.3f (%.3f), pre p %.2f / %.2f", c("Ind.", "Name", "ALP")[seq_along(map)], beta, se,
                                   pre_wald_p, pre_boot_p), collapse = "\n") %>%
                paste0("\n~", format(round(patents_per_year_2015_21[1]), big.mark = ","), " patents/yr 2015-21"), .groups = "drop") %>%
    mutate(group = factor(group, groups))
  stopifnot(nrow(lab) == length(groups))
  g <- ggplot(e, aes(x, estimate, colour = map)) +
    geom_hline(yintercept = 0, colour = "grey50") + geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey60") +
    geom_pointrange(aes(ymin = conf.low, ymax = conf.high), size = 0.25) +
    geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1.15, size = 2.5) +
    scale_colour_manual(values = COL, name = NULL) + facet_wrap(~group, ncol = ncol, scales = "free_y") +
    scale_x_continuous(breaks = seq(2015, 2025, 2)) +
    labs(x = NULL, y = "PPML coefficient on ban coverage (per SD), base 2021",
         caption = "35 WIPO fields, field and year FE, 95% CIs clustered by field. Pre p: joint test 2015-20 = 0, cluster Wald / pairs bootstrap-t (B = 999).") +
    theme_bw(base_size = 10) + theme(legend.position = "bottom")
  ggsave(file.path(FIG_DIR, paste0(file, ".pdf")), g, width = 3.4 * ncol, height = 5.2)
  ggsave(file.path(FIG_DIR, paste0(file, ".png")), g, width = 3.4 * ncol, height = 5.2, dpi = 200)
}
plot_groups(c("Universities", "Research institutes", "Firms", "Individuals"), "fig130_ownership_by_type", 4)
plot_groups(c("Firms: state", "Firms: JSC", "Firms: private", "Organisations: state", "Organisations: JSC", "Organisations: private"),
            "fig131_ownership_by_owner", 3)
