# 98_explore_ru_ua_comparable_figure.R: fig110, the Russia-Ukraine comparison by approach (UA8, 30 Nov 2026), from the
# tables of 97_robust_ru_ua_comparable.R. One coefficient per approach and country; facets: rows = units (fields with
# the industry map, fields with the product-name map, industries), columns = sample (inventions, device-type utility
# models, both). Colour = start of the pre-period; hollow point = pre-trend Wald test rejects at 5%.
# Output: empirics/11_ukraine/figures/fig110_ru_ua_comparable
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "ru_ua_comparable.csv"), show_col_types = FALSE)
stopifnot(nrow(res) == 189)
ROWS <- c("A parallel|Russia" = "A  Russia", "A parallel|Ukraine" = "A  Ukraine (placebo)", "B triple|Russia minus Ukraine" = "B  Russia minus Ukraine",
          "C war control|Russia" = "C  Russia, Ukraine's war change held fixed", "D shares|Russia" = "D  Russia, field shares",
          "D shares|Ukraine" = "D  Ukraine, field shares", "D shares|Russia minus Ukraine" = "D  Russia minus Ukraine, shares")
S <- c(inv = "Inventions", um_device = "Utility models (device-type)", both = "Both")
U <- c("fields (industry map)" = "35 fields, industry map", "fields (product-name map)" = "35 fields, product-name map", industries = "69 industries")
W <- c("from 2019Q4" = "Pre-period from 2019Q4", "from 2020Q3" = "from 2020Q3", "from 2021Q1" = "from 2021Q1")
d <- res %>% mutate(row = factor(ROWS[paste(method, country, sep = "|")], rev(ROWS)), sample = factor(S[sample], S),
                    units = factor(U[units], U), window = factor(W[window], W), pass = pre_wald_p >= 0.05,
                    y = as.numeric(row) + c(0.22, 0, -0.22)[as.integer(window)])
stopifnot(!anyNA(d$row), !anyNA(d$y))
p <- ggplot(d, aes(beta, y, colour = window)) +
  geom_vline(xintercept = 0, colour = "grey40", linewidth = 0.3) +
  geom_errorbar(aes(xmin = beta - 1.96 * se, xmax = beta + 1.96 * se), orientation = "y", width = 0, linewidth = 0.5) +
  geom_point(aes(shape = pass), size = 1.7, fill = "white", stroke = 0.7) +
  facet_grid(units ~ sample) +
  scale_y_continuous(breaks = seq_along(levels(d$row)), labels = levels(d$row)) +
  scale_colour_manual(values = setNames(c("#2a78d6", "#eb6834", "#1baf7a"), W)) +
  scale_shape_manual(values = c(`TRUE` = 16, `FALSE` = 21), labels = c(`TRUE` = "pre-trend test passes", `FALSE` = "fails (p < 0.05)")) +
  coord_cartesian(xlim = c(-0.35, 0.3)) +
  labs(x = "Effect of Russia's ban coverage (per SD), 2022Q2-2024Q4; A-C: PPML log points, D: relative change in field share",
       y = NULL, colour = NULL, shape = NULL,
       title = "Russia vs Ukraine, four ways of comparing",
       caption = "95% CIs clustered by unit. A-C with holder-type x quarter FE. Ukrainian method and substance utility models dropped. Points beyond the axis are clipped.") +
  theme_paper() + theme(legend.position = "bottom", panel.grid.major.y = element_blank(), plot.title.position = "plot",
                        plot.caption = element_text(hjust = 0), axis.text.y = element_text(size = 7.5))
save_figure(p, "fig110_ru_ua_comparable", width = 11, height = 8.5)
