# 85_explore_ru_ua_total_figure.R: figures for the Russia-Ukraine comparison on total domestic patents (inventions +
# utility models), from the tables of 84_robust_ru_ua_total_patents.R (UA6).
# fig99  quarterly totals, Russia and Ukraine, absolute domestic patents per quarter (linear axis)
# fig100 event studies: rows = fields (industry map), fields (product-name map), industries; columns = Russia, Ukraine
#        (placebo), Russia minus Ukraine; series = pre-period from 2019Q4 (blue) and from 2020Q3 (orange); pooled effect
#        and pre-trend Wald p on each panel.
# Output: empirics/11_ukraine/figures/fig99_ru_ua_total_quarterly, fig100_ru_ua_total_es
source(here::here("empirics", "common", "00_setup.R"))
tq <- read_csv(file.path(TAB_DIR, "ru_ua_total_quarterly.csv"), show_col_types = FALSE)
res <- read_csv(file.path(TAB_DIR, "ru_ua_total.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "ru_ua_total_es.csv"), show_col_types = FALSE)
stopifnot(nrow(res) == 27)
res <- res %>% filter(window != "from 2021Q1"); es <- es %>% filter(window != "from 2021Q1")  # the 2021-only window is in the table, not the figure
qnum <- function(q) as.numeric(substr(q, 1, 4)) + (as.numeric(substr(q, 6, 6)) - 1) / 4

a <- tq %>% group_by(country) %>% mutate(idx = 100 * n / mean(n[quarter >= "2020Q3" & quarter <= "2021Q4"]), t = qnum(quarter)) %>% ungroup()
lv <- a %>% filter(quarter >= "2020Q3", quarter <= "2021Q4") %>% group_by(country) %>% summarise(pre = mean(n)) %>%
  left_join(a %>% filter(quarter >= "2022Q2") %>% group_by(country) %>% summarise(post = mean(n)), by = "country") %>%
  mutate(txt = sprintf("%s: %.0f per quarter before (2020Q3-21Q4), %.0f after (2022Q2-24Q4), %+.0f%%", country, pre, post, 100 * (post / pre - 1)))
# absolute counts on one linear axis (user request, 28 Nov 2026: absolute numbers, not an index)
p1 <- ggplot(a, aes(t, n, colour = country)) +
  annotate("rect", xmin = 2020.5, xmax = 2022, ymin = -Inf, ymax = Inf, fill = "grey93") +
  geom_vline(xintercept = c(2019 + 6.6 / 12, 2022 + 1.8 / 12), linetype = "dotted") +
  geom_line(linewidth = 0.8) + geom_point(size = 0.9) +
  scale_colour_manual(values = c(Russia = "#0072B2", Ukraine = "#D55E00")) +
  scale_x_continuous(breaks = 2015:2024) + scale_y_continuous(labels = scales::comma, limits = c(0, NA), expand = expansion(mult = c(0, 0.05))) +
  labs(x = "Filing quarter", y = "Domestic patents per quarter (inventions + utility models)", colour = NULL,
       caption = paste0("Domestic inventions + utility models (fractional over WIPO fields, summed), by filing quarter. Russia: invention grants by filing date ",
                        "and utility models, mass filers dropped; Ukraine: published applications.\nDotted: Ukrainian fee increase (19 Jul 2019), invasion (24 Feb 2022). ",
                        "Shaded: pre-period 2020Q3-2021Q4.\n", paste(lv$txt, collapse = "; "), ".")) +
  theme_paper()
save_figure(p1, "fig99_ru_ua_total_quarterly", width = 10, height = 5.5)

PERS <- c("2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022Q1", "2022H1", "2022H2", "2023H1", "2023H2", "2024H1", "2024H2")
U <- c("fields (industry map)" = "35 fields (industry map)", "fields (product-name map)" = "35 fields (product-name map)", industries = "69 NACE industries")
C <- c(Russia = "Russia", Ukraine = "Ukraine (placebo)", "Russia minus Ukraine" = "Russia minus Ukraine")
W <- c("from 2019Q4" = "Pre-period from 2019Q4", "from 2020Q3" = "Pre-period from 2020Q3")
pick <- function(x) x %>% mutate(units = factor(U[units], U), country = factor(C[country], C), window = factor(W[window], W))
e <- pick(es) %>% mutate(x = match(per, PERS) + ifelse(window == W[1], -0.15, 0.15))
stopifnot(!anyNA(e$x))
fmt <- function(p) ifelse(p < 0.001, "<0.001", sprintf("%.3f", p))
lab <- pick(res) %>% arrange(units, country, window) %>% group_by(units, country) %>% mutate(k = row_number()) %>% ungroup() %>%
  mutate(txt = sprintf("%s: %.3f (%.3f), p %s; pre Wald %s", sub("Pre-period ", "", window), beta, se, fmt(p), fmt(pre_wald_p)))
p2 <- ggplot(e, aes(x, beta, colour = window)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 5.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), size = 0.18) +
  geom_text(data = lab, aes(x = 0.6, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.3, show.legend = FALSE) +
  facet_grid(units ~ country, scales = "free_y") +
  scale_colour_manual(values = setNames(c("#0072B2", "#D55E00"), W)) +
  scale_x_continuous(breaks = seq_along(PERS), labels = PERS) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.5))) +
  labs(x = "Filing half-year (2019H2 = 2019Q4 only; 2022Q1 = transition quarter)", y = "Coefficient on Russia's ban coverage (per SD), base 2021H2", colour = NULL,
       caption = paste0("Total domestic patents (inventions + utility models). PPML, unit + quarter FE (triple difference: unit x country, country x quarter, ",
                        "unit x quarter FE), quarterly panels to 2024Q4; 95% CIs clustered by unit.\nTreatment: Russia's EU ban coverage at end-2023 (z-scored) in both countries. ",
                        "Pooled: post = 2022Q2-2024Q4, 2022Q1 dropped. Pre: clustered Wald test of all leads before 2021H2 (no bootstrap).")) +
  theme_paper() + theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 7))
save_figure(p2, "fig100_ru_ua_total_es", width = 12, height = 9)
