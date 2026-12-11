# 144_explore_subclass_three_maps_figure.R: figures for the subclass-level main design and own vs rest of field on the
# three maps (SUB3, 11 Dec 2026), from the tables of 143_robust_subclass_three_maps.R.
# fig158_subclass_three_maps_es   event studies, one panel per dose (2023Q1 main, end-2023), the three maps in their colours
#                                 (industry blue, product-name orange, ALP aqua); panel text: pooled 2022-25 effect per SD
#                                 (SE), clustered Wald p of the leads
# fig159_subclass_own_rest_es     own vs rest-of-field event studies, 2023Q1 dose, one panel per map, own (filled) and rest
#                                 (open, lighter) side by side in the same panel;
#                                 panel text: pooled coefficient from the joint model (SE), clustered Wald p of the leads
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "subclass_three_maps.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "subclass_three_maps_es.csv"), show_col_types = FALSE)
ores <- read_csv(file.path(TAB_DIR, "subclass_own_rest.csv"), show_col_types = FALSE)
oes <- read_csv(file.path(TAB_DIR, "subclass_own_rest_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
PT <- c("2023Q1" = "Dose: coverage in force in 2023Q1 (main)", end2023 = "Dose: coverage at end-2023")
pv <- function(x) ifelse(is.na(x), "n/a", sprintf("%.2f", x))

p_cap1 <- "PPML, subclass and year FE; all subclasses with domestic invention patents in 2015-21; 95% CIs clustered by subclass. Coverage z-scored across subclasses. Pooled 2022-25 effect (SE); pre-trend p: clustered Wald test of the leads 2015-20."
p_cap2 <- "PPML, subclass and year FE, both exposures in one model, all subclasses with patents in 2015-21; 95% CIs clustered by WIPO field (rest of field varies between fields). Rest of field: import-weighted coverage of the other subclasses in the subclass's WIPO field. Pooled 2022-25 coefficient (SE) from the joint model; pre-trend p: field-clustered Wald test of the leads 2015-20."
# ---- fig158: main design at subclass level --------------------------------------------------------------------------
e <- es %>% mutate(map = factor(M[map], M), pt = factor(PT[point], PT), x = year + (as.integer(map) - 2) * 0.17)
lab <- res %>% mutate(map = factor(M[map], M), pt = factor(PT[point], PT), k = as.integer(map) - 1,
                      txt = sprintf("%+.3f (%.3f); pre-trend p %s; %d subclasses",
                                    beta, se, pv(pre_wald_p), n_subclasses))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.4, show.legend = FALSE) +
  facet_wrap(~pt, ncol = 2) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
       title = "Main design at the IPC subclass level, three maps",
       caption = "PPML, subclass and year FE; all subclasses with domestic invention patents in 2015-21; 95% CIs clustered by subclass. Coverage z-scored across subclasses. Pooled 2022-25 effect (SE); pre-trend p: clustered Wald test of the leads 2015-20.") +
  theme_paper() + theme(legend.position = "bottom", plot.caption = element_text(hjust = 0)) +
  labs(caption = str_wrap(p_cap1, 170))
save_figure(p, "fig158_subclass_three_maps_es", width = 11, height = 4.8)

# ---- fig159: own vs rest of field, both in the same panel -------------------------------------------------------------
TERM <- c(own = "Own subclass", rest = "Rest of field")
o <- oes %>% filter(point == "2023Q1") %>%
  mutate(map = factor(M[map], M), term = factor(TERM[term], TERM), x = year + if_else(term == TERM[["own"]], -0.15, 0.15))
ol <- ores %>% filter(point == "2023Q1", model == "own + rest") %>%
  mutate(map = factor(M[map], M), term = factor(TERM[term], TERM), k = as.integer(term) - 1,
         txt = sprintf("%s: %+.3f (%.3f); pre-trend p %s", term, beta, se, pv(pre_wald_p)))
p2 <- ggplot(o, aes(x, beta, colour = map, shape = term, alpha = term)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.5, fill = "white", stroke = 0.7) +
  geom_text(data = ol, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35,
            inherit.aes = FALSE, colour = "grey15") +
  facet_wrap(~map, ncol = 3) + scale_colour_manual(values = COL, guide = "none") +
  scale_shape_manual(values = setNames(c(16, 21), TERM)) + scale_alpha_manual(values = setNames(c(1, 0.55), TERM)) +
  scale_x_continuous(breaks = seq(2015, 2025, 2)) + scale_y_continuous(expand = expansion(mult = c(0.03, 0.3))) +
  labs(x = NULL, y = "Effect per 10 pp of coverage, base 2021", shape = NULL, alpha = NULL,
       title = "Own subclass vs rest of field, 2023Q1 dose, three maps", caption = str_wrap(p_cap2, 170)) +
  theme_paper() + theme(legend.position = "bottom", plot.caption = element_text(hjust = 0))
save_figure(p2, "fig159_subclass_own_rest_es", width = 11, height = 4.6)
