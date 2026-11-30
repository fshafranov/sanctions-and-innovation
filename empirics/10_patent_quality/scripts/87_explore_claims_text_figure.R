# 87_explore_claims_text_figure.R: fig101, event studies of claims and text measures on Russia's ban coverage
# (FT2, preliminary), from the tables of 86_explore_claims_text.R. Panels = measures; series = industry map (blue) and
# product-name map (orange); pooled effect and pre-trend Wald p on each panel. Sample: all grants, filings 2018-2025.
# Output: empirics/10_patent_quality/figures/fig101_claims_text_es
source(here::here("empirics", "common", "00_setup.R"))
es <- read_csv(file.path(TAB_DIR, "claims_text_es.csv"), show_col_types = FALSE) %>% filter(sample == "all grants")
po <- read_csv(file.path(TAB_DIR, "claims_text_pooled.csv"), show_col_types = FALSE) %>% filter(sample == "all grants")
LAB <- c(n_claims = "Claims (number)", n_indep = "Independent claims", first_claim_words = "Words in claim 1",
         method = "Claim 1 is a method (share)", use = "Claim 1 is a 'use of' (share)", abstract_words = "Words in abstract",
         description_words = "Words in description", n_drawings = "Drawings (number)")
MAP <- c(industry = "Industry map", text = "Product-name map")
fmt <- function(p) ifelse(p < 0.001, "<0.001", sprintf("%.3f", p))
e <- es %>% mutate(measure = factor(LAB[measure], LAB), map = factor(MAP[map], MAP), x = year + ifelse(map == MAP[1], -0.12, 0.12))
lab <- po %>% mutate(measure = factor(LAB[measure], LAB), map = factor(MAP[map], MAP), k = as.integer(map),
                     txt = sprintf("%s: %.2g (%.2g), %+.1f%%; pre p %s", c("Industry", "Product")[k], beta, se, pct_of_mean, fmt(pre_wald_p)))
stopifnot(nrow(lab) == 16, !anyNA(e$measure))
p <- ggplot(e, aes(x, beta, colour = map)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), size = 0.2) +
  geom_text(data = lab, aes(x = 2017.7, y = Inf, label = txt, vjust = 1.4 + 1.5 * (k - 1)), hjust = 0, size = 2.2, show.legend = FALSE) +
  facet_wrap(~ measure, ncol = 4, scales = "free_y") +
  scale_colour_manual(values = setNames(c("#0072B2", "#D55E00"), MAP)) +
  scale_x_continuous(breaks = 2018:2025) + scale_y_continuous(expand = expansion(mult = c(0.05, 0.45))) +
  labs(x = "Filing year", y = "Coefficient on ban coverage (per SD), base 2021", colour = NULL,
       caption = paste0("Russian domestic invention patents with a full text (Rospatent /docs, preliminary: download in progress), filings 2018-2025 (2024-25: grants so far), ",
                        "all 35 WIPO fields (patent x field, weight 1/fields).\nOLS, field FE + holder type x year FE; EU ban coverage end-2023 z-scored; ",
                        "95% CIs clustered by field (35). Pooled: post = 2022-2025, coefficient (SE), % of the 2021 mean. Pre p: clustered Wald test of 2018-2020 (no bootstrap).")) +
  theme_paper()
save_figure(p, "fig101_claims_text_es", width = 12, height = 6.5)
