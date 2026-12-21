# 167_explore_input_relevant_figure.R: event studies of the main field design by outcome (all patents, input-relevant
# patents without clinical methods, strict and broad variants, clinical methods alone), from the tables of
# 166_analyze_input_relevant_patents.R (rule PT1).
# fig176_input_relevant_es_all        all 35 fields, one panel per outcome
# fig177_input_relevant_es_nohealth   without the health fields 13-16
# colours: industry map (blue), product-name map (orange), ALP map (aqua); panel text: pooled 2022-25 effect (SE),
# bootstrap and Wald pre-trend p
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "input_relevant.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "input_relevant_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
O <- c("all" = "All patents (main outcome)", "input" = "Without clinical methods (PT1 main)",
       "input, strict" = "Without clinical treatment only", "input, broad" = "Without clinical methods, broad",
       "clinical" = "Clinical methods only")

fig <- function(smp, name, title) {
  e <- es %>% filter(sample == smp) %>%
    mutate(map = factor(M[map], M), outcome = factor(O[outcome], O), x = year + (as.integer(map) - 2) * 0.17)
  lab <- res %>% filter(sample == smp) %>%
    mutate(map = factor(M[map], M), outcome = factor(O[outcome], O), k = as.integer(map) - 1,
           txt = sprintf("%+.3f (%.3f); pre p boot %.2f, Wald %.2f", beta, se, pre_boot_p, pre_wald_p))
  p <- ggplot(e, aes(x, beta, colour = map)) +
    geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
    geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
    geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
    geom_point(size = 1.2) +
    geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.35,
              show.legend = FALSE) +
    facet_wrap(~outcome, ncol = 2, scales = "free_y") + scale_colour_manual(values = COL) +
    scale_x_continuous(breaks = seq(2015, 2025, 2)) +
    scale_y_continuous(expand = expansion(mult = c(0.03, 0.55))) +
    labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL, title = title,
         caption = paste("PPML, field and year FE; Total supplier export-ban coverage 2023Q1, per SD over all 35 fields;",
                         "95% CIs clustered by field. Pooled 2022-25 effect (SE); pre p: bootstrap-t and Wald tests of the leads.")) +
    theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
  save_figure(p, name, width = 11, height = 10)
}
fig("all 35 fields", "fig176_input_relevant_es_all", "Main design by outcome: clinical methods taken out, all 35 fields")
fig("without health fields 13-16", "fig177_input_relevant_es_nohealth",
    "Main design by outcome: clinical methods taken out, without the health fields 13-16")
