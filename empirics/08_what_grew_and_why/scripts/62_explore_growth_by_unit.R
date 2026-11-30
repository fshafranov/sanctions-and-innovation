# 62_explore_growth_by_unit.R: which WIPO fields and NACE industries increased domestic patenting after 2022?
# Change in yearly patents between 2019-2021 (mean) and 2023-2024 (mean); 2022 is the transition year and 2025 is
# truncated by the grant lag. Each unit's contribution to the total change, and its growth against EU ban coverage
# (end-2023). High / Low = above / below the median of coverage (fields: industry map, the main Ban_f; industries:
# the 69-industry sample of script 41, same split as scripts 50 and 58).
# Input : data/processed/official_ipc_panels/ru_domestic_field_year_official.csv, ru_domestic_field_year_holder_official.csv,
#         data/processed/ban_coverage/field_ban_coverage.csv, data/processed/industry_panel/industry_year_patents.csv,
#         industry_ban_coverage_snapshots.csv
# Output: empirics/08_what_grew_and_why/tables/growth_by_field.csv, growth_by_industry.csv; fig78_growth_by_field, fig79_growth_by_industry
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
PRE <- 2019:2021; POST <- 2023:2024
chg <- function(d, id) d %>% group_by(across(all_of(id))) %>%
  summarise(pre = mean(n[year %in% PRE]), post = mean(n[year %in% POST]), .groups = "drop") %>%
  mutate(change = post - pre, pct = 100 * (post / pre - 1))

# fields --------------------------------------------------------------------------------------------------------
fp <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  transmute(field, year, n = n_frac)
fh <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_holder_official.csv"), show_col_types = FALSE) %>%
  filter(holder_type == "university") %>% transmute(field, year, n = n_frac)
fc <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023, map == "industry") %>% select(field, field_en, coverage)
gf <- chg(fp, "field") %>% inner_join(fc, by = "field") %>%
  left_join(chg(fh, "field") %>% select(field, uni_change = change), by = "field") %>%
  mutate(high = as.integer(coverage > median(coverage)), share_of_total = change / sum(change))
stopifnot(nrow(gf) == 35, sum(gf$high) == 17)

# industries ----------------------------------------------------------------------------------------------------
ip <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
ic <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage_snapshots.csv"), show_col_types = FALSE) %>%
  filter(event == "eu2022", year == 2023)
keep <- ip %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
gi <- chg(ip %>% filter(nace3 %in% keep$nace3), "nace3") %>% inner_join(ic %>% select(nace3, nace_en, coverage), by = "nace3")
gi <- gi %>% mutate(high = as.integer(ntile(coverage, 2) == 2), share_of_total = change / sum(change))
stopifnot(nrow(gi) == 69, sum(gi$high) == 34)

write_csv(gf %>% arrange(desc(change)), file.path(TAB_DIR, "growth_by_field.csv"))
write_csv(gi %>% arrange(desc(change)), file.path(TAB_DIR, "growth_by_industry.csv"))
for (x in list(list(gf, "field_en", "FIELDS"), list(gi, "nace_en", "INDUSTRIES"))) {
  g <- x[[1]]
  cat("\n==", x[[3]], ": total", round(sum(g$pre)), "->", round(sum(g$post)), sprintf("(%+.1f%%)", 100 * (sum(g$post) / sum(g$pre) - 1)),
      "| units up:", sum(g$change > 0), "of", nrow(g), "\n")
  print(g %>% group_by(high) %>% summarise(units = n(), up = sum(change > 0), pre = sum(pre), post = sum(post), change = sum(change),
                                           pct = 100 * (post / pre - 1)) %>% mutate(across(where(is.double), ~ round(., 1))))
  print(g %>% arrange(desc(change)) %>% select(any_of(c("field", "nace3")), all_of(x[[2]]), coverage, pre, post, change, pct,
                                               any_of("uni_change")) %>% mutate(across(where(is.double), ~ round(., 2))), n = Inf)
}
cat("\ncorr(coverage, pct): fields", round(cor(gf$coverage, gf$pct), 3), "| industries", round(cor(gi$coverage, gi$pct), 3), "\n")

# figures -------------------------------------------------------------------------------------------------------
COLS <- c("Low coverage" = "#0072B2", "High coverage" = "#D55E00")
fig <- function(g, lab, unit, file, h, n_hi, n_lo, extra = NULL) {
  g <- g %>% mutate(lab = .data[[lab]], grp = factor(ifelse(high == 1, "High coverage", "Low coverage"), names(COLS)),
                    lab = factor(lab, lab[order(change)]))
  pa <- ggplot(g, aes(change, lab, fill = grp)) + geom_col(width = 0.75) + geom_vline(xintercept = 0, colour = "grey40") +
    scale_fill_manual(values = COLS, labels = c(sprintf("Low coverage (%d)", n_lo), sprintf("High coverage (%d)", n_hi))) +
    labs(title = sprintf("(a) Change in patents per year, %d-%d vs %d-%d", min(POST), max(POST) %% 100, min(PRE), max(PRE) %% 100),
         x = "Change in domestic patents per year", y = NULL, fill = NULL) +
    theme_paper() + theme(legend.position = "top", axis.text.y = element_text(size = if (nrow(g) > 40) 6.5 else 8))
  if (!is.null(extra)) pa <- pa + geom_point(aes(x = uni_change), shape = 21, fill = "white", colour = "grey15", size = 1.5)
  pb <- ggplot(g, aes(coverage, pct, colour = grp)) + geom_hline(yintercept = 0, colour = "grey40") +
    geom_smooth(aes(group = 1, weight = pre), method = "lm", formula = y ~ x, colour = "grey30", linewidth = 0.6, se = FALSE) +
    geom_point(aes(size = pre), alpha = 0.8) + scale_colour_manual(values = COLS, guide = "none") +
    scale_size_area(max_size = 7, labels = scales::comma) +
    labs(title = "(b) Growth against ban coverage", x = "EU ban coverage of Western imports, end-2023",
         y = sprintf("Change in patents, %%  (%d-%d vs %d-%d)", min(POST), max(POST) %% 100, min(PRE), max(PRE) %% 100),
         size = "Patents per year,\n2019-21") +
    theme_paper() + theme(legend.position = "top")
  p <- pa + pb + plot_layout(widths = c(1.15, 1)) +
    plot_annotation(caption = paste0(unit, extra, "\nLine in (b): least squares weighted by 2019-21 patents (the PPML-style aggregate);",
                                     " point size = 2019-21 patents. 2022 omitted (transition), 2025 omitted (grant lag)."),
                    theme = theme(plot.caption = element_text(hjust = 0, size = 8)))
  ggsave(file.path(FIG_DIR, paste0(file, ".pdf")), p, width = 14, height = h)
  ggsave(file.path(FIG_DIR, paste0(file, ".png")), p, width = 14, height = h, dpi = 150)
}
fig(gf, "field_en", "35 WIPO technology fields; High / Low = above / below the median of ban coverage (industry map).",
    "fig78_growth_by_field", 8.5, sum(gf$high), sum(1 - gf$high),
    extra = " Hollow dots in (a): change in university patents.")
fig(gi, "nace_en", "69 NACE 3-digit industries (sample of the industry design); High / Low = above / below the median of ban coverage.",
    "fig79_growth_by_industry", 12, sum(gi$high), sum(1 - gi$high))
