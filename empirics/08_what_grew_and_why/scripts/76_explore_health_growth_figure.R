# 76_explore_health_growth_figure.R: fig91 and fig92 from the tables of 75_explore_health_growth_sources.py (kept
# separate so that figure edits do not re-run the decomposition). Who drove the post-2022 rise in health patents?
# fig91 (a) inventor-level health and other-field output before and after, war episode and pre-war benchmark, split
#           into incumbents (continuing / exited), switchers and newcomers; (b) health output by holder type.
# fig92 yearly health patents of the holders with the largest increases.
# Input : empirics/08_what_grew_and_why/tables/health_growth_sources.csv, health_growth_inventor_holdertype.csv,
#         health_growth_top_holders_yearly.csv
# Output: empirics/08_what_grew_and_why/figures/fig91_health_growth_sources, fig92_health_growth_top_holders
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
src <- read_csv(file.path(TAB_DIR, "health_growth_sources.csv"), show_col_types = FALSE)
ht <- read_csv(file.path(TAB_DIR, "health_growth_inventor_holdertype.csv"), show_col_types = FALSE)
yr <- read_csv(file.path(TAB_DIR, "health_growth_top_holders_yearly.csv"), show_col_types = FALSE)
G <- c("incumbent, continuing" = "Incumbents, still active", "incumbent, exited" = "Incumbents, stopped",
       "switcher" = "Switchers from other fields", "newcomer" = "Newcomers (no earlier patent)")
COL <- c("Incumbents, still active" = "#0072B2", "Incumbents, stopped" = "grey70",
         "Switchers from other fields" = "#009E73", "Newcomers (no earlier patent)" = "#E69F00")
EP <- c("benchmark: 2015-17 -> 2019-20" = "Pre-war benchmark\n2015-17 -> 2019-20", "war: 2019-21 -> 2023-24" = "War\n2019-21 -> 2023-24")
stopifnot(all(names(G) %in% src$group), all(names(EP) %in% src$episode))

a <- src %>% filter(unit == "inventors") %>%
  select(sector, episode, group, pre, post) %>% pivot_longer(c(pre, post), names_to = "period", values_to = "v") %>%
  filter(v > 0) %>%
  mutate(group = factor(G[group], rev(G)), episode = factor(EP[episode], EP),
         period = factor(ifelse(period == "pre", "Before", "After"), c("Before", "After")),
         sector = factor(ifelse(sector == "health", "Health fields", "Other fields"), c("Health fields", "Other fields")))
tot <- a %>% group_by(sector, episode, period) %>% summarise(v = sum(v), .groups = "drop") %>%
  group_by(sector, episode) %>% mutate(lab = ifelse(period == "After", sprintf("%+.0f%%", 100 * (v / v[period == "Before"] - 1)), ""))
pa <- ggplot(a, aes(period, v, fill = group)) + geom_col(width = 0.7) +
  geom_text(data = tot, aes(period, v, label = lab), inherit.aes = FALSE, vjust = -0.4, size = 3) +
  facet_grid(sector ~ episode, scales = "free_y") + scale_fill_manual(values = COL, breaks = unname(G)) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(x = NULL, y = "Inventor-applications per year", fill = NULL, title = "(a) Before and after, by inventor history") +
  theme_paper() + guides(fill = guide_legend(nrow = 2))

HT <- c(university = "Universities", research = "Research institutes", firm = "Firms", individual = "Individuals")
b <- ht %>% filter(holder_type_mode %in% names(HT)) %>%
  transmute(h = holder_type_mode, Before = pre_all, `incumbent, continuing` = incumbent, newcomer, switcher) %>%
  pivot_longer(-h, names_to = "group", values_to = "v") %>%
  mutate(period = factor(ifelse(group == "Before", "2019-21", "2023-24"), c("2019-21", "2023-24")),
         group = factor(ifelse(group == "Before", "All, before", G[group]), c("All, before", rev(G))),
         h = factor(HT[h], HT))
btot <- b %>% group_by(h, period) %>% summarise(v = sum(v), .groups = "drop") %>% group_by(h) %>%
  mutate(lab = ifelse(period == "2023-24", sprintf("%+.0f%%", 100 * (v / v[period == "2019-21"] - 1)), ""))
pb <- ggplot(b, aes(period, v, fill = group)) + geom_col(width = 0.7) +
  geom_text(data = btot, aes(period, v, label = lab), inherit.aes = FALSE, vjust = -0.4, size = 3) +
  facet_wrap(~ h, nrow = 1) + scale_fill_manual(values = c("All, before" = "grey45", COL), guide = "none") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(x = NULL, y = "Health inventor-applications per year", title = "(b) Health fields, by type of holder (war episode)") +
  theme_paper()

p <- pa / pb + plot_layout(heights = c(1.6, 1)) +
  plot_annotation(caption = paste0(
    "Domestic Russian invention applications 2010-2025 (inventor panel, IV1-IV4); inventor = full name with patronymic; each inventor gets the full weight ",
    "of each application,\nsplit equally over its WIPO fields. Health: fields 13 medical technology, 14 organic fine chemistry, 15 biotechnology, 16 pharmaceuticals, ",
    "18 food chemistry. Before/after: mean per year\nof the first/second window. Incumbents: health (or other-field) applications from 2010 to the end of the first window; ",
    "switchers: applications only in the other sector; newcomers: none.\nPercent: change of the total. (b) Grey: all inventors before; holder type = most frequent type of the inventor's applications in the year."),
    theme = theme(plot.caption = element_text(hjust = 0, size = 7.5, colour = "grey30")))
save_figure(p, "fig91_health_growth_sources", width = 10, height = 9)

yr <- yr %>% group_by(label) %>% mutate(post = mean(health_patents[year %in% 2023:2024]) - mean(health_patents[year %in% 2019:2021])) %>%
  ungroup() %>% mutate(label = fct_reorder(label, -post))
p2 <- ggplot(yr, aes(year, health_patents)) +
  annotate("rect", xmin = 2021.5, xmax = 2025.5, ymin = -Inf, ymax = Inf, fill = "grey92") +
  geom_col(fill = "#0072B2", width = 0.75) + facet_wrap(~ label, ncol = 3, scales = "free_y") +
  scale_x_continuous(breaks = seq(2012, 2025, 4)) +
  labs(x = "Filing year", y = "Health patents (fractional)",
       caption = paste0("Granted domestic invention patents by filing year, first holder; health part of each patent (share of its WIPO fields that are health ",
                        "fields).\nHolders with the largest increase in health patents from 2019-21 to 2023-24; spelling variants of a holder's name merged. ",
                        "Shaded: 2022 onwards. 2025 incomplete (grant lag).\nPerm State University: mostly serial patents on the medical use of synthesised compounds (A61K, A61P, C07D).")) +
  theme_paper()
save_figure(p2, "fig92_health_growth_top_holders", width = 10, height = 7)
