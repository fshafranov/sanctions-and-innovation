# 67_explore_ua_growth.R: which fields, industries and IPC subclasses gained in Ukraine after 2022 (Ukraine
# counterpart of scripts 62 and 64). Domestic Ukrainian inventions + utility models (utility models are the main
# domestic channel in Ukraine; inventions alone are in the tables), filing years 2019-2021 (mean) vs 2023-2024 (mean).
# Ukrainian domestic patenting halved over this window, so units are compared by their change in SHARE of all
# domestic patents (percentage points) as well as by % change; colour = Russia's EU ban coverage (above / below median),
# so the figures show whether the technologies sanctioned in Russia also lost ground in Ukraine.
# Input : data/processed/ua_panels/ua_field_year.csv, ua_industry_year.csv, ua_subclass_year.csv,
#         field_ban_coverage.csv, industry_ban_coverage_snapshots.csv, industry_year_patents.csv (69-industry sample)
# Output: empirics/11_ukraine/tables/ua_growth_field.csv, ua_growth_industry.csv, ua_growth_subclass.csv;
#         fig82_ua_growth_field, fig83_ua_growth_industry, fig84_ua_growth_subclass
source(here::here("empirics", "common", "00_setup.R"))
library(patchwork)
PRE <- 2019:2021; POST <- 2023:2024
COLS <- c("Low coverage in Russia" = "#0072B2", "High coverage in Russia" = "#D55E00", "Field not unique" = "grey60")
growth <- function(p, id) {
  g <- p %>% group_by(across(all_of(id))) %>%
    summarise(pre = sum(n[year %in% PRE]) / length(PRE), post = sum(n[year %in% POST]) / length(POST),
              pre_inv = sum(n[year %in% PRE & obj_type == "invention"]) / length(PRE),
              post_inv = sum(n[year %in% POST & obj_type == "invention"]) / length(POST), .groups = "drop")
  g %>% mutate(change = post - pre, pct = 100 * (post / pre - 1),
               d_share = 100 * (post / sum(post) - pre / sum(pre)),
               d_share_inv = 100 * (post_inv / sum(post_inv) - pre_inv / sum(pre_inv)))
}

# fields -----------------------------------------------------------------------------------------------------------
fc <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023, map == "industry") %>% select(field, field_en, coverage) %>%
  mutate(high = coverage > median(coverage))
uf <- read_csv(here("data", "processed", "ua_panels", "ua_field_year.csv"), show_col_types = FALSE) %>% rename(n = n_frac)
gf <- growth(uf, "field") %>% inner_join(fc, by = "field")
stopifnot(nrow(gf) == 35)
# industries -------------------------------------------------------------------------------------------------------
ip <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
keep <- ip %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(m = mean(n)) %>% filter(m >= 10)
ic <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage_snapshots.csv"), show_col_types = FALSE) %>%
  filter(event == "eu2022", year == 2023, nace3 %in% keep$nace3) %>% select(nace3, nace_en, coverage) %>%
  mutate(high = ntile(coverage, 2) == 2)
ui <- read_csv(here("data", "processed", "ua_panels", "ua_industry_year.csv"), show_col_types = FALSE)
gi <- growth(ui %>% filter(nace3 %in% ic$nace3), "nace3") %>% inner_join(ic, by = "nace3")
stopifnot(nrow(gi) == 69)
# subclasses -------------------------------------------------------------------------------------------------------
us <- read_csv(here("data", "processed", "ua_panels", "ua_subclass_year.csv"), show_col_types = FALSE) %>% rename(n = n_frac)
gs <- growth(us, "subclass")
ru_s <- read_csv(file.path(tab_dir("08_what_grew_and_why"), "growth_subclasses.csv"), show_col_types = FALSE) %>% select(subclass = subs, field)
gs <- gs %>% left_join(ru_s, by = "subclass") %>% left_join(fc %>% select(field, high), by = "field")

