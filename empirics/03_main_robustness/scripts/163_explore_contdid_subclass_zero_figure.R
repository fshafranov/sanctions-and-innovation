# 163_explore_contdid_subclass_zero_figure.R: figures for the subclass contdid against zero-coverage subclasses (162),
# in the style of Callaway, Goodman-Bacon and Sant'Anna (Figures 5, 6 and 8) and with the package's own plots, as 114.
# fig170_contdid_subclass_zero_curves_<sample>  ATT(d) relative to the zero-coverage subclasses and ACRT(d); rows:
#     product-name and ALP maps x cubic / CCK; curve, 95% pointwise interval (dark) and 95% uniform band (light).
# fig171_contdid_subclass_zero_weights  dose density among treated subclasses and the TWFE weights on ACRT(d).
# fig172_contdid_subclass_zero_es_<sample>  event studies of the level and slope parameters (cubic), package plot.
# fig173_contdid_subclass_zero_package  the cubic curves with the package's own plot (contdid::ggcont_did), all subclasses.
# <sample>: all, nohealth (WIPO fields 13-16 dropped).
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages({ library(contdid); library(patchwork) })

curves <- read_csv(file.path(TAB_DIR, "contdid_subclass_zero_curves.csv"), show_col_types = FALSE)
weights <- read_csv(file.path(TAB_DIR, "contdid_subclass_zero_weights.csv"), show_col_types = FALSE)
obj <- readRDS(file.path(TAB_DIR, "contdid_subclass_zero.rds"))
MAPS <- c(text = "product-name map", alp = "ALP map")
cap1 <- function(x) paste0(toupper(substr(x, 1, 1)), substring(x, 2))
SAMPLES <- c(all = "all subclasses", nohealth = "without health (fields 13-16)")
CAP <- "Dark: 95% pointwise; light: 95% uniform band (multiplier bootstrap). Outcome: patents / own 2015-21 mean; 2015-2024."

panel <- function(mp, smp, sp, prm) {
  d <- curves %>% filter(map == mp, sample == smp, spec == sp, param == prm) %>%
    mutate(plo = est - 1.96 * se, phi = est + 1.96 * se, ulo = est - crit_uniform * se, uhi = est + crit_uniform * se)
  stopifnot(nrow(d) > 0)
  ggplot(d, aes(dose_value, est)) +
    geom_ribbon(aes(ymin = ulo, ymax = uhi), fill = "#c6dbef") + geom_ribbon(aes(ymin = plo, ymax = phi), fill = "#8db6d9") +
    geom_line(colour = "#08306b", linewidth = 1) + geom_hline(yintercept = 0, linetype = "dotted") +
    labs(x = sprintf("Total supplier ban coverage, 2023Q1 (%s)", MAPS[[mp]]),
         title = sprintf("%s, %s: %s", cap1(MAPS[[mp]]), sp,
                         if (prm == "att") "ATT(d) vs zero-coverage subclasses" else "ACRT(d)"),
         y = if (prm == "att") "Effect on patents / pre-war level" else "Average causal response\n(per unit of coverage)") +
    theme_classic(base_size = 10) + theme(plot.title = element_text(size = 8.5))
}
for (s in names(SAMPLES)) {
  smp <- SAMPLES[[s]]
  rows <- lapply(c("text", "alp"), function(mp) lapply(c("cubic", "CCK (2 periods)"), function(sp)
    panel(mp, smp, sp, "att") | panel(mp, smp, sp, "acrt")))
  p <- wrap_plots(unlist(rows, recursive = FALSE), ncol = 1) + plot_annotation(title = cap1(smp), caption = CAP)
  save_figure(p, paste0("fig170_contdid_subclass_zero_curves_", s), width = 10, height = 12)

  ix <- function(mp, prm) which(obj$es_grid$map == mp & obj$es_grid$sample == smp & obj$es_grid$param == prm)
  p <- ((autoplot(obj$es[[ix("text", "level")]]) + ggtitle("Product-name map: level vs zero coverage")) |
        (autoplot(obj$es[[ix("text", "slope")]]) + ggtitle("Product-name map: slope"))) /
       ((autoplot(obj$es[[ix("alp", "level")]]) + ggtitle("ALP map: level vs zero coverage")) |
        (autoplot(obj$es[[ix("alp", "slope")]]) + ggtitle("ALP map: slope")))
  p <- p + plot_annotation(title = cap1(smp)) & theme(plot.title = element_text(size = 9))
  save_figure(p, paste0("fig172_contdid_subclass_zero_es_", s), width = 10, height = 7)
}

w <- weights %>%
  mutate(what = recode(what, twfe_weight_acrt = "TWFE weight on ACRT(d)", density_treated = "Density of dose among treated"),
         panel = paste0(cap1(MAPS[map]), ", ", sample))
p <- ggplot(w, aes(dose_value, value, linetype = what)) + geom_line(colour = "#4682b4", linewidth = 0.9) +
  geom_vline(aes(xintercept = mean_dose), linetype = "dotted", colour = "grey40") +
  geom_hline(yintercept = 0, colour = "#e34a33", linetype = "dotted") + facet_wrap(~ panel) +
  scale_linetype_manual(values = c("solid", "dotted"), name = NULL) +
  labs(x = "Total supplier ban coverage, 2023Q1", y = "Weight / density",
       caption = "Vertical line: mean dose (zero-coverage subclasses at 0).") +
  theme_classic(base_size = 10) + theme(legend.position = "bottom")
save_figure(p, "fig171_contdid_subclass_zero_weights", width = 9, height = 7)

pk <- function(mp) {
  r <- obj$fits[[which(obj$grid$map == mp & obj$grid$sample == "all subclasses" & obj$grid$spec == "cubic")]]
  (ggcont_did(r$lv, type = "att") + ggtitle(paste0(cap1(MAPS[[mp]]), ", cubic: ATT(d) vs zero coverage"))) /
    (ggcont_did(r$sl, type = "acrt") + ggtitle(paste0(cap1(MAPS[[mp]]), ", cubic: ACRT(d)")))
}
p <- (pk("text") | pk("alp")) & theme(plot.title = element_text(size = 8.5))
save_figure(p, "fig173_contdid_subclass_zero_package", width = 10, height = 8)
