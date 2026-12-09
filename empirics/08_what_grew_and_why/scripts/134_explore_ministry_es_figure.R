# 134_explore_ministry_es_figure.R: figures for the ministry test (MT1, 9 Dec 2026), from the tables of
# 132_explore_ministry_holders.py and 133_analyze_ministry_es.R (no estimation here).
# fig151_ministry_groups  patents per year by supervisor group (Ministry of Health, medical bodies under other
#                         supervisors, other state universities and institutes), index 2015-21 mean = 100;
#                         facets: all patents, health-field part, the rest
# fig152_ministry_es      PPML event studies, base 2021, 95% CIs clustered by holder; rows: outcome; columns:
#                         comparison; panel text: pooled DiD (SE), % and pre-test p (cluster Wald)
source(here::here("empirics", "common", "00_setup.R"))
GRP <- c(moh = "Ministry of Health", med_other = "Medical, other supervisor", other = "Other state universities and institutes")
GCOL <- setNames(c("#2a78d6", "#eb6834", "#8a8984"), GRP)
OUT <- c(patents = "All patents", health = "Health-field part", nonhealth = "Other fields")
CMP <- c(moh_vs_med_other = "Ministry of Health vs medical, other supervisor",
         moh_vs_other = "Ministry of Health vs other state bodies",
         med_other_vs_other = "Medical, other supervisor vs other state bodies")

g <- read_csv(file.path(TAB_DIR, "ministry_group_year.csv"), show_col_types = FALSE) %>%
  pivot_longer(c(patents, health, nonhealth), names_to = "outcome", values_to = "n") %>%
  group_by(group, outcome) %>% mutate(idx = 100 * n / mean(n[between(year, 2015, 2021)])) %>% ungroup() %>%
  filter(between(year, 2015, 2024)) %>% mutate(group = factor(GRP[group], GRP), outcome = factor(OUT[outcome], OUT))
p1 <- ggplot(g, aes(year, idx, colour = group)) +
  geom_hline(yintercept = 100, colour = "grey70") + geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey60") +
  geom_line(linewidth = 1) + facet_wrap(~outcome, nrow = 1) + scale_colour_manual(values = GCOL, name = NULL) +
  scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  labs(x = NULL, y = "Patents per year, index (2015-21 mean = 100)",
       caption = "State universities and research institutes active in 2015-21, by supervisor named in the holder's name; first holder, filing years 2015-2024.") +
  theme_paper()
save_figure(p1, "fig151_ministry_groups", width = 10, height = 4)

es <- read_csv(file.path(TAB_DIR, "ministry_es.csv"), show_col_types = FALSE)
did <- read_csv(file.path(TAB_DIR, "ministry_did.csv"), show_col_types = FALSE)
e <- es %>% bind_rows(es %>% distinct(comparison, outcome) %>% mutate(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0)) %>%
  mutate(comparison = factor(CMP[comparison], CMP), outcome = factor(OUT[outcome], OUT))
lab <- did %>% mutate(comparison = factor(CMP[comparison], CMP), outcome = factor(OUT[outcome], OUT),
                      txt = sprintf("DiD %+.3f (%.3f), %+.0f%%\npre-test p (Wald) %.2f", beta, se, pct, pre_wald_p))
p2 <- ggplot(e, aes(year, estimate)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_vline(xintercept = 2021.5, linetype = 2, colour = "grey60") +
  geom_pointrange(aes(ymin = conf.low, ymax = conf.high), colour = "#2a78d6", size = 0.25) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt), hjust = 0, vjust = 1.2, size = 2.6, colour = "grey20") +
  facet_grid(outcome ~ comparison) + scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  labs(x = NULL, y = "PPML coefficient (log points), base 2021",
       caption = "Holder and year fixed effects; 95% CIs clustered by holder; pre-test of 2015-20 = 0 by cluster Wald.") +
  theme_paper()
save_figure(p2, "fig152_ministry_es", width = 11, height = 7.5)
