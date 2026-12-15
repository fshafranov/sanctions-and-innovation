# 159_explore_had_main_figure.R: event study of the heterogeneous adoption design (diff-diff, design
# continuous_near_d_lower) for the main field design, from 158_robust_had_main.py (15 Dec 2026).
# fig168_had_main_es   event study with the main dose (2023Q1); colours: industry map (blue), product-name map (orange), ALP map (aqua); effects in log
#                      points per unit of coverage above the least-covered field (WAS_d_lower), anchor 2021; panel text:
#                      two-period WAS_d_lower (SE), per SD, and the joint Stute pre-trend p, for the main dose and for
#                      the post-war mean 2022-25 (two-period estimate only)
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "had_main.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "had_main_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
D <- unique(res$dose)
e <- es %>% select(map, year, att, se) %>% bind_rows(tibble(map = names(M), year = 2021L, att = 0, se = 0)) %>%
  mutate(map = factor(M[map], M), x = year + (as.integer(map) - 2) * 0.17)
pre <- res %>% filter(row == "pre-tests") %>% select(dose, map, pretrends_joint_p)
lab <- res %>% filter(row != "pre-tests") %>% select(-pretrends_joint_p) %>% left_join(pre, by = c("dose", "map")) %>%
  mutate(map = factor(M[map], M), k = (as.integer(map) - 1) + 3.6 * (dose != D[1]),
         txt = sprintf("%s: %+.2f (%.2f), per SD %+.3f; pre-trend p (Stute) %.2f",
                       if_else(dose == D[1], "2023Q1", "mean 2022-25"), estimate, se, per_sd, pretrends_joint_p))
p <- ggplot(e, aes(x, att, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = att - 1.96 * se, ymax = att + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.5, show.legend = FALSE) +
  scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.55))) +
  labs(x = NULL, y = "Effect on log patents per unit of coverage\nabove the least-covered field", colour = NULL,
       title = "Heterogeneous adoption design (diff-diff), Total supplier ban coverage, 35 fields",
       caption = "Event study: main dose (2023Q1). WAS relative to the least-covered field, local linear; anchor 2021; 95% CIs.\nText: two-period estimates (2015-21 vs 2022-25) for the main dose and for mean coverage 2022-25 (no event study for it); joint Stute test of the 2015-20 placebos.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig168_had_main_es", width = 10, height = 6)
