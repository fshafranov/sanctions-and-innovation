# 89_explore_method_patents_figure.R: fig102, method patents among Russian domestic inventions (FT2, 28 Nov 2026; user
# question: was there a rise of method patents after 2022?), from the tables of 88_explore_method_patents.py.
# (a) method share by filing year, title definition (2012-2025) and claim-1 definition (full texts, 2017-2025)
# (b) change in method and other patents per year, 2019-21 to 2023-24, all 35 WIPO fields ordered by ban coverage
# (c) change in each field's method share against its ban coverage (point size = patents per year 2019-21)
# Output: empirics/08_what_grew_and_why/figures/fig102_method_patents
source(here::here("empirics", "common", "00_setup.R"))
suppressPackageStartupMessages(library(patchwork))
y <- read_csv(file.path(TAB_DIR, "method_share_by_year.csv"), show_col_types = FALSE)
g <- read_csv(file.path(TAB_DIR, "method_change_by_field.csv"), show_col_types = FALSE)
stopifnot(nrow(g) == 35)
D <- c(title = "Title starts with 'sposob' (method)", "claim 1" = "Claim 1 is a method (full texts)")
pa <- ggplot(y %>% mutate(definition = factor(D[definition], D)), aes(app_year, 100 * share, colour = definition)) +
  geom_vline(xintercept = 2021.5, linetype = "dotted") + geom_line() + geom_point(size = 1) +
  scale_colour_manual(values = setNames(c("#0072B2", "#D55E00"), D)) +
  scale_x_continuous(breaks = seq(2012, 2025, 2)) + coord_cartesian(ylim = c(40, 55)) +
  labs(title = "(a) Method share of patents", x = "Filing year", y = "% of domestic inventions", colour = NULL) +
  theme_paper() + theme(legend.position = "bottom", legend.direction = "vertical")

b <- g %>% mutate(lab = sprintf("%s (%.2f)", field_en, coverage), lab = fct_reorder(lab, coverage)) %>%
  select(lab, Method = d_method, Other = d_other) %>% pivot_longer(-lab)
pb <- ggplot(b, aes(value, lab, fill = name)) + geom_vline(xintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_col(position = position_dodge(width = 0.75), width = 0.7) +
  scale_fill_manual(values = c(Method = "#0072B2", Other = "#D55E00"), labels = c(Method = "Method patents", Other = "Other patents")) +
  labs(title = "(b) Change in patents per year, 2019-21 to 2023-24", subtitle = "Fields ordered by ban coverage (in brackets), highest at top",
       x = "Patents per year", y = NULL, fill = NULL) +
  theme_paper() + theme(legend.position = "bottom", axis.text.y = element_text(size = 7))

r <- with(g, cor(coverage, share_post - share_pre))
pc <- ggplot(g, aes(coverage, 100 * (share_post - share_pre))) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_smooth(method = "lm", formula = y ~ x, mapping = aes(weight = n_pre), colour = "grey50", se = FALSE, linewidth = 0.5) +
  geom_point(aes(size = n_pre), colour = "#0072B2", alpha = 0.7) +
  ggrepel::geom_text_repel(data = g %>% filter(abs(share_post - share_pre) > 0.03 | n_pre > 1000), aes(label = field_en), size = 2.3, colour = "grey30") +
  scale_size_area(max_size = 6) +
  labs(title = "(c) Change in method share by field", subtitle = sprintf("Correlation %.2f (unweighted); line weighted by patents", r),
       x = "Ban coverage (industry map, end-2023)", y = "Change in method share, pp", size = "Patents per year, 2019-21") +
  theme_paper() + theme(legend.position = "bottom")

p <- (pa / pc) | pb
p <- p + plot_layout(widths = c(1, 1.15)) +
  plot_annotation(caption = paste0("Russian domestic invention patents (mass filers dropped), by filing year; fields fractional (1 / number of fields). ",
                                   "2024-25 filings: grants so far only.\nClaim 1 from Rospatent full texts (download in progress: 2015-16 missing, 2017 partial). ",
                                   "Panels (b)-(c) use the title definition; 2022 left out as the transition year."))
save_figure(p, "fig102_method_patents", width = 13, height = 10)
