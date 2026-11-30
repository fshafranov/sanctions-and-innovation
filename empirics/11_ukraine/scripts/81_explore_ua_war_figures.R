# 81_explore_ua_war_figures.R: figures for the Ukrainian war changes (UA4) from the tables of 80_explore_ua_war_changes.py
# and the quarterly panels (process_ua_panels.py, UA3) and half-year quality means (process_ua_patent_quality.py, UQ1).
# fig94 quarterly domestic filings by type and holder type, 2015-2025, index (pre-period mean = 100)
# fig95 change by WIPO field, Ukraine (both types) against Russia (domestic inventions)
# fig96 change by oblast group and oblast
# fig97 quality measures by half-year (inventions: prior-art offices, science; utility models: team, first claim)
source(here::here("empirics", "common", "00_setup.R"))
library(ggrepel)
PROC <- here("data", "processed")
EV <- tibble(x = c(2019 + 6.6 / 12, 2022 + 1.8 / 12), lab = c("Fee increase", "Invasion"))
qnum <- function(q) as.numeric(substr(q, 1, 4)) + (as.numeric(substr(q, 6, 6)) - 1) / 4

# fig94
fq <- read_csv(file.path(PROC, "ua_panels", "ua_field_quarter.csv"), show_col_types = FALSE)
HT <- c(university = "Universities", research = "Research institutes", firm = "Firms", individual = "Individuals")
a <- fq %>% filter(holder_type %in% names(HT)) %>% group_by(obj_type, holder_type, quarter) %>% summarise(n = sum(n_frac), .groups = "drop") %>%
  bind_rows(fq %>% group_by(obj_type, quarter) %>% summarise(n = sum(n_frac), .groups = "drop") %>% mutate(holder_type = "all")) %>%
  group_by(obj_type, holder_type) %>% mutate(idx = 100 * n / mean(n[quarter >= "2019Q4" & quarter <= "2021Q4"])) %>% ungroup() %>%
  filter(quarter <= "2024Q4") %>%
  mutate(t = qnum(quarter), obj_type = factor(ifelse(obj_type == "invention", "Inventions", "Utility models"), c("Utility models", "Inventions")),
         holder_type = factor(c(HT, all = "All domestic")[holder_type], c("All domestic", HT)))
stopifnot(nrow(a) > 0)
p1 <- ggplot(a, aes(t, idx, colour = holder_type, linewidth = holder_type == "All domestic")) +
  annotate("rect", xmin = 2019.75, xmax = 2022, ymin = -Inf, ymax = Inf, fill = "grey93") +
  geom_vline(data = EV, aes(xintercept = x), linetype = "dotted") + geom_hline(yintercept = 100, colour = "grey50", linewidth = 0.3) +
  geom_line() + facet_wrap(~ obj_type, ncol = 1) +
  scale_linewidth_manual(values = c(`TRUE` = 1, `FALSE` = 0.45), guide = "none") +
  scale_colour_manual(values = c("All domestic" = "black", Universities = "#0072B2", `Research institutes` = "#009E73", Firms = "#D55E00", Individuals = "#E69F00")) +
  scale_x_continuous(breaks = 2015:2024) + scale_y_log10() +
  labs(x = "Filing quarter", y = "Index, 2019Q4-2021Q4 mean = 100 (log scale)", colour = NULL,
       caption = paste0("Ukrainian domestic applications (any Ukrainian applicant), fractional counts, by filing quarter. Shaded: pre-period 2019Q4-2021Q4 ",
                        "(after the fee increase of 19 July 2019).\nDotted: fee increase, invasion (24 Feb 2022). Late 2024 inventions slightly incomplete ",
                        "(18-month publication).")) + theme_paper()
save_figure(p1, "fig94_ua_war_totals", width = 10, height = 7)

# fig95
fr <- read_csv(file.path(TAB_DIR, "ua_war_ru_ua_fields.csv"), show_col_types = FALSE) %>% filter(!is.na(ru_log_change), is.finite(ua_all_log_change)) %>%
  mutate(health = field %in% c(13, 14, 15, 16, 18))
