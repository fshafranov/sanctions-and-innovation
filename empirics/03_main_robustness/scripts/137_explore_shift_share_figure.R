# 137_explore_shift_share_figure.R: event-study figures for the shift-share reading of ban coverage (SS1, 9 Dec 2026),
# from the tables of 135_robust_shift_share_products.R and 136_robust_shift_share_recentered.R.
# fig153_shift_share_es       patents on actual vs recentered coverage (EU bans shuffled within HS chapters), per SD of
#                             actual coverage; rows: fields (field + year FE), subclasses (subclass + year FE),
#                             subclasses within fields (subclass + field x year FE); three maps (industry blue, product-
#                             name orange, ALP aqua); panel text: pooled 2022-25 effect (SE), Wald p of the leads.
# fig154_shift_share_imports  product-level first stage: imports of banned vs unbanned products of the same HS chapter,
#                             by source (West, China, other, total), product + chapter x year FE.
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "shift_share_recentered_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
ROWS <- c("field|field + year FE" = "Fields\nfield + year FE",
          "subclass|subclass + year FE" = "Subclasses\nsubclass + year FE",
          "subclass|subclass + field x year FE" = "Subclasses within fields\nsubclass + field x year FE")
TR <- c(raw = "Actual coverage", recentered = "Recentered coverage (shuffled within HS chapters)")

e <- es %>% mutate(row = factor(ROWS[paste(level, fe, sep = "|")], ROWS), col = factor(TR[treatment], TR),
                   map = factor(M[map], M), x = year + (as.integer(map) - 2) * 0.17)
lab <- e %>% distinct(row, col, map, pooled, pooled_se, pre_wald_p) %>%
  mutate(txt = sprintf("%+.3f (%.3f); pre p %.2f", pooled, pooled_se, pre_wald_p), k = as.integer(map) - 1)
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_grid(row ~ col) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.45))) + coord_cartesian(ylim = c(-0.35, 0.3)) +
  labs(x = NULL, y = "Effect per SD of actual coverage, base 2021", colour = NULL,
       title = "Patents on actual and recentered EU ban coverage, three maps",
       caption = "PPML; 95% CIs clustered by field (fields) or subclass. Recentered = coverage minus its mean over 500 shuffles of the ban decisions within HS chapters. Pooled 2022-25 effect (SE); pre p: Wald test of the leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig153_shift_share_es", width = 10.5, height = 9)

fs <- read_csv(file.path(TAB_DIR, "shift_share_first_stage_es.csv"), show_col_types = FALSE) %>%
  filter(fe == "chapter x year FE")
pf <- read_csv(file.path(TAB_DIR, "shift_share_first_stage.csv"), show_col_types = FALSE) %>% filter(fe == "chapter x year FE")
S <- c(west = "West (sanctioning countries)", china = "China", other = "Other countries", total = "Total")
fs <- fs %>% mutate(src = factor(S[source], S))
lab2 <- pf %>% left_join(distinct(fs, source, pre_wald_p), by = "source") %>% mutate(src = factor(S[source], S),
  txt = sprintf("2022-24: %+.2f (%.2f), %+.0f%%; pre p %.2f", pi, se, pct, pre_wald_p))
p2 <- ggplot(fs, aes(year, beta)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45, colour = "#2a78d6") +
  geom_point(size = 1.3, colour = "#2a78d6") +
  geom_text(data = lab2, aes(x = 2014.7, y = Inf, label = txt), vjust = 1.5, hjust = 0, size = 2.5) +
  facet_wrap(~src, nrow = 1) + scale_x_continuous(breaks = seq(2015, 2024, 3)) +
  scale_y_continuous(expand = expansion(mult = c(0.05, 0.2))) +
  labs(x = NULL, y = "Log imports, banned vs unbanned product, base 2021",
       title = "Imports of banned products relative to unbanned products of the same HS chapter",
       caption = "PPML on Russia's imports by HS07 product and source (BACI, exporters' reports); product and chapter x year FE; 95% CIs clustered by HS heading. Banned = share of the product under the EU bans at end-2023.") +
  theme_paper() + theme(plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p2, "fig154_shift_share_imports", width = 11, height = 3.8)
