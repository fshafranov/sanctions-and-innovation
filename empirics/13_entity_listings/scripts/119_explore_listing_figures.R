# 119_explore_listing_figures.R: figures for the entity-listing event studies (EL1, 9 Dec 2026), from the tables of
# 118_analyze_listing_event_study.R (no estimation here). Leads blue, effects orange; panel text: ATT (SE), Wald p of
# the aggregated leads, and the numbers of listed and comparison organisations.
# fig132_listing_event_study  (a) B: listed vs never listed, holder type and field x year FE; (b) D: listed 2022-24 vs
#                             listed 2025-26
# fig133_listing_by_group     B within ownership groups (state, JSC, private) and holder types (firms, research institutes)
source(here::here("empirics", "common", "00_setup.R"))
att <- read_csv(file.path(TAB_DIR, "listing_att.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "listing_es.csv"), show_col_types = FALSE)

plot_es <- function(keys, labels, file, w, ncol = length(keys)) {
  e <- es %>% mutate(key = paste(spec, group, sep = " | ")) %>% filter(key %in% keys) %>% mutate(panel = factor(labels[key], labels))
  a <- att %>% mutate(key = paste(spec, group, sep = " | ")) %>% filter(key %in% keys) %>% mutate(panel = factor(labels[key], labels),
    txt = sprintf("ATT %+.3f (SE %.3f)\nPre-trend Wald p = %.3f\n%d listed, %d comparison", att, se, pre_wald_p, treated, comparison))
  stopifnot(nrow(a) == length(keys))
  g <- ggplot(e, aes(rel, estimate, colour = rel >= 0)) +
    geom_hline(yintercept = 0, colour = "grey50") + geom_vline(xintercept = -0.5, linetype = 2, colour = "grey60") +
    geom_pointrange(aes(ymin = ci_low, ymax = ci_high), size = 0.3) +
    scale_colour_manual(values = c(`FALSE` = "#2a78d6", `TRUE` = "#eb6834"), guide = "none") +
    geom_text(data = a, aes(x = -8, y = Inf, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1.2, size = 2.8) +
    facet_wrap(~panel, ncol = ncol, scales = "free_y") + scale_x_continuous(breaks = -8:2) +  # own y axes: the private group swings widely
    labs(x = "Years relative to first listing (US Entity List or SDN, EU, UK); -8 and +2 binned",
         y = "PPML coefficient (log points)",
         caption = "Sun-Abraham PPML, organisation FE, 95% CIs clustered by organisation; organisations with >= 3 inventions 2008-13; 2008-2024.") +
    theme_bw(base_size = 10)
  ggsave(file.path(FIG_DIR, paste0(file, ".pdf")), g, width = w, height = 4.2)
  ggsave(file.path(FIG_DIR, paste0(file, ".png")), g, width = w, height = 4.2, dpi = 200)
}
plot_es(c("B: A + field x year FE | all", "D: listed 2022-24 vs listed 2025-26 | all"),
        c("B: A + field x year FE | all" = "Listed vs never listed (holder type x year, field x year FE)",
          "D: listed 2022-24 vs listed 2025-26 | all" = "Listed 2022-24 vs listed 2025-26 (year FE)"),
        "fig132_listing_event_study", 10)
grp <- c("B by ownership | state" = "State by legal form", "B by ownership | jsc" = "Joint-stock companies",
         "B by ownership | private" = "Private (LLC, closed JSC)", "B by holder type | firm" = "Firms",
         "B by holder type | research" = "Research institutes")
plot_es(names(grp), grp, "fig133_listing_by_group", 15, ncol = 5)