p2 <- ggplot(fr, aes(ru_log_change, ua_all_log_change)) +
  geom_hline(yintercept = 0, colour = "grey60") + geom_vline(xintercept = 0, colour = "grey60") +
  geom_point(aes(size = ua_pre_all, colour = health), alpha = 0.8) +
  geom_text_repel(aes(label = field_name), size = 2.6, max.overlaps = 30, seed = 1) +
  scale_colour_manual(values = c(`TRUE` = "#D55E00", `FALSE` = "#0072B2"), labels = c(`TRUE` = "Health fields", `FALSE` = "Other fields")) +
  scale_size_area(max_size = 6, guide = "none") +
  labs(x = "Russia: log change, domestic inventions, 2023-24 vs 2019-21", y = "Ukraine: log change, inventions + utility models, 2022Q2-24Q4 vs 2019Q4-21Q4",
       colour = NULL, caption = paste0("WIPO fields. Point size: Ukrainian pre-period filings. Ukraine: domestic applications per quarter; Russia: domestic invention ",
                                       "patents per year (official IPC), mass filers dropped.")) + theme_paper()
save_figure(p2, "fig95_ua_ru_fields", width = 10, height = 7.5)

# fig96
ob <- read_csv(file.path(TAB_DIR, "ua_war_oblasts.csv"), show_col_types = FALSE) %>% filter(pre >= 5)
gr <- ob %>% filter(level == "group")
GRP <- c("Kyiv city" = "Kyiv city", Kyiv = "North", Chernihiv = "North", Sumy = "North", Kharkiv = "East/south front", Donetsk = "East/south front",
         Luhansk = "East/south front", Zaporizhzhia = "East/south front", Kherson = "East/south front", Mykolaiv = "East/south front",
         Lviv = "West", Volyn = "West", Rivne = "West", Ternopil = "West", `Ivano-Frankivsk` = "West", Zakarpattia = "West", Chernivtsi = "West", Khmelnytskyi = "West")
o <- ob %>% filter(level == "oblast") %>% mutate(g = coalesce(GRP[unit], "Centre"), unit = fct_reorder(unit, pct_change))
p3 <- ggplot(o, aes(pct_change * 100, unit, fill = g)) + geom_col() + geom_vline(xintercept = 0) +
  geom_text(aes(label = sprintf("%.0f", pre)), x = -102, hjust = 0, size = 2.4, colour = "grey30") +
  scale_fill_manual(values = c("East/south front" = "#D55E00", North = "#E69F00", "Kyiv city" = "grey40", Centre = "#56B4E9", West = "#0072B2")) +
  scale_x_continuous(limits = c(-102, 100)) +
  labs(x = "Change in filings per quarter, 2022Q2-24Q4 vs 2019Q4-21Q4 (%)", y = NULL, fill = NULL,
       caption = paste0("Ukrainian domestic applications (inventions + utility models) without an attorney, by oblast of the correspondence postcode; ",
                        "oblasts with >= 5 per quarter before.\nNumbers on the left: filings per quarter before. Groups: ",
                        paste(sprintf("%s %+.0f%%", gr$unit, 100 * gr$pct_change), collapse = "; "), ".")) + theme_paper()
save_figure(p3, "fig96_ua_war_oblasts", width = 9, height = 7)

# fig97
pm <- read_csv(file.path(PROC, "ua_patent_quality", "ua_quality_period_means.csv"), show_col_types = FALSE) %>%
  mutate(t = as.numeric(substr(half, 1, 4)) + ifelse(substr(half, 6, 6) == "1", 0.25, 0.75))
L <- bind_rows(
  pm %>% filter(obj_type == "invention", half <= "2023H2") %>% select(t, bwd_ru, bwd_cn, bwd_west, npl_any) %>%
    pivot_longer(-t, names_to = "m") %>% mutate(type = "Inventions (search reports; to 2023)"),
  pm %>% filter(obj_type == "utility_model", half <= "2024H2") %>% select(t, team, first_claim_words) %>%
    pivot_longer(-t, names_to = "m") %>% mutate(type = "Utility models (all registered)"))
LAB <- c(bwd_ru = "Russian share of patent references", bwd_cn = "Chinese share of patent references", bwd_west = "Western share of patent references",
         npl_any = "Cites scientific literature (share)", team = "Inventors (mean)", first_claim_words = "Words in the first claim (mean)")
p4 <- ggplot(L %>% mutate(m = factor(LAB[m], LAB)), aes(t, value)) +
  geom_vline(data = EV, aes(xintercept = x), linetype = "dotted") + geom_line(colour = "#0072B2") + geom_point(colour = "#0072B2", size = 0.9) +
  facet_wrap(~ m, ncol = 3, scales = "free_y") + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
  labs(x = "Filing half-year", y = NULL, caption = paste0("Ukrainian domestic records by filing half-year (process_ua_patent_quality.py). Search reports exist for ",
                                                          "examined inventions only; invention panels end with 2023 (examination lag).\nDotted: fee increase (Jul 2019), invasion (Feb 2022).")) +
  theme_paper()
save_figure(p4, "fig97_ua_quality", width = 10, height = 6)
