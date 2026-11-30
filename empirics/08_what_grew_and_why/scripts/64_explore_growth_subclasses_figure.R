# 64_explore_growth_subclasses_figure.R: fig80, the 20 IPC subclasses with the largest increase and the 20 with the
# largest decrease in domestic patents per year (2023-24 vs 2019-21), from 63_explore_growth_subclasses.py.
# Bars: change in all domestic patents; hollow dots: change in university patents. Colour: whether the subclass's
# WIPO field is above the median of field ban coverage (industry map, end-2023; same split as fig78).
# Subclass titles: shortened IPC titles, typed by hand. Subclasses new to the IPC (B64U 2023, G06V 2022) are marked:
# their "pre" counts are near zero because the codes did not exist; G06K lost recognition codes to G06V in 2022.
# Input : empirics/08_what_grew_and_why/tables/growth_subclasses.csv, data/processed/ban_coverage/field_ban_coverage.csv
# Output: empirics/08_what_grew_and_why/figures/fig80_growth_subclasses
source(here::here("empirics", "common", "00_setup.R"))
LAB <- c(A61B = "Diagnosis; surgery", C12Q = "Enzyme / nucleic-acid tests (PCR, genotyping)",
         A61K = "Medical preparations", A23K = "Animal feed", A61F = "Implants, prostheses",
         B64U = "Drones (new IPC subclass, 2023) *", A61P = "Therapeutic activity of compounds",
         C12N = "Microorganisms, cell cultures, genetic eng.", C04B = "Cement, concrete, ceramics",
         E04B = "Building structures", F41H = "Armour, armoured vehicles", C07D = "Heterocyclic compounds",
         A23L = "Foods and foodstuffs", G01N = "Analysing materials", A61H = "Physical therapy apparatus",
         G06V = "Image recognition (new IPC subclass, 2022) *", G16H = "Healthcare informatics",
         H05K = "Printed circuits, equipment housings", A01G = "Horticulture, forestry", H01M = "Batteries, fuel cells",
         G09B = "Educational appliances", H01J = "Electric discharge tubes, lamps", H01Q = "Antennas", E05B = "Locks",
         A62C = "Fire-fighting", A01C = "Planting, sowing, fertilising", G01F = "Measuring volume and flow",
         G21C = "Nuclear reactors", G06K = "Data recognition, record carriers *", B82B = "Nanostructures",
         H02J = "Power supply and distribution", G01R = "Measuring electric variables", B63B = "Ships",
         G06Q = "Business data processing", B61L = "Railway traffic control", H01L = "Semiconductor devices",
         F02K = "Jet engines", B64G = "Spacecraft", G01S = "Radar, radio navigation", E21B = "Drilling (oil, gas)")
g <- read_csv(file.path(TAB_DIR, "growth_subclasses.csv"), show_col_types = FALSE) %>% arrange(desc(change))
fc <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023, map == "industry") %>%
  transmute(field, high = coverage > median(coverage))
stopifnot(nrow(fc) == 35)
sel <- bind_rows(head(g, 20) %>% mutate(side = "Largest increases"), tail(g, 20) %>% mutate(side = "Largest decreases"))
stopifnot(nrow(sel) == 40, all(sel$subs %in% names(LAB)))
sel <- sel %>% left_join(fc, by = "field") %>%
  mutate(grp = case_when(is.na(high) ~ "Field not unique", high ~ "High-coverage field", TRUE ~ "Low-coverage field"),
         grp = factor(grp, c("Low-coverage field", "High-coverage field", "Field not unique")),
         lab = factor(sprintf("%s  %s", subs, LAB[subs]), rev(sprintf("%s  %s", subs, LAB[subs]))),
         side = factor(side, c("Largest increases", "Largest decreases")),
         pct_txt = ifelse(pre < 5, "new", sprintf("%+.0f%%", pct)))
p <- ggplot(sel, aes(change, lab, fill = grp)) +
  geom_col(width = 0.72) + geom_vline(xintercept = 0, colour = "grey40") +
  geom_point(aes(x = uni_change), shape = 21, fill = "white", colour = "grey15", size = 1.8) +
  geom_text(aes(x = change, label = pct_txt, hjust = ifelse(change > 0, -0.25, 1.25)), size = 2.7, colour = "grey30") +
  facet_wrap(~ side, ncol = 1, scales = "free_y") +
  scale_fill_manual(values = c("Low-coverage field" = "#0072B2", "High-coverage field" = "#D55E00", "Field not unique" = "grey60"),
                    drop = FALSE) +
  scale_x_continuous(expand = expansion(mult = c(0.12, 0.12))) +
  labs(x = "Change in domestic patents per year, 2023-24 vs 2019-21", y = NULL, fill = "WIPO field of the subclass:",
       caption = paste0("Bars: all domestic invention patents (fractional over a patent's subclasses, mass filers dropped); ",
                        "hollow dots: university patents. Numbers: % change.",
                        "\nColour: the subclass's WIPO field above / below the median of EU ban coverage (industry map, end-2023). ",
                        "* New or reorganised IPC subclasses: changes partly reflect reclassification.")) +
  theme_paper() + theme(legend.position = "top", strip.text = element_text(face = "bold", hjust = 0),
                        plot.caption = element_text(hjust = 0, size = 8))
ggsave(file.path(FIG_DIR, "fig80_growth_subclasses.pdf"), p, width = 11, height = 11)
ggsave(file.path(FIG_DIR, "fig80_growth_subclasses.png"), p, width = 11, height = 11, dpi = 150)
