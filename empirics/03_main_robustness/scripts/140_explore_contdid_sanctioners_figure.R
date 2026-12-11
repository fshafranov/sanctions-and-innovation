# 140_explore_contdid_sanctioners_figure.R: figures for the continuous-treatment DiD by sanctioner (CD2, 9 Dec 2026), from
# the tables of 139_robust_contdid_sanctioners.R, in the style of fig123 (Callaway, Goodman-Bacon and Sant'Anna,
# Figures 5 and 8): curve, 95% pointwise interval (dark), 95% uniform band (light).
# fig155_contdid_sanctioners_curves  ATT(d) relative to the sanctioner's bottom-quartile fields and ACRT(d), quadratic,
#                                    one row per sanctioner (US, EU, UK, Other, Total); export bans, list weighting, ALP
# fig156_contdid_sanctioners_es      event studies of the level parameter (relative to the bottom quartile) and the
#                                    slope, linear, with 95% pointwise intervals
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(patchwork))
SANC <- c(US = "US", EU = "EU", UK = "UK", Other = "Other (Japan, Korea, Taiwan)", Total = "Total (all four)")
cv <- read_csv(file.path(TAB_DIR, "contdid_sanctioners_curves.csv"), show_col_types = FALSE) %>%
  filter(ref == "bottom quartile", spec == "quadratic") %>%
  mutate(plo = est - 1.96 * se, phi = est + 1.96 * se, ulo = est - crit_uniform * se, uhi = est + crit_uniform * se,
         s = factor(SANC[sanctioner], SANC),
         p = factor(if_else(param == "att", "ATT(d) relative to the bottom quartile", "ACRT(d), per unit of coverage"),
                    c("ATT(d) relative to the bottom quartile", "ACRT(d), per unit of coverage")))
ov <- read_csv(file.path(TAB_DIR, "contdid_sanctioners_overall.csv"), show_col_types = FALSE) %>%
  filter(ref == "bottom quartile", spec == "quadratic") %>% mutate(s = factor(SANC[sanctioner], SANC))
lab <- bind_rows(
  ov %>% transmute(s, p = "ATT(d) relative to the bottom quartile", txt = sprintf("ATT %+.3f (%.3f)", att, att_se)),
  ov %>% transmute(s, p = "ACRT(d), per unit of coverage", txt = sprintf("ACRT per SD %+.3f (%.3f)", acrt_per_sd, acrt_per_sd_se))) %>%
  mutate(p = factor(p, levels(cv$p)))
g <- ggplot(cv, aes(dose_value, est)) +
  geom_ribbon(aes(ymin = ulo, ymax = uhi), fill = "#c6dbef") + geom_ribbon(aes(ymin = plo, ymax = phi), fill = "#8db6d9") +
  geom_line(colour = "#08306b", linewidth = 0.9) + geom_hline(yintercept = 0, linetype = "dotted") +
  geom_text(data = lab, aes(x = -Inf, y = Inf, label = txt), hjust = -0.05, vjust = 1.4, size = 2.6) +
  facet_grid(s ~ p, scales = "free_y") +
  labs(x = "End-2023 export-ban coverage of the sanctioner (ALP map, list weighting)", y = NULL,
       caption = paste("contdid, quadratic in the dose; comparison: each sanctioner's 9 least-covered fields (coded untreated). Dark: 95% pointwise;",
                       "light: 95% uniform band (multiplier bootstrap). Outcome: patents relative to the field's 2015-21 mean, 2015-2024.", sep = "\n")) +
  theme_classic(base_size = 10) + theme(strip.background = element_blank(), strip.text = element_text(face = "bold"),
                                        plot.caption = element_text(hjust = 0))
save_figure(g, "fig155_contdid_sanctioners_curves", width = 9, height = 11)

es <- read_csv(file.path(TAB_DIR, "contdid_sanctioners_es.csv"), show_col_types = FALSE) %>%
  mutate(s = factor(SANC[sanctioner], SANC),
         p = factor(if_else(param == "level", "Level, relative to the bottom quartile", "Slope (ACRT)"),
                    c("Level, relative to the bottom quartile", "Slope (ACRT)")))
g2 <- ggplot(es, aes(year, est)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = est - 1.96 * se, ymax = est + 1.96 * se), width = 0, linewidth = 0.7, colour = "#4682b4") +
  geom_point(size = 1.2, colour = "#08306b") +
  facet_grid(p ~ s, scales = "free_y") + scale_x_continuous(breaks = seq(2016, 2024, 4)) +
  labs(x = NULL, y = NULL, caption = "contdid event studies, linear in the dose, varying base period; 95% pointwise intervals (the package reports no uniform band here). Export bans, list weighting, ALP map; comparison: each sanctioner's bottom quartile.") +
  theme_classic(base_size = 10) + theme(strip.background = element_blank(), strip.text = element_text(face = "bold"),
                                        plot.caption = element_text(hjust = 0))
save_figure(g2, "fig156_contdid_sanctioners_es", width = 12, height = 5)
