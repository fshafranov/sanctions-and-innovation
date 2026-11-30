# 61_explore_patent_totals.R: total domestic invention patents per filing year, 2005-2025 (the main outcome summed
# over the 35 WIPO fields). Input: data/processed/official_ipc_panels/ru_domestic_field_year_official.csv (n_frac:
# patents split fractionally over their fields, so the field sum is the patent count). 2026 is dropped (partial year).
# Before 2003 the source coverage is incomplete (1,664 in 2000, 17,615 in 2003), so the figure starts in 2005 as the
# long-run designs do. Recent filing years are truncated by the grant lag (applications still under examination).
# Output: empirics/08_what_grew_and_why/tables/patent_totals.csv; fig77_patent_totals
source(here::here("empirics", "common", "00_setup.R"))
f <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE)
stopifnot(n_distinct(f$field) == 35, !anyDuplicated(f[c("field", "year")]))
tot <- f %>% filter(between(year, 2005, 2025)) %>% group_by(year) %>% summarise(n = sum(n_frac), .groups = "drop")
stopifnot(nrow(tot) == 21, all(tot$n > 10000))
tot <- tot %>% mutate(index_2021 = 100 * n / n[year == 2021])
write_csv(tot, file.path(TAB_DIR, "patent_totals.csv"))
print(tot %>% mutate(across(where(is.double), ~ round(., 1))), n = Inf)
p <- ggplot(tot, aes(year, n)) +
  annotate("rect", xmin = 2021.5, xmax = 2025.5, ymin = -Inf, ymax = Inf, fill = "#D55E00", alpha = 0.06) +
  geom_vline(xintercept = c(2013.5, 2021.5), linetype = "dotted", colour = "grey40") +
  annotate("text", x = c(2013.6, 2021.6), y = 21000, label = c("2014 sanctions", "2022 sanctions"),
           hjust = 0, size = 3.2, colour = "grey30") +
  geom_line(colour = "#0072B2", linewidth = 0.9) + geom_point(colour = "#0072B2", size = 1.8) +
  geom_text(aes(label = scales::comma(round(n))), vjust = -0.9, size = 2.6, colour = "grey25") +
  scale_x_continuous(breaks = 2005:2025) +
  scale_y_continuous(labels = scales::comma, limits = c(0, 22000), expand = expansion(mult = c(0, 0.02))) +
  labs(x = "Filing year", y = "Domestic invention patents",
       caption = paste("Russian invention patents granted to domestic holders, by filing year (official IPC codes; Rospatent register; mass filers dropped).",
                       "\nRecent filing years are incomplete because applications are still under examination.")) +
  theme_paper() + theme(panel.grid.minor = element_blank(), axis.text.x = element_text(size = 8))
ggsave(file.path(FIG_DIR, "fig77_patent_totals.pdf"), p, width = 10, height = 5.2)
ggsave(file.path(FIG_DIR, "fig77_patent_totals.png"), p, width = 10, height = 5.2, dpi = 150)
