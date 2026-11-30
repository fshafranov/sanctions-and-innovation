# 74_explore_quality_artefacts.R: fig89, are the post-2022 rises in the quality measures real? (Q1m, 28 Nov 2026;
# user question: the rises look artificial.) Yearly means 2012-2025 of seven measures in five versions: all domestic
# patents; holder-adjusted; within first-subclass x holder-type cells; domestic patents granted within 1.5 years
# (constant grant lag); patents of foreign holders examined by the same office. New combinations: both definitions.
# Input : data/processed/patent_quality/diagnostics_by_year.csv (process_patent_quality.py)
# Output: empirics/10_patent_quality/figures/fig89_quality_artefacts, fig90_quality_health_split (28 Nov 2026, user request:
#         health fields vs the rest, and the health share of patents)
source(here::here("empirics", "common", "00_setup.R"))
dg <- read_csv(here("data", "processed", "patent_quality", "diagnostics_by_year.csv"), show_col_types = FALSE)
V <- c("all domestic" = "Domestic, all", "holder-adjusted" = "Domestic, holder-adjusted",
       "within subclass x holder type" = "Domestic, within subclass x holder type",
       "granted within 1.5 years" = "Domestic, granted within 1.5 years", "foreign holders" = "Foreign holders (same examiners)")
COL <- c("Domestic, all" = "#0072B2", "Domestic, holder-adjusted" = "#56B4E9",
         "Domestic, within subclass x holder type" = "#009E73", "Domestic, granted within 1.5 years" = "grey50",
         "Foreign holders (same examiners)" = "#D55E00")
LAB <- c(bwd_pat = "Patent references (mean)", bwd_cn = "Chinese share of patent references",
         npl_any = "Cites scientific literature (share)", scope = "IPC subclasses (mean)", team = "Inventors (mean)",
         orig = "Originality (mean)", newcomb_all = "New combination (old definition)",
         newcomb = "New combination, pre-2010 classes")
stopifnot(all(names(V) %in% dg$version))
d <- dg %>% filter(app_year >= 2012, version %in% names(V)) %>% select(app_year, version, all_of(names(LAB))) %>%
  pivot_longer(-c(app_year, version), names_to = "m", values_to = "v") %>% filter(!is.na(v)) %>%
  mutate(m = factor(LAB[m], LAB), version = factor(V[version], V))
p <- ggplot(d, aes(app_year, v, colour = version)) +
  geom_vline(xintercept = 2021.5, linetype = "dotted") + geom_line() + geom_point(size = 0.7) +
  facet_wrap(~ m, ncol = 4, scales = "free_y") + scale_colour_manual(values = COL) +
  scale_x_continuous(breaks = seq(2012, 2025, 4)) +
  guides(colour = guide_legend(nrow = 2)) +
  labs(x = "Filing year", y = NULL, colour = NULL,
       caption = paste0("Russian invention patents by filing year. Holder-adjusted: each measure minus its 2015-19 mean in the patent's holder type ",
                        "(university, research institute, firm, individual).\nWithin subclass x holder type: mean deviation from the cell mean ",
                        "(cell = first IPC subclass x holder type). Granted within 1.5 years: constant grant lag, filings to 2024.",
                        "\nForeign holders: patents of non-Russian holders, examined by the same office; few and selected after 2021 ",
                        "(PCT national phase enters about 31 months after priority).")) +
  theme_paper()
save_figure(p, "fig89_quality_artefacts", width = 11, height = 6.5)

# fig90: health fields (WIPO 13-16, 18) vs the rest, and the health share
H <- c("health fields" = "Health fields (medical, pharma, biotech, organic and food chemistry)", "non-health fields" = "Other fields")
LH <- c(health_share = "Share of patents in health fields", npl_any = "Cites scientific literature (share)",
        scope = "IPC subclasses (mean)", team = "Inventors (mean)", orig = "Originality (mean)",
        newcomb = "New combination, pre-2010 classes")
sh <- dg %>% filter(version == "all domestic", app_year >= 2012) %>% transmute(app_year, version = "All domestic", m = "health_share", v = health_share)
dh <- dg %>% filter(app_year >= 2012, version %in% names(H)) %>% select(app_year, version, all_of(setdiff(names(LH), "health_share"))) %>%
  pivot_longer(-c(app_year, version), names_to = "m", values_to = "v") %>% mutate(version = H[version])
stopifnot(nrow(sh) > 0, n_distinct(dh$version) == 2)
p2 <- ggplot(bind_rows(sh, dh) %>% mutate(m = factor(LH[m], LH),
                                         version = factor(version, c("All domestic", H))), aes(app_year, v, colour = version)) +
  geom_vline(xintercept = 2021.5, linetype = "dotted") + geom_line() + geom_point(size = 0.8) +
  facet_wrap(~ m, ncol = 3, scales = "free_y") +
  scale_colour_manual(values = c("All domestic" = "grey30", setNames(c("#D55E00", "#0072B2"), H))) +
  scale_x_continuous(breaks = seq(2012, 2025, 4)) + guides(colour = guide_legend(nrow = 1)) +
  labs(x = "Filing year", y = NULL, colour = NULL,
       caption = paste0("Russian domestic invention patents by filing year. Health fields: WIPO 13 medical technology, 14 organic fine chemistry, ",
                        "15 biotechnology, 16 pharmaceuticals, 18 food chemistry\n(a patent counts as health if any of its fields is one of these). ",
                        "Health patents score far higher on science linkage, scope and team size, so a rise in their share raises every overall mean.")) +
  theme_paper()
save_figure(p2, "fig90_quality_health_split", width = 10, height = 6)
