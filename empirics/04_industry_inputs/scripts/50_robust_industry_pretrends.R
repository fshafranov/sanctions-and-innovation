# 50_robust_industry_pretrends.R: sharper pre-trend checks for the industry design (script 41, fig57).
# Same sample and outcome as script 41. Compares more vs less sanctioned industries directly:
#   (a) raw paths: each industry's patents indexed to its own 2015-19 mean, averaged within coverage terciles;
#   (b) binned event study: top vs bottom tercile of ban coverage (middle dropped), PPML, base 2021;
#   (c) dose-response event study: coverage quartiles Q2-Q4 vs Q1;
#   (d) pre-period tests on 2015-2021 only, continuous and tercile treatment, both FE sets:
#       joint Wald on leads, linear differential pre-trend (slope per year, cluster SE and RI p),
#       placebo "post" from 2019, and the post-2022 bias implied by extrapolating the upper-95% pre-slope.
# Output: empirics/04_industry_inputs/tables/industry_pretrends.csv, industry_pretrends_es.csv, industry_pretrends_tercile_totals.csv, industry_pretrends_half_totals.csv;
#         fig71_industry_pretrends, fig72_industry_tercile_totals, fig75_industry_half_totals
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261120)
R <- 1000
pat <- read_csv(here("data", "processed", "industry_panel", "industry_year_patents.csv"), show_col_types = FALSE)
cov <- read_csv(here("data", "processed", "industry_panel", "industry_ban_coverage.csv"), show_col_types = FALSE)
keep <- pat %>% filter(between(year, 2015, 2019)) %>% group_by(nace3) %>% summarise(pre = mean(n)) %>% filter(pre >= 10)
d0 <- pat %>% filter(between(year, 2015, 2025)) %>% complete(nace3, year = 2015:2025, fill = list(n = 0)) %>%
  inner_join(cov %>% filter(west_imports > 0, nace3 %in% keep$nace3), by = "nace3") %>%
  inner_join(keep, by = "nace3") %>%
  mutate(ban = as.numeric(scale(coverage)), post = as.integer(year >= 2022), t = year - 2021)
bins <- distinct(d0, nace3, coverage) %>% mutate(terc = ntile(coverage, 3), quart = ntile(coverage, 4))  # bins at industry level
d0 <- d0 %>% inner_join(bins %>% select(-coverage), by = "nace3")
# 69 industries since rule M4 (official ISIC -> NACE correspondence, 26 Nov 2026); 55 before
stopifnot(n_distinct(d0$nace3) == 69, nrow(distinct(d0, nace3, terc)) == 69)
tc <- distinct(d0, nace3, coverage, terc) %>% group_by(terc) %>% summarise(n = n(), lo = min(coverage), hi = max(coverage), mean = mean(coverage))
print(tc)
FES <- c("industry + year" = "nace3 + year", "industry + division x year" = "nace3 + division^year")

# (a) raw paths by tercile ---------------------------------------------------------------------------------
raw <- d0 %>% mutate(idx = n / pre) %>% group_by(terc, year) %>%
  summarise(m = mean(idx), se = sd(idx) / sqrt(n()), .groups = "drop") %>%
  mutate(grp = factor(terc, 1:3, c("Low coverage (bottom third)", "Middle third", "High coverage (top third)")))

# (b), (c) binned event studies --------------------------------------------------------------------------
dhl <- d0 %>% filter(terc != 2) %>% mutate(high = as.integer(terc == 3))
esb <- map_dfr(names(FES), function(nm) {
  m <- fepois(as.formula(paste("n ~ i(year, high, ref = 2021) |", FES[[nm]])), data = dhl, cluster = ~nace3)
  broom::tidy(m, conf.int = TRUE) %>% mutate(year = as.integer(str_extract(term, "\\d{4}")), fe = nm, spec = "Top vs bottom tercile") %>%
    bind_rows(tibble(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0, fe = nm, spec = "Top vs bottom tercile"))
})
mq <- fepois(n ~ i(year, i.quart, ref = 2021, ref2 = 1) | nace3 + year, data = d0, cluster = ~nace3)
esq <- broom::tidy(mq, conf.int = TRUE) %>%
  mutate(year = as.integer(str_extract(term, "\\d{4}")), q = paste0("Q", str_extract(term, "(?<=quart::)\\d")), fe = "industry + year") %>%
  bind_rows(tibble(year = 2021L, estimate = 0, conf.low = 0, conf.high = 0, q = c("Q2", "Q3", "Q4"), fe = "industry + year"))

