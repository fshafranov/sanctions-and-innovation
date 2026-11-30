# 73_explore_patent_quality.R: fig88, yearly means of the patent-level quality measures (Q1) for Russian domestic
# invention patents by filing year, 2005-2025. Descriptive; no estimation.
# Input : data/processed/patent_quality/year_means.csv (process_patent_quality.py)
# Output: empirics/10_patent_quality/figures/fig88_patent_quality_trends
source(here::here("empirics", "common", "00_setup.R"))
ym <- read_csv(here("data", "processed", "patent_quality", "year_means.csv"), show_col_types = FALSE)
LAB <- c(fwd3 = "Forward citations, 3 years (mean)", fwd3_x = "Forward citations, no self-citations",
         top10 = "Top-decile cited, incl. ties (share)", npl_any = "Cites scientific literature (share)",
         bwd_pat = "Patent references (mean)", bwd_foreign = "Foreign share of patent references",
         bwd_west = "Western share of patent references", bwd_age = "Age of cited patents, years",
         orig = "Originality (mean)", scope = "IPC subclasses (mean)", team = "Inventors (mean)",
         newcomb = "New combination, pre-2010 classes (share)")
stopifnot(all(names(LAB) %in% names(ym)))
d <- ym %>% filter(app_year >= 2005) %>% select(app_year, all_of(names(LAB))) %>%
  pivot_longer(-app_year, names_to = "m", values_to = "v") %>% filter(!is.na(v)) %>%
  mutate(m = factor(LAB[m], LAB))
p <- ggplot(d, aes(app_year, v)) +
  geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_line(colour = "#0072B2") + geom_point(colour = "#0072B2", size = 0.9) +
  facet_wrap(~ m, ncol = 4, scales = "free_y") + scale_x_continuous(breaks = seq(2005, 2025, 5)) +
  labs(x = "Filing year", y = NULL,
       caption = paste0("Russian domestic invention patents (mass filers dropped), official IPC, by filing year; Rospatent search-report citations.",
                        "\nForward citations: from Russian inventions and utility models published within 3 years of filing; defined for filings to 2023.",
                        "\nThe rise in forward citations mainly reflects faster publication and citation (shorter lags), not quality; year effects absorb it.")) +
  theme_paper()
save_figure(p, "fig88_patent_quality_trends", width = 10, height = 7)
