# 124_explore_q1_countries_figure.R: figures for the cross-country Q1 test (QC1, 9 Dec 2026), from the tables of
# 123_analyze_q1_other_countries.R (no estimation here).
# fig137_q1_share_countries   share of each country's patents in its map's least-covered quartile (Q1), by year;
#                             Russia in black, other countries grey; rows: national offices / PCT; columns: maps
# fig138_q1_countries_es      triple-difference event study, Ban_f x 1{year} x Russia, all comparison countries; three maps
#                             overlaid (industry blue, product-name orange, ALP aqua); rows: country x year FE /
#                             country x sector x year FE; columns: national offices / PCT; panel text: pooled triple
#                             difference (SE) and cluster-Wald p of the leads per map
source(here::here("empirics", "common", "00_setup.R"))
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
SRC <- c("national offices (Russia: Rospatent)" = "National offices (Russia: Rospatent register)",
         "PCT applications (all countries)" = "PCT applications (one source for all countries)")

sh <- read_csv(file.path(TAB_DIR, "q1_countries_share.csv"), show_col_types = FALSE) %>%
  mutate(source = factor(SRC[source], SRC), map = factor(M[map], M), ru = office == "RU")
g1 <- ggplot(sh, aes(year, q1_share, group = office)) +
  geom_line(data = ~ filter(.x, !ru), colour = "grey70", linewidth = 0.4) +
  geom_line(data = ~ filter(.x, ru), colour = "black", linewidth = 1.2) +
  geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey50") +
  facet_grid(source ~ map, scales = "free_y") + scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  labs(x = NULL, y = "Share of patents in the least-covered quartile of fields (Q1)",
       caption = "Black: Russia; grey: other countries (national offices: 12; PCT: 34 with >= 200 applications a year). Filing years 2015-2024.") +
  theme_bw(base_size = 10)
ggsave(file.path(FIG_DIR, "fig137_q1_share_countries.pdf"), g1, width = 11, height = 6.5)
ggsave(file.path(FIG_DIR, "fig137_q1_share_countries.png"), g1, width = 11, height = 6.5, dpi = 200)

es <- read_csv(file.path(TAB_DIR, "q1_countries_es.csv"), show_col_types = FALSE) %>% filter(comparison == "all")
did <- read_csv(file.path(TAB_DIR, "q1_countries_did.csv"), show_col_types = FALSE) %>% filter(comparison == "all")
e <- es %>% bind_rows(es %>% distinct(source, map, fe) %>% mutate(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0)) %>%
  mutate(source = factor(SRC[source], SRC), map = factor(M[map], M), x = year + c(-0.2, 0, 0.2)[as.integer(map)])
lab <- did %>% filter(str_starts(spec, "Triple diff: Ban") | str_starts(spec, "Triple diff +")) %>%
  mutate(fe = if_else(str_detect(spec, "sector"), "country x sector x year", "country x year")) %>%
  inner_join(es %>% distinct(source, map, fe, pre_wald_p), by = c("source", "map", "fe")) %>%
  arrange(match(map, names(M))) %>% group_by(source, fe) %>%
  summarise(txt = paste(sprintf("%s %+.3f (%.3f), leads p %.2f", c(industry = "Ind.", text = "Name", alp = "ALP")[map], beta, se, pre_wald_p),
                        collapse = "\n"), .groups = "drop") %>% mutate(source = factor(SRC[source], SRC))
g2 <- ggplot(e, aes(x, estimate, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey60") +
  geom_pointrange(aes(ymin = conf.low, ymax = conf.high), size = 0.25) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1.15, size = 2.6) +
  scale_colour_manual(values = COL, name = NULL) + facet_grid(fe ~ source) + scale_x_continuous(breaks = 2015:2024) +
  labs(x = NULL, y = "Ban coverage x year x Russia (PPML, per SD), base 2021",
       caption = "Country x field and field x year FE; 95% CIs clustered by field (35). Leads p: cluster Wald, 2015-20 = 0 (over-rejects with 35 clusters).") +
  theme_bw(base_size = 10) + theme(legend.position = "bottom")
ggsave(file.path(FIG_DIR, "fig138_q1_countries_es.pdf"), g2, width = 11, height = 7)
ggsave(file.path(FIG_DIR, "fig138_q1_countries_es.png"), g2, width = 11, height = 7, dpi = 200)