write_csv(gf %>% arrange(desc(d_share)), file.path(TAB_DIR, "ua_growth_field.csv"))
write_csv(gi %>% arrange(desc(d_share)), file.path(TAB_DIR, "ua_growth_industry.csv"))
write_csv(gs %>% arrange(desc(d_share)), file.path(TAB_DIR, "ua_growth_subclass.csv"))
cat("Ukraine, domestic inventions + utility models per year:", round(sum(gf$pre)), "->", round(sum(gf$post)),
    sprintf("(%+.1f%%)", 100 * (sum(gf$post) / sum(gf$pre) - 1)), "| inventions:", round(sum(gf$pre_inv)), "->", round(sum(gf$post_inv)), "\n")
for (x in list(list(gf, "field_en"), list(gi, "nace_en"))) {
  g <- x[[1]]
  print(g %>% group_by(high) %>% summarise(units = n(), pre = sum(pre), post = sum(post), pct = 100 * (post / pre - 1),
                                           d_share = sum(d_share), d_share_inv = sum(d_share_inv), up = sum(change > 0)) %>%
          mutate(across(where(is.double), ~ round(., 2))))
  print(g %>% arrange(desc(d_share)) %>% select(all_of(x[[2]]), coverage, pre, post, pct, d_share, d_share_inv) %>%
          mutate(across(where(is.double), ~ round(., 2))), n = Inf)
}
cat("corr(Russian coverage, Ukrainian share change): fields", round(cor(gf$coverage, gf$d_share), 3),
    "| industries", round(cor(gi$coverage, gi$d_share), 3), "\n")

# figures: fields and industries -------------------------------------------------------------------------------------
fig_unit <- function(g, lab, unit_txt, file, h) {
  g <- g %>% mutate(lab = factor(.data[[lab]], .data[[lab]][order(d_share)]),
                    grp = factor(ifelse(high, "High coverage in Russia", "Low coverage in Russia"), names(COLS)[1:2]))
  pa <- ggplot(g, aes(d_share, lab, fill = grp)) + geom_col(width = 0.75) + geom_vline(xintercept = 0, colour = "grey40") +
    scale_fill_manual(values = COLS[1:2]) +
    labs(title = "(a) Change in share of Ukrainian domestic patents, 2023-24 vs 2019-21",
         x = "Percentage points", y = NULL, fill = NULL) +
    theme_paper() + theme(legend.position = "top", axis.text.y = element_text(size = if (nrow(g) > 40) 6.5 else 8))
  pb <- ggplot(g, aes(coverage, pct, colour = grp)) + geom_hline(yintercept = 100 * (sum(g$post) / sum(g$pre) - 1), linetype = "dashed", colour = "grey50") +
    geom_smooth(aes(group = 1, weight = pre), method = "lm", formula = y ~ x, colour = "grey30", linewidth = 0.6, se = FALSE) +
    geom_point(aes(size = pre), alpha = 0.8) + scale_colour_manual(values = COLS[1:2], guide = "none") +
    scale_size_area(max_size = 7, labels = scales::comma) +
    labs(title = "(b) Ukrainian growth against Russia's ban coverage", x = "EU ban coverage of Russia's Western imports, end-2023",
         y = "Change in Ukrainian patents, % (2023-24 vs 2019-21)", size = "Ukrainian patents\nper year, 2019-21") +
    theme_paper() + theme(legend.position = "top")
  p <- pa + pb + plot_layout(widths = c(1.15, 1)) +
    plot_annotation(caption = paste0(unit_txt, " Domestic Ukrainian inventions and utility models (UKRNOI), by filing year.",
                                     "\nDashed line in (b): change in all Ukrainian domestic patents; solid line: least squares weighted by 2019-21 patents.",
                                     " Colour: above / below the median of Russia's EU ban coverage."),
                    theme = theme(plot.caption = element_text(hjust = 0, size = 8)))
  ggsave(file.path(FIG_DIR, paste0(file, ".pdf")), p, width = 14, height = h)
  ggsave(file.path(FIG_DIR, paste0(file, ".png")), p, width = 14, height = h, dpi = 150)
}
fig_unit(gf, "field_en", "35 WIPO technology fields.", "fig82_ua_growth_field", 8.5)
fig_unit(gi, "nace_en", "69 NACE 3-digit industries (the Russian industry-design sample).", "fig83_ua_growth_industry", 12)

