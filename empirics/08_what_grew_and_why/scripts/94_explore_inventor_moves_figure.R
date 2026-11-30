# 94_explore_inventor_moves_figure.R: fig105, inventor-level moves between fields by year (IM1), from the yearly
# rolling tables of 93_explore_inventor_moves.py (redrawn 28 Nov 2026 as lines by year instead of before/after bars,
# user request). For each filing year t: continuing inventors = applications in t-3..t-1 and in t; earlier main field =
# largest field share in t-3..t-1.
# (a) share of year-t output in the other coverage group (from high- into low-coverage fields, and the reverse);
#     dashed = uncommon surnames only
# (b) the same as flows: inventor-applications per year moving between the groups
# (c) share of year-t output outside the earlier main field, by the coverage of that field
# Output: empirics/08_what_grew_and_why/figures/fig105_inventor_moves
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(patchwork))
y <- read_csv(file.path(TAB_DIR, "inventor_moves_yearly.csv"), show_col_types = FALSE)
stopifnot(nrow(y) == 24)
D <- c(hl = "From high- into low-coverage fields", lh = "From low- into high-coverage fields")
col <- setNames(c("#0072B2", "#D55E00"), D)
vl <- geom_vline(xintercept = 2021.5, linetype = "dotted")
xs <- scale_x_continuous(breaks = seq(2013, 2024, 2))
a <- y %>% transmute(sample, year, hl = into_low_from_high, lh = 1 - into_low_from_low) %>% pivot_longer(c(hl, lh)) %>%
  mutate(name = factor(D[name], D))
pa <- ggplot(a, aes(year, 100 * value, colour = name, linetype = sample)) + vl + geom_line(linewidth = 0.7) +
  geom_point(data = ~ filter(.x, sample == "all"), size = 1) +
  scale_colour_manual(values = col) + scale_linetype_manual(values = c(all = "solid", "uncommon surnames" = "dashed"), guide = "none") +
  xs + scale_y_continuous(limits = c(0, 30)) +
  labs(title = "(a) Output moving to the other group", subtitle = "% of continuing inventors' output in year t",
       x = NULL, y = "%", colour = NULL) + theme_paper()
b <- y %>% filter(sample == "all") %>% transmute(year, hl = flow_high_to_low_per_year, lh = flow_low_to_high_per_year) %>%
  pivot_longer(-year) %>% mutate(name = factor(D[name], D))
pb <- ggplot(b, aes(year, value, colour = name)) + vl + geom_line(linewidth = 0.7) + geom_point(size = 1) +
  scale_colour_manual(values = col) + xs + scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  labs(title = "(b) Flows", subtitle = "Inventor-applications per year", x = NULL, y = NULL, colour = NULL) + theme_paper()
G <- c(outside_from_high = "Earlier main field: high coverage", outside_from_low = "Earlier main field: low coverage")
cc <- y %>% filter(sample == "all") %>% select(year, all_of(names(G))) %>% pivot_longer(-year) %>% mutate(name = factor(G[name], G))
pc <- ggplot(cc, aes(year, 100 * value, colour = name)) + vl + geom_line(linewidth = 0.7) + geom_point(size = 1) +
  scale_colour_manual(values = setNames(c("#0072B2", "#D55E00"), G)) + xs + scale_y_continuous(limits = c(30, 60)) +
  labs(title = "(c) Output outside the earlier main field", subtitle = "% of continuing inventors' output in year t", x = NULL, y = "%", colour = NULL) +
  theme_paper()
p <- (pa | pb | pc) + plot_layout(guides = "keep") + plot_annotation(
  caption = paste0("Russian domestic invention applications by filing year (inventor panel; inventor = full name with patronymic), fractional over WIPO fields. ",
                   "Continuing inventors in year t: applications in t-3..t-1 and in t\n(about 18,000-21,000 a year); earlier main field = largest field share in t-3..t-1. ",
                   "High/low coverage: above/below the median field (EU ban coverage end-2023, industry map). Dotted: 2022.\nPanel (a) dashed: inventors with uncommon surnames only (fewer homonyms)."),
  theme = theme(plot.caption = element_text(hjust = 0, size = 8)))
p <- p & theme(legend.position = "bottom", legend.direction = "vertical")
save_figure(p, "fig105_inventor_moves", width = 13, height = 5.5)
