# 126_explore_placebo_countries_figure.R: figures for the country placebo (QC2, 9 Dec 2026), from the tables of
# 125_robust_placebo_countries.R (no estimation here). Maps overlaid: industry blue, product-name orange, ALP aqua.
# fig139_placebo_countries_es   event study per country (national offices; Russia first), Russia's coverage x year,
#                               panel text: Ban x Post (SE) per map and the cluster-Wald p of the leads
# fig140_placebo_countries_dist pooled Ban x Post per country with 95% CIs, countries sorted by the industry-map
#                               estimate; Russia marked; columns: national offices / PCT
source(here::here("empirics", "common", "00_setup.R"))
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
did <- read_csv(file.path(TAB_DIR, "placebo_countries_did.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "placebo_countries_es.csv"), show_col_types = FALSE)

nat <- did %>% filter(source == "national offices")
ord <- c("RU", nat %>% filter(map == "industry", country != "RU") %>% arrange(beta) %>% pull(country))
e <- es %>% filter(source == "national offices") %>%
  bind_rows(nat %>% distinct(country, map) %>% mutate(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0)) %>%
  mutate(country = factor(country, ord), map = factor(M[map], M), x = year + c(-0.2, 0, 0.2)[as.integer(map)])
lab <- nat %>% arrange(match(map, names(M))) %>% group_by(country) %>%
  summarise(txt = paste(sprintf("%s %+.3f (%.3f) p %.2f", c(industry = "Ind.", text = "Name", alp = "ALP")[map], beta, se, pre_wald_p),
                        collapse = "\n"), .groups = "drop") %>% mutate(country = factor(country, ord))
g1 <- ggplot(e, aes(x, estimate, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey60") +
  geom_pointrange(aes(ymin = conf.low, ymax = conf.high), size = 0.2) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1.15, size = 2.2) +
  scale_colour_manual(values = COL, name = NULL) + facet_wrap(~country, ncol = 5, scales = "free_y") +
  scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  labs(x = NULL, y = "Russia's ban coverage x year (PPML, per SD), base 2021",
       caption = paste("Each panel: that country's resident filings at its national office (Russia: Rospatent register), field and year FE,",
                       "95% CIs clustered by field. p: cluster Wald, 2015-20 = 0 (over-rejects with 35 clusters).")) +
  theme_bw(base_size = 9) + theme(legend.position = "bottom")
ggsave(file.path(FIG_DIR, "fig139_placebo_countries_es.pdf"), g1, width = 13, height = 8.5)
ggsave(file.path(FIG_DIR, "fig139_placebo_countries_es.png"), g1, width = 13, height = 8.5, dpi = 200)

rk <- did %>% filter(map == "industry") %>% group_by(source) %>% mutate(rank = rank(beta, ties.method = "first")) %>%
  ungroup() %>% select(source, country, rank)
d2 <- did %>% inner_join(rk, by = c("source", "country")) %>%
  mutate(lab = paste(source, country, sep = "|"), lab = reorder(lab, rank),
         map = factor(M[map], M), source = factor(source, c("national offices", "PCT"),
                                                 c("National offices (Russia: Rospatent register)", "PCT applications")))
g2 <- ggplot(d2, aes(beta, lab, colour = map)) +
  geom_vline(xintercept = 0, colour = "grey50") +
  geom_pointrange(aes(xmin = beta - 1.96 * se, xmax = beta + 1.96 * se), size = 0.2, position = position_dodge(width = 0.6)) +
  geom_point(data = d2 %>% filter(country == "RU", map == M[1]), aes(x = -Inf), shape = 62, size = 4, colour = "black") +
  scale_colour_manual(values = COL, name = NULL) + facet_wrap(~source, scales = "free_y") +
  scale_y_discrete(labels = function(x) sub(".*\\|", "", x)) +
  labs(x = "Ban x Post with Russia's coverage (PPML, per SD); arrow: Russia", y = NULL,
       caption = "Countries sorted by the industry-map estimate. Field and year FE per country; 95% CIs clustered by field.") +
  theme_bw(base_size = 9) + theme(legend.position = "bottom")
ggsave(file.path(FIG_DIR, "fig140_placebo_countries_dist.pdf"), g2, width = 10, height = 8)
ggsave(file.path(FIG_DIR, "fig140_placebo_countries_dist.png"), g2, width = 10, height = 8, dpi = 200)
