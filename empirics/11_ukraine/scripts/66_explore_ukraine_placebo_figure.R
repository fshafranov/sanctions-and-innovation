# 66_explore_ukraine_placebo_figure.R: fig81 from the tables of 65_robust_ukraine_placebo.R (kept separate so that
# figure edits do not re-run the bootstrap). Rows: WIPO fields (industry map) and NACE industries. Columns: Russia
# (filings for fields, grants for industries), Ukraine (domestic inventions; utility models as a second series), and
# the stacked triple difference Russia minus Ukraine. Effect and pre-trend p-values on each panel.
# Input : empirics/11_ukraine/tables/ukraine_placebo.csv, ukraine_placebo_es.csv
# Output: empirics/11_ukraine/figures/fig81_ukraine_placebo
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "ukraine_placebo.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "ukraine_placebo_es.csv"), show_col_types = FALSE)
stopifnot(nrow(res) == 19)
keep <- tribble(~units, ~country, ~outcome, ~series,
  "fields (industry map)", "Russia", "filings", "Russia: domestic filings",
  "fields (industry map)", "Russia", "utility_model", "Russia: utility models",
  "fields (industry map)", "Russia minus Ukraine", "utility models", "Russia minus Ukraine (utility models)",
  "fields (industry map)", "Ukraine", "invention", "Ukraine: inventions",
  "fields (industry map)", "Ukraine", "utility_model", "Ukraine: utility models",
  "fields (industry map)", "Russia minus Ukraine", "filings vs inventions", "Russia minus Ukraine (inventions)",
  "industries", "Russia", "grants", "Russia: domestic grants",
  "industries", "Russia", "utility_model", "Russia: utility models",
  "industries", "Russia minus Ukraine", "utility models", "Russia minus Ukraine (utility models)",
  "industries", "Ukraine", "invention", "Ukraine: inventions",
  "industries", "Ukraine", "utility_model", "Ukraine: utility models",
  "industries", "Russia minus Ukraine", "grants vs inventions", "Russia minus Ukraine (inventions)")
COLS <- c("Russia: domestic filings" = "#0072B2", "Russia: domestic grants" = "#0072B2", "Ukraine: inventions" = "#D55E00",
          "Ukraine: utility models" = "#E69F00", "Russia minus Ukraine (inventions)" = "grey25",
          "Russia: utility models" = "#56B4E9", "Russia minus Ukraine (utility models)" = "grey60")
prep <- function(x) x %>% inner_join(keep, by = c("units", "country", "outcome")) %>%
  mutate(row = factor(ifelse(units == "industries", "69 NACE industries", "35 WIPO fields (industry map)"),
                      c("35 WIPO fields (industry map)", "69 NACE industries")),
         col = factor(ifelse(country == "Russia minus Ukraine", "Triple difference: Russia minus Ukraine", country),
                      c("Russia", "Ukraine", "Triple difference: Russia minus Ukraine")))
fmt_p <- function(x) ifelse(x < 0.001, "< 0.001", paste("=", formatC(x, format = "f", digits = 3)))
lab <- prep(res) %>% group_by(row, col) %>% mutate(k = row_number()) %>% ungroup() %>%
  mutate(who = case_when(outcome %in% c("utility_model", "utility models") ~ "Utility models",
                         country == "Ukraine" ~ "Inventions", units == "industries" & country == "Russia" ~ "Grants",
                         TRUE ~ "Inventions"),
         txt = sprintf("%s: %.3f (SE %.3f), %+.0f%%, p %s, RI %s; pre-trend p: boot %s, Wald %s",
                       who, beta, se, pct, fmt_p(p), fmt_p(p_ri), fmt_p(pre_boot_p), fmt_p(pre_wald_p)))
p <- ggplot(prep(es), aes(year, beta, colour = series)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.45), size = 0.22) +
  geom_text(data = lab, aes(x = 2014.6, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.3,
            show.legend = FALSE) +
  facet_grid(row ~ col, scales = "free_y") + scale_colour_manual(values = COLS) +
  scale_x_continuous(breaks = seq(2015, 2024, 3)) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.4))) +
  labs(x = "Filing year", y = "Coefficient on Russia's ban coverage (per SD), base 2021", colour = NULL,
       caption = paste0("PPML, unit + year FE (triple difference: unit x country, country x year and unit x year FE), 2015-2024,",
                        " Russia's EU ban coverage (end-2023) z-scored; 95% CIs clustered by unit.",
                        "\nRussia: domestic filings for fields (Ukraine's records are filings too), grants by filing year for industries; utility models (devices only) in light blue.",
                        " Ukraine: domestic records (UKRNOI). RI: coverage permuted across units.",
                        "\nPre-trend p: joint test of 2015-2020 coefficients, pairs cluster bootstrap-t (499 draws) and clustered Wald.")) +
  theme_minimal(base_size = 10) +
  theme(legend.position = "top", panel.grid.minor = element_blank(), plot.caption = element_text(hjust = 0),
        strip.text.y = element_text(angle = 0, hjust = 0))
ggsave(file.path(FIG_DIR, "fig81_ukraine_placebo.png"), p, width = 15, height = 8, dpi = 180)
ggsave(file.path(FIG_DIR, "fig81_ukraine_placebo.pdf"), p, width = 15, height = 8)
