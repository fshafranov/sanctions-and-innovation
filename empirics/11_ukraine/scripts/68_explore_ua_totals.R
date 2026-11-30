# 68_explore_ua_totals.R: Ukrainian domestic patents per filing year, 2012-2024, in total and split by Russia's EU
# ban coverage (35 WIPO fields at the median, industry map; same split as fig78 and fig82). Shows the 2020-21 shift
# behind the Ukrainian placebo event studies (script 65): the share of high-coverage fields jumps between 2020 and 2021.
# Input : data/processed/ua_panels/ua_field_year.csv, data/processed/ban_coverage/field_ban_coverage.csv
# Output: empirics/11_ukraine/tables/ua_totals.csv; fig85_ua_totals
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
fc <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023, map == "industry") %>% transmute(field, high = coverage > median(coverage))
stopifnot(nrow(fc) == 35, sum(fc$high) == 17)
u <- read_csv(here("data", "processed", "ua_panels", "ua_field_year.csv"), show_col_types = FALSE) %>%
  inner_join(fc, by = "field") %>% filter(between(year, 2012, 2024))
TYPES <- c(invention = "Inventions", utility_model = "Utility models")
tot <- u %>% group_by(obj_type, year, high) %>% summarise(n = sum(n_frac), .groups = "drop") %>%
  group_by(obj_type, year) %>% mutate(share = n / sum(n)) %>% ungroup() %>%
  mutate(type = factor(TYPES[obj_type], TYPES), grp = factor(ifelse(high, "High coverage in Russia (17 fields)", "Low coverage in Russia (18 fields)"),
                                                          c("Low coverage in Russia (18 fields)", "High coverage in Russia (17 fields)")))
stopifnot(nrow(tot) == 2 * 13 * 2)
write_csv(tot %>% select(obj_type, year, high, n, share), file.path(TAB_DIR, "ua_totals.csv"))
print(tot %>% select(obj_type, year, high, n) %>% pivot_wider(names_from = high, values_from = n, names_prefix = "high_") %>%
        mutate(total = high_FALSE + high_TRUE, share_high = round(high_TRUE / total, 3), log_gap = round(log(high_TRUE / high_FALSE), 3),
               across(c(high_FALSE, high_TRUE, total), round)), n = Inf)
COLS <- c("Low coverage in Russia (18 fields)" = "#0072B2", "High coverage in Russia (17 fields)" = "#D55E00")
vl <- list(geom_vline(xintercept = 2021.5, linetype = "dotted"), geom_vline(xintercept = 2020.6, linetype = "dashed", colour = "grey55"))
yr <- scale_x_continuous(breaks = 2012:2024)
pa <- ggplot(tot %>% group_by(type, year) %>% summarise(n = sum(n), .groups = "drop"), aes(year, n, colour = type)) + vl +
  geom_line(linewidth = 0.9) + geom_point(size = 1.6) + yr +
  scale_colour_manual(values = c("Inventions" = "grey20", "Utility models" = "grey60")) +
  scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  labs(title = "(a) All domestic patents", x = NULL, y = "Patents per filing year", colour = NULL) +
  theme_paper() + theme(legend.position = "top", axis.text.x = element_text(size = 7))
pb <- ggplot(tot, aes(year, n, colour = grp)) + vl + geom_line(linewidth = 0.9) + geom_point(size = 1.6) + yr +
  facet_wrap(~ type, scales = "free_y") + scale_colour_manual(values = COLS) +
  scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  labs(title = "(b) By Russia's ban coverage of the field", x = NULL, y = "Patents per filing year", colour = NULL) +
  theme_paper() + theme(legend.position = "top", axis.text.x = element_text(size = 7))
pc <- ggplot(tot %>% filter(high), aes(year, 100 * share, colour = type)) + vl + geom_line(linewidth = 0.9) + geom_point(size = 1.6) + yr +
  scale_colour_manual(values = c("Inventions" = "grey20", "Utility models" = "grey60")) +
  labs(title = "(c) Share of high-coverage fields in all domestic patents", x = "Filing year", y = "%", colour = NULL) +
  theme_paper() + theme(legend.position = "top", axis.text.x = element_text(size = 7))
p <- (pa | pc) / pb + plot_annotation(caption = paste0(
  "Domestic Ukrainian inventions and utility models (UKRNOI), by filing year, fractional over WIPO fields. High / low = the 35 fields",
  " split at the median of Russia's EU ban coverage (industry map, end-2023).\nDotted line: 2022 invasion. Dashed line: Ukraine's",
  " 2020 patent-law reform (in force from August 2020)."), theme = theme(plot.caption = element_text(hjust = 0, size = 8)))
ggsave(file.path(FIG_DIR, "fig85_ua_totals.pdf"), p, width = 13, height = 9)
ggsave(file.path(FIG_DIR, "fig85_ua_totals.png"), p, width = 13, height = 9, dpi = 150)