# (d) pre-period tests -----------------------------------------------------------------------------------
pre <- d0 %>% filter(year <= 2021)
tests <- function(d, tr, nm) {
  fe <- FES[[nm]]; dd <- d %>% mutate(z = .data[[tr]])
  dpre <- dd %>% filter(year <= 2021)
  mes <- fepois(as.formula(paste("n ~ i(year, z, ref = 2021) |", fe)), data = dd, cluster = ~nace3)
  lead_re <- "^year::(201[5-9]|2020):z$"
  wd <- wald(mes, keep = lead_re, print = FALSE)
  ms <- fepois(as.formula(paste("n ~ z:t |", fe)), data = dpre, cluster = ~nace3)
  slope <- coef(ms)[[1]]; sse <- se(ms)[[1]]
  # RI for the pre-slope: permute treatment across industries
  u <- distinct(dpre, nace3, z)
  sl_ri <- replicate(R, {
    p <- u %>% mutate(z = sample(z)); x <- dpre %>% select(-z) %>% inner_join(p, by = "nace3")
    tryCatch(coef(fepois(as.formula(paste("n ~ z:t |", fe)), data = x))[[1]], error = function(e) NA_real_)
  })
  mpl <- fepois(as.formula(paste("n ~ z:I(year >= 2019) |", fe)), data = dpre, cluster = ~nace3)
  mpost <- fepois(as.formula(paste("n ~ z:post |", fe)), data = dd, cluster = ~nace3)
  # bias in the pooled 2022-25 contrast (vs 2015-21 mean) if the upper-95% |slope| had continued
  ub <- abs(slope) + 1.96 * sse
  implied <- ub * (mean(1:4) - mean(-6:0))
  tibble(treatment = tr, fe = nm, wald_p = wd$p, wald_F = wd$stat,
         pre_slope = slope, pre_slope_se = sse, pre_slope_p = pvalue(ms)[[1]], pre_slope_p_ri = mean(abs(sl_ri) >= abs(slope), na.rm = TRUE),
         placebo2019 = coef(mpl)[[1]], placebo2019_se = se(mpl)[[1]], placebo2019_p = pvalue(mpl)[[1]],
         post_beta = coef(mpost)[[1]], post_se = se(mpost)[[1]],
         slope_ub95 = ub, implied_post_bias_ub = implied, bias_share_of_post = implied / abs(coef(mpost)[[1]]))
}
out <- bind_rows(
  map_dfr(names(FES), ~ tests(d0, "ban", .x)),
  map_dfr(names(FES), ~ tests(d0 %>% filter(terc != 2) %>% mutate(high = as.numeric(terc == 3)), "high", .x))
)
write_csv(out, file.path(TAB_DIR, "industry_pretrends.csv"))
write_csv(bind_rows(esb, esq %>% mutate(spec = paste(q, "vs Q1"))) %>% select(spec, fe, year, estimate, std.error, conf.low, conf.high),
          file.path(TAB_DIR, "industry_pretrends_es.csv"))
print(out %>% mutate(across(where(is.double), ~ round(., 4))), width = Inf)
print(esb %>% select(fe, year, estimate, conf.low, conf.high) %>% arrange(fe, year) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf)

# figure -------------------------------------------------------------------------------------------------
library(patchwork)
pa <- ggplot(raw, aes(year, m, colour = grp)) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_hline(yintercept = 1, colour = "grey60") +
  geom_ribbon(aes(ymin = m - 1.96 * se, ymax = m + 1.96 * se, fill = grp), alpha = 0.12, colour = NA) +
  geom_line() + geom_point(size = 1.2) + scale_x_continuous(breaks = 2015:2025) +
  scale_colour_manual(values = c("#0072B2", "grey50", "#D55E00")) + scale_fill_manual(values = c("#0072B2", "grey50", "#D55E00")) +
  labs(title = "(a) Raw patents, indexed to own 2015-19 mean", x = NULL, y = "Patents / 2015-19 mean", colour = NULL, fill = NULL) +
  theme_paper() + theme(legend.position = "top")
pb <- ggplot(esb, aes(year, estimate, colour = fe)) + geom_hline(yintercept = 0, colour = "grey40") +
  geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = conf.low, ymax = conf.high), position = position_dodge(0.4), size = 0.3) +
  scale_x_continuous(breaks = 2015:2025) + scale_colour_manual(values = c("#0072B2", "#D55E00")) +
  labs(title = "(b) Top vs bottom tercile of ban coverage (PPML, base 2021)", x = NULL, y = "Coefficient (log points)", colour = "FE:") +
  theme_paper() + theme(legend.position = "top")
pc <- ggplot(esq, aes(year, estimate, colour = q)) + geom_hline(yintercept = 0, colour = "grey40") +
  geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = conf.low, ymax = conf.high), position = position_dodge(0.5), size = 0.25) +
  scale_x_continuous(breaks = 2015:2025) + scale_colour_manual(values = c("#9ecae1", "#4292c6", "#08306b")) +
  labs(title = "(c) Coverage quartiles vs Q1 (industry + year FE)", x = "Filing year", y = "Coefficient (log points)", colour = NULL) +
  theme_paper() + theme(legend.position = "top")
