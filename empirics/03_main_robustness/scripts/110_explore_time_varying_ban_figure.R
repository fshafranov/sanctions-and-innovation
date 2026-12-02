# 110_explore_time_varying_ban_figure.R: figure for the time-varying ban coverage (TV1, 2 Dec 2026), from the tables of
# 109_robust_time_varying_ban.R. Colours: industry map (blue, main), product-name map (orange), ALP map (aqua).
# fig121_time_varying_ban (three maps; ALP in aqua) (a) DIDHAD by year: effects 2022-25 and placebos 2017-20 relative to 2021, per SD of
#     end-2023 coverage, with the estimator's robust 95% CIs; panel text: TWFE with the yearly time-varying dose (SE) and
#     the Wald p of the pre-war leads. (b) Pooled TWFE estimates by period scheme and specification, with the
#     pre-registered estimate (fixed end-2023 coverage) for reference.
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(patchwork))
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)

had <- read_csv(file.path(TAB_DIR, "time_varying_ban_had.csv"), show_col_types = FALSE) %>%
  filter(scheme == "year", !trends_lin, treatment == "cov22", is.na(error)) %>%
  mutate(l = as.integer(str_extract(term, "\\d+$")), year = ifelse(str_starts(term, "Effect"), 2021 + l, 2021 - l),
         map = factor(M[map], M))
stopifnot(nrow(had) == 24)
had <- bind_rows(had, tibble(year = 2021, estimate_per_sd23 = 0, ci_lo_per_sd23 = 0, ci_hi_per_sd23 = 0, map = factor(M, M)))
tw <- read_csv(file.path(TAB_DIR, "time_varying_ban.csv"), show_col_types = FALSE)
pre <- read_csv(file.path(TAB_DIR, "time_varying_ban_pre.csv"), show_col_types = FALSE) %>%
  filter(scheme == "year", term == "Wald p, leads = 0") %>% select(map, lead_p = estimate)
lab <- tw %>% filter(scheme == "year", spec == "2022 bans (main)") %>% inner_join(pre, by = "map") %>% arrange(match(map, names(M)))
stopifnot(nrow(lab) == 3)
sub <- sprintf("TWFE with the yearly dose: industry %+.3f (%.3f), product-name %+.3f (%.3f), ALP %+.3f (%.3f); pre-war leads p %.2f / %.2f / %.2f",
               lab$beta_per_sd23[1], lab$se_per_sd23[1], lab$beta_per_sd23[2], lab$se_per_sd23[2],
               lab$beta_per_sd23[3], lab$se_per_sd23[3], lab$lead_p[1], lab$lead_p[2], lab$lead_p[3])

pa <- ggplot(had %>% mutate(x = year + (as.integer(map) - 2) * 0.22), aes(x, estimate_per_sd23, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = ci_lo_per_sd23, ymax = ci_hi_per_sd23), width = 0, linewidth = 0.45) +
  geom_point(size = 1.4) +
  scale_colour_manual(values = COL) + scale_x_continuous(breaks = 2017:2025) +
  coord_cartesian(ylim = c(-0.45, 0.35)) +
  labs(x = NULL, y = "Effect per SD of coverage, base 2021", colour = NULL,
       title = "(a) Heterogeneous-adoption DiD by year (DIDHAD)", subtitle = sub) +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.subtitle = element_text(size = 8.5))

SPEC <- c("2022 bans (main)" = "2022 bans", "2022 bans, + period slopes on 2014 dose" = "+ control for 2014 list",
          "2022 bans, lagged one year" = "Lagged one year", "incl. 2014 list: dose added from 2022" = "Incl. 2014 list")
SCH <- c(quarter = "Quarters", year = "Years", package = "Package intervals")
pb_d <- tw %>% filter(spec %in% names(SPEC)) %>%
  mutate(row = paste0(SCH[scheme], ": ", SPEC[spec]), map = factor(M[map], M)) %>%
  bind_rows(tw %>% filter(str_starts(spec, "pre-registered")) %>% mutate(row = "Pre-registered: end-2023 coverage", map = factor(M[map], M)))
ord <- c("Pre-registered: end-2023 coverage", as.vector(outer(SCH, SPEC, function(a, b) paste0(a, ": ", b))))
pb_d <- pb_d %>% filter(row %in% ord) %>% mutate(row = factor(row, rev(ord[ord %in% row])))
pb <- ggplot(pb_d, aes(beta_per_sd23, row, colour = map)) +
  geom_vline(xintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_errorbar(aes(xmin = beta_per_sd23 - 1.96 * se_per_sd23, xmax = beta_per_sd23 + 1.96 * se_per_sd23), width = 0,
                orientation = "y", linewidth = 0.45, position = position_dodge(width = 0.7)) +
  geom_point(size = 1.3, position = position_dodge(width = 0.7)) +
  scale_colour_manual(values = COL) +
  labs(x = "Effect per SD of coverage (TWFE, PPML)", y = NULL, colour = NULL, title = "(b) Pooled estimates by time unit") +
  theme_paper() + theme(legend.position = "none", plot.title.position = "plot")

p <- (pa | pb) + plot_layout(widths = c(1.15, 1)) +
  plot_annotation(title = "Ban coverage that follows the sanctions packages",
                  caption = "Coverage by the 2022 EU bans in force, per SD of end-2023 coverage; 95% CIs (DIDHAD: robust bias-corrected, cut at the panel edge; TWFE: clustered by field).",
                  theme = theme(plot.title = element_text(face = "bold"), plot.caption = element_text(hjust = 0)))
save_figure(p, "fig121_time_varying_ban", width = 12.5, height = 6)
