# 103_explore_firm_channel_figure.R: fig114, event studies of the main design by holder group (FC1, 30 Nov 2026), from
# the tables of 102_robust_firm_channel.R. Columns: all firms, firms established in 2012-16, large established firms,
# non-firms (universities, research institutes, individuals); rows: all 35 fields, least-covered quartile dropped.
# Colours: industry map (blue, main), product-name map (orange). Panel text: pooled effect (SE) and lead Wald p.
# Output: empirics/03_main_robustness/figures/fig114_firm_channel_es
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "firm_channel_es.csv"), show_col_types = FALSE)
res <- read_csv(file.path(TAB_DIR, "firm_channel.csv"), show_col_types = FALSE)
G <- c(firms_all = "All firms", firms_estab = "Firms established 2012-16", firms_large = "Large established firms", nonfirm = "Non-firms")
S <- c(continuous = "All 35 fields", "continuous, Q1 dropped" = "Least-covered quartile dropped")
M <- c(industry = "Industry map", text = "Product-name map")
f <- function(x) x %>% filter(group %in% names(G), spec %in% names(S)) %>%
  mutate(group = factor(G[group], G), spec = factor(S[spec], S), map = factor(M[map], M))
lab <- f(res) %>% mutate(txt = sprintf("%+.3f (%.3f); pre p %.2f", beta, se, pre_wald_p), k = as.integer(map == M[2]))
p <- ggplot(f(es), aes(year + ifelse(map == M[1], -0.12, 0.12), beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.5) +
  geom_point(size = 1.4) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = 1.5 + 1.5 * k), hjust = 0, size = 2.4, show.legend = FALSE) +
  facet_grid(spec ~ group) +
  scale_colour_manual(values = setNames(c("#2a78d6", "#eb6834"), M)) +
  scale_x_continuous(breaks = seq(2015, 2025, 2)) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.3))) +
  coord_cartesian(ylim = c(-0.45, 0.45)) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
       title = "Which patent holders carry the main effect?",
       caption = "PPML, field and year FE; 95% CIs clustered by field; established-firm groups start in 2017 (defined on 2012-16 patents). Pooled effect 2022-25 (SE); pre p: Wald test of the leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig114_firm_channel_es", width = 12, height = 6.5)
