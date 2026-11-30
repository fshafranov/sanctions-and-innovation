# 51_explore_field_ban_measures.R: the 35 WIPO technology fields and their EU ban-coverage measures.
# Input: data/processed/ban_coverage/field_ban_coverage.csv (manufacturing imports, 2019-21 Western import weights).
# (a) end-2023 coverage (the main Ban_f, scripts 18/25), both HS -> field maps (text, industry), plus the measure that
#     drops partial "ex"-code bans (coverage_noex); (b) coverage at each package snapshot 2022-2026 and the 2014 oil list.
# Output: empirics/02_main_design/tables/field_ban_measures.csv; fig73_field_ban_measures
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
cov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf")
stopifnot(n_distinct(cov$field) == 35)
main <- cov %>% filter(event == "eu2022", year == 2023)
wide <- main %>% select(field, field_en, map, coverage, coverage_noex) %>%
  pivot_wider(names_from = map, values_from = c(coverage, coverage_noex)) %>%
  mutate(sector = case_when(field <= 8 ~ "Electrical engineering", field <= 13 ~ "Instruments", field <= 24 ~ "Chemistry",
                            field <= 32 ~ "Mechanical engineering", TRUE ~ "Other fields")) %>%
  arrange(coverage_text)
write_csv(wide, file.path(TAB_DIR, "field_ban_measures.csv"))
cat("corr(text, industry) =", round(cor(wide$coverage_text, wide$coverage_industry), 3), "\n")
print(wide %>% select(field, field_en, coverage_text, coverage_industry, coverage_noex_text) %>%
        mutate(across(where(is.double), ~ round(., 3))), n = Inf)

lev <- sprintf("%d %s", wide$field, wide$field_en)
pd <- main %>% mutate(lab = factor(sprintf("%d %s", field, field_en), lev),
                      map = recode(map, text = "HS text -> field", industry = "HS -> industry -> field"))
pa <- ggplot(pd, aes(y = lab)) +
  geom_segment(data = wide %>% mutate(lab = factor(sprintf("%d %s", field, field_en), lev)),
               aes(x = coverage_text, xend = coverage_industry, yend = lab), colour = "grey80") +
  geom_point(aes(x = coverage_noex, colour = map), shape = 1, size = 1.8) +
  geom_point(aes(x = coverage, colour = map), size = 2.2) +
  scale_colour_manual(values = c("#0072B2", "#D55E00")) + scale_x_continuous(limits = c(0, 1)) +
  labs(title = "(a) EU ban coverage of Western imports, end-2023", x = "Share of 2019-21 Western imports banned",
       y = NULL, colour = "Map:", caption = "Filled: all banned codes; hollow: excluding partial (\"ex\") bans.") +
  theme_paper() + theme(legend.position = "top")
hd <- cov %>% filter(map == "text") %>%
  mutate(col = ifelse(event == "oil2014", "2014 oil list", format(as.Date(as.character(version), "%Y%m%d"), "%b %Y")),
         col = factor(col, c("2014 oil list", format(sort(unique(as.Date(as.character(version[event == "eu2022"]), "%Y%m%d"))), "%b %Y"))),
         lab = factor(sprintf("%d %s", field, field_en), lev))
pb <- ggplot(hd, aes(col, lab, fill = coverage)) + geom_tile(colour = "white") +
  geom_text(aes(label = sprintf("%.2f", coverage)), size = 2.3, colour = ifelse(hd$coverage > 0.55, "white", "grey15")) +
  scale_fill_gradient(low = "#f7fbff", high = "#08306b", limits = c(0, 1)) +
  labs(title = "(b) Coverage by sanctions snapshot (text map)", x = NULL, y = NULL, fill = "Coverage") +
  theme_paper() + theme(axis.text.y = element_blank(), legend.position = "top", panel.grid = element_blank())
p <- pa + pb + plot_layout(widths = c(1.4, 1))
ggsave(file.path(FIG_DIR, "fig73_field_ban_measures.pdf"), p, width = 13, height = 9)
ggsave(file.path(FIG_DIR, "fig73_field_ban_measures.png"), p, width = 13, height = 9, dpi = 150)
