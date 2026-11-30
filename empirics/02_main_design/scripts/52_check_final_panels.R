# 52_check_final_panels.R: do the final panel datasets (data/processed/final_panels/, process_final_panels.py) reproduce
# the stored main results? Re-estimates from the two exported CSVs ONLY and compares with the result tables written by
# 25_analyze_patents_official.R (patents_official.csv) and 41_analyze_industry_design.R (industry_design.csv).
# Coefficients and SEs must match to 1e-6; RI p-values are re-drawn (different random draws), so they are compared with
# a tolerance. Also writes the event studies from the exported panels (fig61) as a visual check.
# Output: empirics/02_main_design/tables/final_panels_check.csv, figures/fig66_final_panels_es
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
R <- 2000
DIR <- here("data", "processed", "final_panels")
w <- read_csv(file.path(DIR, "wipo_field_panel.csv"), show_col_types = FALSE) %>% filter(main_sample == 1)
i <- read_csv(file.path(DIR, "industry_panel.csv"), show_col_types = FALSE) %>% filter(main_sample == 1)
stored_w <- read_csv(file.path(TAB_DIR, "patents_official.csv"), show_col_types = FALSE)
stored_i <- read_csv(file.path(tab_dir("04_industry_inputs"), "industry_design.csv"), show_col_types = FALSE)

ri_p <- function(d, fml, id, z) {   # permute the unit's z-scored coverage across units, two-sided
  b0 <- coef(fepois(fml, data = d))[["ban_z:post"]]
  u <- distinct(d, .data[[id]], .data[[z]])
  perm <- replicate(R, {
    pu <- u; pu[[z]] <- sample(pu[[z]])
    coef(fepois(fml, data = d %>% select(-all_of(z)) %>% inner_join(pu, by = id)))[["ban:post" %>% sub("ban", z, .)]]
  })
  mean(abs(perm) >= abs(b0))
}
row <- function(panel, spec, m, stored_beta, stored_se, p_ri = NA, stored_p_ri = NA) {
  tibble(panel, spec, beta = coef(m)[["ban_z:post"]], se = se(m)[["ban_z:post"]], n = nobs(m),
         stored_beta, stored_se, p_ri, stored_p_ri)
}
sw <- function(sp, mp = "industry", y = "n_frac") filter(stored_w, spec == sp, map == mp, outcome == y)

wt <- w %>% mutate(ban_z = ban_text_z)   # product-name map variant
m1 <- fepois(n_frac ~ ban_z:post | field + year, data = w, cluster = ~field)
m2 <- fepois(n_frac ~ ban_z:post | field + sector^year, data = w, cluster = ~field)
m3 <- fepois(n_first ~ ban_z:post | field + year, data = w, cluster = ~field)
m4 <- fepois(n_frac ~ ban_z:post | field + year, data = wt, cluster = ~field)
m5 <- fepois(n_frac ~ ban_z:post | field + year, data = filter(w, year >= 2019), cluster = ~field)
k1 <- fepois(n ~ ban_z:post | nace3 + year, data = i, cluster = ~nace3)
k2 <- fepois(n ~ ban_z:post | nace3 + division^year, data = i, cluster = ~nace3)
k3 <- feols(log1p(n) ~ ban_z:post | nace3 + year, data = i, cluster = ~nace3)

res <- bind_rows(
  row("WIPO field", "field + year FE (pre-registered)", m1, sw("field + year FE (pre-registered)")$beta,
      sw("field + year FE (pre-registered)")$se, ri_p(w, n_frac ~ ban_z:post | field + year, "field", "ban_z"),
      sw("field + year FE (pre-registered)")$p_ri),
  row("WIPO field", "field + sector x year FE", m2, sw("field + sector x year FE")$beta, sw("field + sector x year FE")$se),
  row("WIPO field", "n_first (first-listed code)", m3, sw("field + year FE (pre-registered)", y = "n_first")$beta,
      sw("field + year FE (pre-registered)", y = "n_first")$se),
  row("WIPO field", "product-name (text) map", m4, sw("field + year FE (pre-registered)", mp = "text")$beta,
      sw("field + year FE (pre-registered)", mp = "text")$se),
  row("WIPO field", "window 2019-2025", m5, sw("window 2019-2025")$beta, sw("window 2019-2025")$se),
  row("Industry (IND1)", "industry + year FE", k1, stored_i$beta[1], stored_i$se[1],
      ri_p(i, n ~ ban_z:post | nace3 + year, "nace3", "ban_z"), stored_i$p_ri[1]),
  row("Industry (IND1)", "industry + division x year FE", k2, stored_i$beta[2], stored_i$se[2]),
  row("Industry (IND1)", "OLS log(1+n), industry + year FE", k3, stored_i$beta[3], stored_i$se[3])
) %>% mutate(diff_beta = beta - stored_beta, diff_se = se - stored_se,
             match = abs(diff_beta) < 1e-6 & abs(diff_se) < 1e-6 & (is.na(p_ri) | abs(p_ri - stored_p_ri) < 0.01))
write_csv(res, file.path(TAB_DIR, "final_panels_check.csv"))
print(res %>% select(panel, spec, beta, stored_beta, se, stored_se, p_ri, stored_p_ri, n, match), width = 200)
stopifnot(all(res$match))
cat("\nAll", nrow(res), "estimates reproduced from the final panel datasets.\n")

# Event studies from the exported panels ---------------------------------------------------------------------
es <- function(m, lab) {
  ct <- coeftable(m); k <- grepl("^year::", rownames(ct))
  tibble(design = lab, year = as.integer(sub("year::(\\d+):ban_z", "\\1", rownames(ct)[k])),
         beta = ct[k, 1], se = ct[k, 2]) %>% bind_rows(tibble(design = lab, year = 2021L, beta = 0, se = 0))
}
e <- bind_rows(es(fepois(n_frac ~ i(year, ban_z, ref = 2021) | field + year, data = w, cluster = ~field),
                  "WIPO fields (35), field + year FE"),
               es(fepois(n ~ i(year, ban_z, ref = 2021) | nace3 + year, data = i, cluster = ~nace3),
                  "NACE 3-digit industries (55), industry + year FE"))
p <- ggplot(e, aes(year, beta)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
  geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), colour = "#0072B2", size = 0.3) +
  facet_wrap(~ design) + scale_x_continuous(breaks = 2015:2025) +
  labs(x = "Filing year", y = "PPML coefficient on ban coverage (per SD)",
       caption = "Estimated from data/processed/final_panels/ only; base 2021; 95% CIs clustered by field / industry.") +
  theme_minimal(base_size = 11) + theme(panel.grid.minor = element_blank(), axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(FIG_DIR, "fig66_final_panels_es.png"), p, width = 10, height = 4.5, dpi = 200)
ggsave(file.path(FIG_DIR, "fig66_final_panels_es.pdf"), p, width = 10, height = 4.5)
