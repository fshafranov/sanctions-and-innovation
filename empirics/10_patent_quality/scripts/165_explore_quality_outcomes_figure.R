# 165_explore_quality_outcomes_figure.R: event studies of the main design (Total supplier ban coverage, 2023Q1) with
# quality-weighted patent counts, from the tables of 164_analyze_quality_outcomes.R.
# fig174_quality_outcomes_es_all        all 35 fields
# fig175_quality_outcomes_es_nohealth   without the health fields 13-16
#   rows: outcome; columns: count (quality patents) and share (quality patents relative to all patents);
#   colours: industry map (blue), product-name map (orange), ALP map (aqua); panel text: pooled post effect (SE),
#   bootstrap and Wald pre-trend p. The reference "all patents 2015-23" row is in the table only.
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "quality_outcomes.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "quality_outcomes_es.csv"), show_col_types = FALSE)
M <- c(industry = "Industry map", text = "Product-name map", alp = "ALP map (Lybbert-Zolas)")
COL <- setNames(c("#2a78d6", "#eb6834", "#1baf7a"), M)
L <- c("All patents, 2015-25 (main)", "Cited patents (3 years)", "Top-decile cited patents", "Forward citations (3 years)",
       "Forward citations, no self-citations", "Science-linked patents", "Patents with a new subclass pair")
S <- c(count = "Count of quality patents", share = "Share of all patents (n as exposure)")

draw <- function(sm, name) {
  e <- es %>% filter(sample == sm, label %in% L) %>%
    mutate(map = factor(M[map], M), label = factor(label, L), spec = factor(S[spec], S), x = year + (as.integer(map) - 2) * 0.17)
  lab <- res %>% filter(sample == sm, label %in% L) %>%
    mutate(map = factor(M[map], M), label = factor(label, L), spec = factor(S[spec], S), k = as.integer(map) - 1,
           txt = sprintf("%+.3f (%.3f); pre p boot %.2f, Wald %.2f", beta, se, pre_boot_p, pre_wald_p))
  p <- ggplot(e, aes(x, beta, colour = map)) +
    geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
    geom_vline(xintercept = 2021.5, linetype = "dashed", colour = "grey55", linewidth = 0.4) +
    geom_errorbar(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), width = 0, linewidth = 0.45) +
    geom_point(size = 1.1) +
    geom_text(data = lab, aes(x = 2014.5, y = Inf, label = txt, vjust = 1.4 + 1.45 * k), hjust = 0, size = 2.2, show.legend = FALSE) +
    facet_grid(label ~ spec, scales = "free_y", drop = FALSE, labeller = label_wrap_gen(22)) +
    scale_colour_manual(values = COL) + scale_x_continuous(breaks = seq(2015, 2025, 2), limits = c(2014.5, 2025.5)) +
    scale_y_continuous(expand = expansion(mult = c(0.03, 0.6))) +
    labs(x = NULL, y = "Effect of ban coverage (per SD), base 2021", colour = NULL,
         title = paste0("Patent quality and Total supplier ban coverage (2023Q1), ", sm),
         caption = "PPML, field and year FE; 95% CIs clustered by field. Citation outcomes for filings to 2023. Pooled post effect (SE); pre p: bootstrap-t and Wald tests of the leads.") +
    theme_paper() + theme(legend.position = "bottom", plot.title.position = "plot", plot.caption = element_text(hjust = 0))
  save_figure(p, name, width = 11, height = 17)
}
draw("all fields", "fig174_quality_outcomes_es_all")
draw("without health (fields 13-16)", "fig175_quality_outcomes_es_nohealth")