lab <- out %>% mutate(txt = sprintf("%s, %s: leads Wald p = %.2f; pre-slope %.4f/yr (SE %.4f, RI p = %.2f); placebo-2019 %.3f (p = %.2f); max implied bias = %.0f%% of post effect",
                                    ifelse(treatment == "ban", "per-SD coverage", "top vs bottom tercile"), fe, wald_p, pre_slope, pre_slope_se,
                                    pre_slope_p_ri, placebo2019, placebo2019_p, 100 * bias_share_of_post))
p <- (pa / pb / pc) + plot_annotation(caption = paste(lab$txt, collapse = "\n"), theme = theme(plot.caption = element_text(hjust = 0, size = 7)))
ggsave(file.path(FIG_DIR, "fig71_industry_pretrends.pdf"), p, width = 9, height = 12)
ggsave(file.path(FIG_DIR, "fig71_industry_pretrends.png"), p, width = 9, height = 12, dpi = 150)

# absolute totals by tercile (sum of patents across the industries in each tercile) ----------------------
tot <- d0 %>% group_by(terc, year) %>% summarise(n = sum(n), k = n_distinct(nace3), .groups = "drop") %>%
  mutate(grp = factor(terc, 1:3, sprintf("%s (%d industries)", c("Low coverage", "Middle", "High coverage"), c(
    sum(bins$terc == 1), sum(bins$terc == 2), sum(bins$terc == 3)))))
write_csv(tot %>% select(terc, year, n, k), file.path(TAB_DIR, "industry_pretrends_tercile_totals.csv"))
print(tot %>% select(terc, year, n) %>% pivot_wider(names_from = terc, values_from = n, names_prefix = "tercile_"))
p2 <- ggplot(tot, aes(year, n, colour = grp)) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_line(linewidth = 0.8) + geom_point(size = 1.6) +
  scale_x_continuous(breaks = 2015:2025) + scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  scale_colour_manual(values = c("#0072B2", "grey50", "#D55E00")) +
  labs(x = "Filing year", y = "Domestic invention patents (total)", colour = "Ban-coverage tercile:",
       caption = sprintf("Sum of patents over the NACE 3-digit industries in each tercile of EU ban coverage; same %d-industry sample as fig57.",
                         n_distinct(d0$nace3))) +
  theme_paper() + theme(legend.position = "top")
ggsave(file.path(FIG_DIR, "fig72_industry_tercile_totals.pdf"), p2, width = 9, height = 5.6)
ggsave(file.path(FIG_DIR, "fig72_industry_tercile_totals.png"), p2, width = 9, height = 5.6, dpi = 150)
# same, all industries split into two groups at the median of ban coverage (bins at industry level)
hb <- distinct(d0, nace3, coverage) %>% mutate(half = ntile(coverage, 2))
stopifnot(nrow(hb) == n_distinct(d0$nace3), max(hb$coverage[hb$half == 1]) <= min(hb$coverage[hb$half == 2]))
cat("median split: low", sum(hb$half == 1), "industries, coverage", round(range(hb$coverage[hb$half == 1]), 3),
    "| high", sum(hb$half == 2), "industries, coverage", round(range(hb$coverage[hb$half == 2]), 3), "\n")
toth <- d0 %>% inner_join(hb %>% select(-coverage), by = "nace3") %>% group_by(half, year) %>%
  summarise(n = sum(n), k = n_distinct(nace3), .groups = "drop") %>%
  mutate(grp = factor(half, 1:2, sprintf("%s (%d industries)", c("Below-median coverage", "Above-median coverage"),
                                         c(sum(hb$half == 1), sum(hb$half == 2)))))
write_csv(toth %>% select(half, year, n, k), file.path(TAB_DIR, "industry_pretrends_half_totals.csv"))
print(toth %>% select(half, year, n) %>% pivot_wider(names_from = half, values_from = n, names_prefix = "half_") %>%
        mutate(log_gap = round(log(half_2 / half_1), 3)))
p3 <- ggplot(toth, aes(year, n, colour = grp)) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_line(linewidth = 0.8) + geom_point(size = 1.6) +
  scale_x_continuous(breaks = 2015:2025) + scale_y_continuous(labels = scales::comma, limits = c(0, NA)) +
  scale_colour_manual(values = c("#0072B2", "#D55E00")) +
  labs(x = "Filing year", y = "Domestic invention patents (total)", colour = "EU ban coverage:",
       caption = sprintf("Sum of patents over the NACE 3-digit industries below and above the median of EU ban coverage (end-2023); %d-industry sample as fig57.",
                         n_distinct(d0$nace3))) +
  theme_paper() + theme(legend.position = "top")
ggsave(file.path(FIG_DIR, "fig75_industry_half_totals.pdf"), p3, width = 9, height = 5.6)
ggsave(file.path(FIG_DIR, "fig75_industry_half_totals.png"), p3, width = 9, height = 5.6, dpi = 150)
