# 142_explore_sanctioners_main_figure.R: event studies and a LaTeX table for the main field design with ban coverage by
# sanctioner on three maps (SC2, 9 Dec 2026), from the tables of 141_robust_sanctioners_main.R.
# fig157_sanctioners_main_es      one panel per sanctioner (US, EU, UK, Other, Total); colours: industry map (blue, main),
#                                 product-name map (orange), ALP map (aqua); panel text: pooled 2022-25 effect (SE) and
#                                 the Wald test of the leads
# tab_sanctioners_main.tex        pooled effects per SD of coverage, pre-trend p, and the joint (horse-race) regression
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "sanctioners_main.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "sanctioners_main_es.csv"), show_col_types = FALSE)
joint <- read_csv(file.path(TAB_DIR, "sanctioners_main_joint.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map (main)", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
SANC <- c(US = "US", EU = "EU", UK = "UK", Other = "Other (Japan, Korea, Taiwan)", Total = "Total (all four)")

e <- es %>% mutate(map = factor(M[map], M), s = factor(SANC[sanctioner], SANC), x = year + (as.integer(map) - 2) * 0.17)
lab <- res %>% mutate(map = factor(M[map], M), s = factor(SANC[sanctioner], SANC), k = as.integer(map) - 1,
                      txt = sprintf("%+.3f (%.3f); pre p %.2f", beta, se, pre_wald_p))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
  geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
  geom_point(size = 1.2) +
  geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35, show.legend = FALSE) +
  facet_wrap(~s, ncol = 3) + scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  scale_y_continuous(expand = expansion(mult = c(0.03, 0.42))) + coord_cartesian(ylim = c(-0.2, 0.15)) +
  labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
       title = "Main design with each sanctioner's export-ban coverage, three maps",
       caption = "PPML, field and year FE; 95% CIs clustered by field. Coverage: share of 2019-21 coalition imports in products the group bans at end-2023 (list weighting). Pooled 2022-25 effect (SE); pre p: Wald test of the leads.") +
  theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
save_figure(p, "fig157_sanctioners_main_es", width = 11, height = 7)

# ---- LaTeX table ---------------------------------------------------------------------------------------------------
MAPS <- c("industry", "text", "alp")
stars <- function(p) ifelse(p < 0.01, "^{***}", ifelse(p < 0.05, "^{**}", ifelse(p < 0.1, "^{*}", "")))
pv <- function(x) ifelse(x < 0.001, "$<0.001$", sprintf("$%.3f$", x))
row <- function(label, cells) paste0(label, " & ", paste(cells, collapse = " & "), " \\\\")
cell <- function(d, s, f) map_chr(MAPS, function(mp) f(d %>% filter(map == mp, (if ("sanctioner" %in% names(d)) sanctioner else term) == s)))
body <- unlist(lapply(names(SANC), function(s) c(
  row(SANC[[s]], cell(res, s, function(x) sprintf("$%.3f%s$", x$beta, stars(x$p)))),
  row("", cell(res, s, function(x) sprintf("(%.3f)", x$se))),
  row("\\quad pre-trend $p$", cell(res, s, function(x) pv(x$pre_wald_p))))))
jb <- unlist(lapply(c("US", "EU", "UK", "Other"), function(s) c(
  row(SANC[[s]], cell(joint, s, function(x) sprintf("$%.3f%s$", x$beta, stars(x$p)))),
  row("", cell(joint, s, function(x) sprintf("(%.3f)", x$se))))))
tab <- c("\\begin{tabular}{lccc}", "\\toprule", " & Industry map & Product-name map & ALP map \\\\", "\\midrule",
         "\\multicolumn{4}{l}{\\textit{A. One sanctioner at a time}} \\\\", body, "\\midrule",
         "\\multicolumn{4}{l}{\\textit{B. US, EU, UK and Other jointly}} \\\\", jb, "\\midrule",
         row("Fields $\\times$ years", rep("385", 3)), "\\bottomrule",
         "\\multicolumn{4}{p{0.95\\linewidth}}{\\footnotesize PPML, $E[P_{ft}]=\\exp(\\alpha_f+\\gamma_t+\\beta\\,\\mathrm{Ban}^G_f\\,\\mathrm{post}_t)$, domestic invention patents with official IPC, fractional counts, 35 fields, 2015--2025, post from 2022. $\\mathrm{Ban}^G_f$: share of the field's 2019--21 imports from the sanctioning coalition (HS 28--97) in products that group $G$ bans for export at end-2023, z-scored across fields; Other = Japan, South Korea, Taiwan; Total = all four. Standard errors clustered by field; $^{*}$ $p<0.10$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$. Pre-trend $p$: Wald test that the leads 2015--2020 of the event study (base 2021) are zero. Panel B: the four groups' coverages in one regression; they correlate at 0.83--0.98 with the EU's, so the panel is close to unidentified.} \\\\",
         "\\end{tabular}")
writeLines(tab, file.path(TAB_DIR, "tab_sanctioners_main.tex"))
