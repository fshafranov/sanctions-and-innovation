# 161_explore_had_subclass_figure.R: event studies of the heterogeneous adoption design at subclass level (diff-diff),
# all subclasses and without health, from 160_robust_had_subclass.py (15 Dec 2026).
# fig169_had_subclass_es  one panel per sample; colours: industry map (blue), product-name map (orange), ALP map (aqua);
#                         effects in log(1 + patents) per unit of coverage (product-name, ALP: relative to zero coverage,
#                         WAS; industry: relative to the least-covered subclasses); anchor 2021, unweighted; panel text:
#                         two-period estimate unweighted and weighted by pre-war patents (SE), and the joint Stute
#                         pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "had_subclass.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "had_subclass_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (vs least covered)", text = "Product-name map (vs zero)", alp = "ALP map (vs zero)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
S <- unique(res$sample)
e <- es %>% select(sample, map, year, att, se) %>%
  bind_rows(expand_grid(sample = S, map = names(M)) %>% mutate(year = 2021L, att = 0, se = 0)) %>%
  mutate(map = factor(M[map], M), sample = factor(sample, S), x = year + (as.integer(map) - 2) * 0.17)
pre <- res %>% filter(row == "pre-tests") %>% select(sample, map, pretrends_joint_p)
lab <- res %>% filter(row != "pre-tests") %>% select(sample, map, row, estimate, se) %>%
  mutate(w = if_else(str_detect(row, "unweighted"), "u", "w")) %>% select(-row) %>%
  pivot_wider(names_from = w, values_from = c(estimate, se)) %>% left_join(pre, by = c("sample", "map")) %>%
  mutate(map = factor(M[map], M), sample = factor(sample, S), k = as.integer(map) - 1,
         txt = sprintf("%+.2f (%.2f); weighted %+.2f (%.2f); pre p %.2f", estimate_u, se_u, estimate_w, se_w, pretrends_joint_p))
p <- ggplot(e, aes(x, att, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = att - 1.96 * se, ymax = att + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~sample, ncol = 2) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Effect on log(1 + patents) per unit of coverage", colour = NULL,
       title = "Heterogeneous adoption design at subclass level (diff-diff), Total supplier ban coverage 2023Q1",
       caption = "Event study unweighted, anchor 2021, 95% CIs. Text: two-period estimate (2015-21 vs 2022-25), unweighted and weighted by pre-war patents; joint Stute test of the 2015-20 placebos.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig169_had_subclass_es", width = 12, height = 5.2)
