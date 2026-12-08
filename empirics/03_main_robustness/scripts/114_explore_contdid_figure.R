# 114_explore_contdid_figure.R: figures for the continuous-treatment DiD (CD1, 8 Dec 2026), from the tables and estimate
# objects of 113_robust_contdid.R.
# fig123_contdid_curves_<dose>  ATT(d) relative to the low group and ACRT(d), fields (quadratic) and subclasses (cubic and
#     CCK), near-zero reference group, in the style of Callaway, Goodman-Bacon and Sant'Anna (Figures 5 and 8): curve,
#     95% pointwise interval (dark) and 95% uniform band (light). One figure per dose (end2023, 2023Q1).
# fig124_contdid_weights  dose distribution among treated units and the TWFE weights on ACRT(d) (as their Figure 6).
# fig125_contdid_event_study  event studies of the level (relative to the low group) and slope parameters, end-2023 dose,
#     with the package's own plot (autoplot, from ptetools).
# fig126_contdid_package_<dose>  the same curves as fig123 with the package's own plot (contdid::ggcont_did).
# For a test run, set OUT_DIR to the folder 113 wrote to; figures then go there too.
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages({ library(contdid); library(patchwork) })
if (nzchar(Sys.getenv("OUT_DIR"))) TAB_DIR <- FIG_DIR <- Sys.getenv("OUT_DIR")
save_fig <- function(p, name, w, h) {
  if (nzchar(Sys.getenv("OUT_DIR"))) ggsave(file.path(FIG_DIR, paste0(name, ".pdf")), p, width = w, height = h)
  else save_figure(p, name, width = w, height = h)
}

curves <- read_csv(file.path(TAB_DIR, "contdid_curves.csv"), show_col_types = FALSE)
weights <- read_csv(file.path(TAB_DIR, "contdid_weights.csv"), show_col_types = FALSE)
obj <- readRDS(file.path(TAB_DIR, "contdid_results.rds"))
XLAB <- c(end2023 = "End-2023 ban coverage (ALP map)", `2023Q1` = "Ban coverage in force, 2023Q1 (ALP map)")
LOW <- c(fields = "pharmaceuticals, biotechnology, medical technology", subclasses = "subclasses with coverage < 0.02")

paper_panel <- function(lv, sp, ds, prm) {
  d <- curves %>% filter(level == lv, spec == sp, dose == ds, ref == "near zero", param == prm) %>%
    mutate(plo = est - 1.96 * se, phi = est + 1.96 * se, ulo = est - crit_uniform * se, uhi = est + crit_uniform * se)
  stopifnot(nrow(d) > 0)
  ggplot(d, aes(dose_value, est)) +
    geom_ribbon(aes(ymin = ulo, ymax = uhi), fill = "#c6dbef") + geom_ribbon(aes(ymin = plo, ymax = phi), fill = "#8db6d9") +
    geom_line(colour = "#08306b", linewidth = 1) + geom_hline(yintercept = 0, linetype = "dotted") +
    labs(x = XLAB[[ds]], title = sprintf("%s, %s: %s", str_to_sentence(lv), sp,
                                         if (prm == "att") paste("ATT(d) relative to", LOW[[lv]]) else "ACRT(d)"),
         y = if (prm == "att") "Effect on patents / pre-war level,\nrelative to the low group" else "Average causal response\n(per unit of coverage)") +
    theme_classic(base_size = 10) + theme(plot.title = element_text(size = 8.5))
}
for (ds in c("end2023", "2023Q1")) {
  p <- (paper_panel("fields", "quadratic", ds, "att") | paper_panel("fields", "quadratic", ds, "acrt")) /
       (paper_panel("subclasses", "cubic", ds, "att") | paper_panel("subclasses", "cubic", ds, "acrt")) /
       (paper_panel("subclasses", "CCK (2 periods)", ds, "att") | paper_panel("subclasses", "CCK (2 periods)", ds, "acrt"))
  p <- p + plot_annotation(caption = "Dark: 95% pointwise interval; light: 95% uniform band (multiplier bootstrap). Outcome: patents relative to the unit's 2015-21 mean; 2015-2024.")
  save_fig(p, paste0("fig123_contdid_curves_", ds), 10, 10)

  pick <- function(lv, sp) obj$res[[which(obj$runs$level == lv & obj$runs$spec == sp & obj$runs$dose == ds & obj$runs$ref == "near zero")]]
  pk <- function(lv, sp) {
    r <- pick(lv, sp)
    (ggcont_did(r$lv, type = "att") + ggtitle(paste0(str_to_sentence(lv), ", ", sp, ": ATT(d) relative to the low group"))) /
      (ggcont_did(r$sl, type = "acrt") + ggtitle(paste0(str_to_sentence(lv), ", ", sp, ": ACRT(d)")))
  }
  p <- (pk("fields", "quadratic") | pk("subclasses", "cubic")) & theme(plot.title = element_text(size = 8.5))
  save_fig(p, paste0("fig126_contdid_package_", ds), 10, 8)
}

w <- weights %>% filter(dose == "end2023") %>%
  mutate(what = recode(what, twfe_weight_acrt = "TWFE weight on ACRT(d)", density_treated = "Density of dose among treated"),
         level = recode(level, fields = "Fields (low group: coverage < 0.05)", subclasses = "Subclasses (low group: coverage < 0.02)"))
p <- ggplot(w, aes(dose_value, value, linetype = what)) + geom_line(colour = "#4682b4", linewidth = 0.9) +
  geom_vline(aes(xintercept = mean_dose), linetype = "dotted", colour = "grey40") +
  geom_hline(yintercept = 0, colour = "#e34a33", linetype = "dotted") + facet_wrap(~ level) +
  scale_linetype_manual(values = c("solid", "dotted"), name = NULL) +
  labs(x = XLAB[["end2023"]], y = "Weight / density", caption = "Vertical line: mean dose (low group at 0).") +
  theme_classic(base_size = 10) + theme(legend.position = "bottom")
save_fig(p, "fig124_contdid_weights", 9, 4.2)

ix <- function(lv, prm) which(obj$es_grid$level == lv & obj$es_grid$dose == "end2023" & obj$es_grid$param == prm)
p <- ((autoplot(obj$es[[ix("fields", "level")]]) + ggtitle("Fields: relative to coverage < 0.05")) |
      (autoplot(obj$es[[ix("fields", "slope")]]) + ggtitle("Fields: slope"))) /
     ((autoplot(obj$es[[ix("subclasses", "level")]]) + ggtitle("Subclasses: relative to coverage < 0.02")) |
      (autoplot(obj$es[[ix("subclasses", "slope")]]) + ggtitle("Subclasses: slope")))
p <- p & theme(plot.title = element_text(size = 9))
save_fig(p, "fig125_contdid_event_study", 10, 7)
