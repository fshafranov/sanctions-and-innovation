# 53_robust_maps_no_repair.R: rule MAP1 (ANALYSIS_PLAN.md, fixed 26 Nov 2026 before estimation), RB18.
# Main field test and the subclass event studies (fig40 design) with three product -> technology maps:
#   industry (main, HS -> ISIC4 incl. repair 33xx -> NACE -> Dorner-Harhoff), industry_norepair (33xx links dropped),
#   text (product-name classifier). Coverage from data/processed/map_variants/ (process_map_variants.py), which
#   reproduces the stored main coverage exactly. The industry and text rows must reproduce the stored estimates
#   (patents_official.csv, subclass_twfe.csv); the script stops otherwise.
# Field: PPML, field + year FE (and sector x year), 2015-2025, coverage end-2023 z-scored, SE by field, RI 2,000.
# Subclass: subclasses with >= 10 patents/yr 2015-21 (as script 27), subclass + year FE; PPML continuous, PPML and
#   OLS log(1+n) above-median coverage; SE by subclass.
# Output: empirics/03_main_robustness/tables/maps_no_repair.csv, maps_no_repair_es.csv; figures fig67_maps_field_es,
#         fig68_maps_subclass_es
source(here::here("empirics", "common", "00_setup.R"))
set.seed(20261126)
YEARS <- 2015:2025; R <- 2000
MAPS <- c(industry = "Industry map (main)", industry_norepair = "Industry map without repair links", text = "Product-name map")
COLS <- c("#0072B2", "#56B4E9", "#D55E00"); names(COLS) <- MAPS
V <- here("data", "processed", "map_variants")
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))

# Field level ---------------------------------------------------------------------------------------------------
fpan <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_field_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(field = 1:35, year = YEARS, fill = list(n_frac = 0, n_first = 0))
fcov <- read_csv(file.path(V, "field_coverage_maps.csv"), show_col_types = FALSE)
fpanel <- function(mp) fpan %>% inner_join(fcov %>% filter(map == mp) %>% transmute(field, ban = as.numeric(scale(coverage))), by = "field") %>%
  mutate(post = as.integer(year >= 2022), sector = sector_of(field), y = n_frac)
ri <- function(d, fe) {
  f <- as.formula(paste("y ~ ban:post |", fe)); b0 <- coef(fepois(f, data = d))[[1]]
  u <- distinct(d, field, ban)
  perm <- replicate(R, coef(fepois(f, data = select(d, -ban) %>% inner_join(mutate(u, ban = sample(ban)), by = "field")))[[1]])
  mean(abs(perm) >= abs(b0))
}
field_res <- map_dfr(names(MAPS), function(mp) {
  d <- fpanel(mp)
  map_dfr(c("field + year", "field + sector^year"), function(fe) {
    m <- fepois(as.formula(paste("y ~ ban:post |", fe)), data = d, cluster = ~field)
    tibble(level = "field", map = mp, spec = paste("PPML, continuous;", fe, "FE"), beta = coef(m)[[1]], se = se(m)[[1]],
           n = nobs(m), p_ri = if (fe == "field + year") ri(d, fe) else NA_real_)
  })
})
field_es <- map_dfr(names(MAPS), function(mp) {
  m <- fepois(y ~ i(year, ban, ref = 2021) | field + year, data = fpanel(mp), cluster = ~field)
  ct <- coeftable(m)
  tibble(level = "field", map = mp, spec = "PPML, continuous (per SD)", year = as.integer(str_extract(rownames(ct), "\\d{4}")),
         beta = ct[, 1], se = ct[, 2]) %>% bind_rows(tibble(level = "field", map = mp, spec = "PPML, continuous (per SD)", year = 2021L, beta = 0, se = 0))
})

# Subclass level (as script 27) -----------------------------------------------------------------------------------
spat <- read_csv(here("data", "processed", "official_ipc_panels", "ru_domestic_subclass_year_official.csv"), show_col_types = FALSE) %>%
  filter(year %in% YEARS) %>% complete(subclass, year = YEARS, fill = list(n_frac = 0, n_first = 0))
keep <- spat %>% filter(year <= 2021) %>% group_by(subclass) %>% summarise(avg = mean(n_frac)) %>% filter(avg >= 10) %>% pull(subclass)
scov <- read_csv(file.path(V, "subclass_coverage_maps.csv"), show_col_types = FALSE) %>% filter(subclass %in% keep, !is.na(field))
spanel <- function(mp) {
  b <- scov %>% filter(map == mp) %>% transmute(subclass, ban = as.numeric(scale(coverage)), hi = as.integer(coverage > median(coverage)))
  spat %>% inner_join(b, by = "subclass") %>% mutate(post = as.integer(year >= 2022), y = n_frac, ly = log1p(n_frac))
}
SPECS <- tribble(~spec, ~lhs, ~treat, ~est,
                 "PPML, continuous (per SD)", "y", "ban", "ppml",
                 "PPML, above-median coverage", "y", "hi", "ppml",
                 "OLS log(1+n), above-median coverage", "ly", "hi", "ols")