# figure: subclasses -----------------------------------------------------------------------------------------------
LAB <- c(G01K = "Measuring temperature", B61D = "Railway wagons", E21C = "Mining", F41A = "Firearms, weapon mechanisms",
         E04B = "Building structures", C07D = "Heterocyclic compounds", B65D = "Containers, packaging",
         F24F = "Air conditioning, ventilation", H02M = "Power converters", H02G = "Cables, power-line installation",
         E21B = "Drilling (oil, gas)", F41H = "Armour, armoured vehicles", E02B = "Hydraulic engineering",
         E21D = "Shafts, tunnels, mine supports", E04H = "Special-purpose buildings", B07B = "Sieving, sorting solids",
         E21F = "Mine safety, ventilation", B65G = "Conveying, storage", B61F = "Rail-vehicle suspensions, bogies",
         G01B = "Measuring length, angles, shapes", A61H = "Physical therapy apparatus", A01K = "Animal husbandry, fishing",
         A01B = "Soil working", G09C = "Ciphering", A23G = "Confectionery", G01S = "Radar, radio navigation",
         A61L = "Sterilisation, medical materials", F16D = "Couplings, clutches, brakes", B64C = "Aircraft, helicopters",
         H02H = "Electrical protection circuits", A61M = "Devices introducing media into the body",
         A61N = "Electrotherapy, radiation therapy", H01L = "Semiconductor devices", F16H = "Gearing",
         B82Y = "Nanotechnology", G09B = "Educational appliances", A61K = "Medical preparations",
         A61P = "Therapeutic activity of compounds", A61B = "Diagnosis; surgery", G01N = "Analysing materials")
big <- gs %>% filter(pre + post >= 10) %>% arrange(desc(d_share))
sel <- bind_rows(head(big, 20) %>% mutate(side = "Largest gains in share"), tail(big, 20) %>% mutate(side = "Largest losses in share"))
stopifnot(nrow(sel) == 40, all(sel$subclass %in% names(LAB)))
sel <- sel %>% mutate(grp = case_when(is.na(high) ~ "Field not unique", high ~ "High coverage in Russia", TRUE ~ "Low coverage in Russia"),
                      grp = factor(grp, names(COLS)), lab = sprintf("%s  %s", subclass, LAB[subclass]),
                      lab = factor(lab, rev(lab)), side = factor(side, c("Largest gains in share", "Largest losses in share")),
                      txt = sprintf("%+.0f%%", pct))
p <- ggplot(sel, aes(d_share, lab, fill = grp)) + geom_col(width = 0.72) + geom_vline(xintercept = 0, colour = "grey40") +
  geom_text(aes(label = txt, hjust = ifelse(d_share > 0, -0.25, 1.25)), size = 2.7, colour = "grey30") +
  facet_wrap(~ side, ncol = 1, scales = "free_y") + scale_fill_manual(values = COLS, drop = FALSE) +
  scale_x_continuous(expand = expansion(mult = c(0.15, 0.15))) +
  labs(x = "Change in share of Ukrainian domestic patents, percentage points (2023-24 vs 2019-21)", y = NULL,
       fill = "WIPO field of the subclass:",
       caption = paste0("Domestic Ukrainian inventions and utility models, fractional over a record's subclasses; subclasses with",
                        " at least 10 patents per year in the two periods together. Numbers: % change in patents (all Ukrainian",
                        "\ndomestic patents: ", sprintf("%+.0f%%", 100 * (sum(gs$post) / sum(gs$pre) - 1)),
                        "). Colour: the subclass's WIPO field above / below the median of Russia's EU ban coverage (industry map).")) +
  theme_paper() + theme(legend.position = "top", strip.text = element_text(face = "bold", hjust = 0),
                        plot.caption = element_text(hjust = 0, size = 8))
ggsave(file.path(FIG_DIR, "fig84_ua_growth_subclass.pdf"), p, width = 11, height = 11)
ggsave(file.path(FIG_DIR, "fig84_ua_growth_subclass.png"), p, width = 11, height = 11, dpi = 150)
