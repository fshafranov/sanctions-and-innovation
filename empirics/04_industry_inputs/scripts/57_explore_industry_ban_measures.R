# 57_explore_industry_ban_measures.R: the NACE 3-digit manufacturing industries and their EU ban-coverage measures
# (industry counterpart of script 51 / fig73 for WIPO fields).
# Input: data/processed/industry_panel/industry_ban_coverage_snapshots.csv (HS07 -> ISIC4 -> NACE, rule M4; manufactured
#        imports, 2019-21 Western import weights), data/processed/final_panels/industry_panel.csv (in_sample flag).
# (a) end-2023 coverage (the industry design's treatment, script 41), with the measure that drops partial "ex"-code
#     bans (coverage_noex); the 69 estimation-sample industries in colour, the other 14 in grey;
# (b) coverage at each package snapshot 2022-2026 and the 2014 oil list.
# Output: empirics/04_industry_inputs/tables/industry_ban_measures.csv; fig74_industry_ban_measures
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
cov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage_snapshots.csv"), show_col_types = FALSE)
smp <- read_csv(here("data", "processed", "final_panels", "industry_panel.csv"), show_col_types = FALSE) %>%
  distinct(nace3, in_sample)
stopifnot(n_distinct(cov$nace3) == 83, nrow(distinct(cov, nace3, event, year)) == nrow(cov), nrow(smp) == 83)
cov <- cov %>% inner_join(smp, by = "nace3")
stopifnot(n_distinct(cov$nace3[cov$in_sample == 1]) == 69)

main <- cov %>% filter(event == "eu2022", year == 2023) %>% arrange(coverage, nace3)
write_csv(main %>% select(nace3, nace_en, division, in_sample, version, coverage, coverage_noex),
          file.path(TAB_DIR, "industry_ban_measures.csv"))
print(main %>% select(nace3, nace_en, in_sample, coverage, coverage_noex) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf)
cat("sample industries: mean", round(mean(main$coverage[main$in_sample == 1]), 3),
    "sd", round(sd(main$coverage[main$in_sample == 1]), 3), "\n")

lev <- sprintf("%d %s", main$nace3, main$nace_en)
pd <- main %>% mutate(lab = factor(sprintf("%d %s", nace3, nace_en), lev),
                      grp = ifelse(in_sample == 1, "Estimation sample (69)", "Outside sample (14)"))
pa <- ggplot(pd, aes(y = lab)) +
  geom_segment(aes(x = coverage_noex, xend = coverage, yend = lab), colour = "grey80") +
  geom_point(aes(x = coverage_noex, colour = grp), shape = 1, size = 1.8) +
  geom_point(aes(x = coverage, colour = grp), size = 2.2) +
  scale_colour_manual(values = c("#0072B2", "grey60")) + scale_x_continuous(limits = c(0, 1)) +
  labs(title = "(a) EU ban coverage of Western imports, end-2023", x = "Share of 2019-21 Western imports banned",
       y = NULL, colour = NULL, caption = "Filled: all banned codes; hollow: excluding partial (\"ex\") bans.") +
  theme_paper() + theme(legend.position = "top", axis.text.y = element_text(size = 7))
hd <- cov %>%
  mutate(col = ifelse(event == "oil2014", "2014 oil list", format(as.Date(as.character(version), "%Y%m%d"), "%b %Y")),
         col = factor(col, c("2014 oil list", format(sort(unique(as.Date(as.character(version[event == "eu2022"]), "%Y%m%d"))), "%b %Y"))),
         lab = factor(sprintf("%d %s", nace3, nace_en), lev))
pb <- ggplot(hd, aes(col, lab, fill = coverage)) + geom_tile(colour = "white") +
  geom_text(aes(label = sprintf("%.2f", coverage)), size = 2, colour = ifelse(hd$coverage > 0.55, "white", "grey15")) +
  scale_fill_gradient(low = "#f7fbff", high = "#08306b", limits = c(0, 1)) +
  labs(title = "(b) Coverage by sanctions snapshot", x = NULL, y = NULL, fill = "Coverage") +
  theme_paper() + theme(axis.text.y = element_blank(), legend.position = "top", panel.grid = element_blank())
p <- pa + pb + plot_layout(widths = c(1.4, 1))
ggsave(file.path(FIG_DIR, "fig74_industry_ban_measures.pdf"), p, width = 13, height = 13)
ggsave(file.path(FIG_DIR, "fig74_industry_ban_measures.png"), p, width = 13, height = 13, dpi = 150)