fit <- function(d, f, est) if (est == "ppml") fepois(f, data = d, cluster = ~subclass) else feols(f, data = d, cluster = ~subclass)
sub_res <- map_dfr(names(MAPS), function(mp) {
  d <- spanel(mp)
  pmap_dfr(SPECS, function(spec, lhs, treat, est) {
    m <- fit(d, as.formula(paste0(lhs, " ~ ", treat, ":post | subclass + year")), est)
    tibble(level = "subclass", map = mp, spec = spec, beta = coef(m)[[1]], se = se(m)[[1]], n = nobs(m), p_ri = NA_real_)
  })
})
sub_es <- map_dfr(names(MAPS), function(mp) {
  d <- spanel(mp)
  pmap_dfr(SPECS, function(spec, lhs, treat, est) {
    m <- fit(d, as.formula(paste0(lhs, " ~ i(year, ", treat, ", ref = 2021) | subclass + year")), est)
    ct <- coeftable(m)
    tibble(level = "subclass", map = mp, spec = spec, year = as.integer(str_extract(rownames(ct), "\\d{4}")), beta = ct[, 1], se = ct[, 2]) %>%
      bind_rows(tibble(level = "subclass", map = mp, spec = spec, year = 2021L, beta = 0, se = 0))
  })
})

# Checks against the stored estimates ------------------------------------------------------------------------------
res <- bind_rows(field_res, sub_res) %>% mutate(lo = beta - 1.96 * se, hi = beta + 1.96 * se, p = 2 * pnorm(-abs(beta / se)))
st_f <- read_csv(file.path(tab_dir("02_main_design"), "patents_official.csv"), show_col_types = FALSE) %>%
  filter(outcome == "n_frac", spec %in% c("field + year FE (pre-registered)", "field + sector x year FE"))
st_s <- read_csv(file.path(TAB_DIR, "subclass_twfe.csv"), show_col_types = FALSE) %>%
  filter(fe == "year", spec %in% c("PPML, continuous (per SD)", "PPML, above-median coverage", "OLS log(1+n), above-median"))
chk <- bind_rows(
  res %>% filter(level == "field", map != "industry_norepair") %>%
    mutate(key = ifelse(grepl("sector", spec), "field + sector x year FE", "field + year FE (pre-registered)")) %>%
    inner_join(st_f %>% select(map, key = spec, stored = beta), by = c("map", "key")),
  res %>% filter(level == "subclass", map != "industry_norepair") %>%
    mutate(key = sub("OLS log\\(1\\+n\\), above-median coverage", "OLS log(1+n), above-median", spec)) %>%
    inner_join(st_s %>% select(map, key = spec, stored = beta), by = c("map", "key")))
print(chk %>% select(level, map, spec, beta, stored), width = 200)
stopifnot(nrow(chk) == 10, all(abs(chk$beta - chk$stored) < 1e-6))
cat("Main and product-name maps reproduce the stored estimates (", nrow(chk), "checks).\n")

write_csv(res, file.path(TAB_DIR, "maps_no_repair.csv"))
es <- bind_rows(field_es, sub_es) %>% mutate(map_label = factor(MAPS[map], levels = MAPS))
write_csv(es, file.path(TAB_DIR, "maps_no_repair_es.csv"))
print(res %>% select(level, map, spec, beta, se, p, p_ri, n) %>% mutate(across(where(is.double), ~ round(., 4))), n = 30, width = 200)

# Figures ---------------------------------------------------------------------------------------------------------
es_plot <- function(d, facet = TRUE) {
  p <- ggplot(d, aes(year, beta, colour = map_label)) +
    geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.3) + geom_vline(xintercept = 2021.5, linetype = "dotted") +
    geom_pointrange(aes(ymin = beta - 1.96 * se, ymax = beta + 1.96 * se), position = position_dodge(width = 0.6), size = 0.25) +
    scale_colour_manual(values = COLS) + scale_x_continuous(breaks = seq(2015, 2025, 2)) +
    labs(x = "Filing year", y = "Coefficient", colour = NULL) +
    theme_minimal(base_size = 11) + theme(legend.position = "top", panel.grid.minor = element_blank())
  if (facet) p + facet_wrap(~ spec, scales = "free_y") else p
}
p67 <- es_plot(filter(es, level == "field"), facet = FALSE) +
  labs(y = "PPML coefficient on ban coverage (per SD)",
       caption = "35 WIPO fields, official IPC, field + year FE, base 2021, 95% CIs clustered by field.")
ggsave(file.path(FIG_DIR, "fig67_maps_field_es.png"), p67, width = 8, height = 4.5, dpi = 200)
ggsave(file.path(FIG_DIR, "fig67_maps_field_es.pdf"), p67, width = 8, height = 4.5)
p68 <- es_plot(filter(es, level == "subclass") %>% mutate(spec = factor(spec, levels = SPECS$spec))) +
  labs(caption = paste0("IPC subclasses (", length(unique(scov$subclass)), " with >= 10 patents/yr), official IPC, subclass + year FE, base 2021, 95% CIs clustered by subclass."))
ggsave(file.path(FIG_DIR, "fig68_maps_subclass_es.png"), p68, width = 11, height = 4.5, dpi = 200)
ggsave(file.path(FIG_DIR, "fig68_maps_subclass_es.pdf"), p68, width = 11, height = 4.5)
