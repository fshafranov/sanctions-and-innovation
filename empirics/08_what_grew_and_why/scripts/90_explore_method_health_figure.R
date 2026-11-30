# 90_explore_method_health_figure.R: fig103, method and other patents per year in the bio-pharma-health WIPO fields
# (28 Nov 2026; user request: line graph of method and other patents for bio, pharma and health across years).
# Fields: 11 analysis of biological materials, 13 medical technology, 15 biotechnology, 16 pharmaceuticals; last panel
# = their sum. Method = title starts with "Способ". From 88_explore_method_patents.py.
# Output: empirics/08_what_grew_and_why/figures/fig103_method_health
source(here::here("empirics", "common", "00_setup.R"))
fy <- read_csv(file.path(TAB_DIR, "method_by_field_year.csv"), show_col_types = FALSE)
F <- c(`13` = "Medical technology", `16` = "Pharmaceuticals", `15` = "Biotechnology", `11` = "Analysis of biological materials")
h <- fy %>% filter(field %in% as.integer(names(F))) %>% mutate(panel = F[as.character(field)])
h <- bind_rows(h, h %>% group_by(app_year) %>% summarise(method = sum(method), other = sum(other)) %>% mutate(panel = "All four fields"))
stopifnot(nrow(h) == 5 * 14)
d <- h %>% select(panel, app_year, `Method patents` = method, `Other patents` = other) %>%
  pivot_longer(c(`Method patents`, `Other patents`)) %>% mutate(panel = factor(panel, c(F, "All four fields")))
p <- ggplot(d, aes(app_year, value, colour = name)) +
  geom_vline(xintercept = 2021.5, linetype = "dotted") + geom_line(linewidth = 0.8) + geom_point(size = 1) +
  facet_wrap(~ panel, ncol = 3, scales = "free_y") +
  scale_colour_manual(values = c(`Method patents` = "#0072B2", `Other patents` = "#D55E00")) +
  scale_x_continuous(breaks = seq(2012, 2025, 2)) + scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  labs(x = "Filing year", y = "Patents per year", colour = NULL,
       caption = paste0("Russian domestic invention patents (mass filers dropped), by filing year; patents in several fields split fractionally. ",
                        "Method: title starts with 'sposob' (method).\n2024-25 filings: grants so far only.")) +
  theme_paper()
save_figure(p, "fig103_method_health", width = 11, height = 6.5)
