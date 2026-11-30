# 102_robust_firm_channel.R: the main field-level test by holder group (FC1, 30 Nov 2026; user request: the firm channel).
# Import bans should bite through firms' inputs; the post-2022 growth of the least-covered fields (CD1) came mostly from
# universities. Groups (process_firm_panels.py): all firms; firms established in 2012-16 (>= 1 patent), large
# established firms (>= 10 patents 2012-16), other firms; non-firms (universities, research institutes, individuals).
# Specs per group and map (industry = main, product-name):
#   continuous  PPML, field + year FE, coverage (z-scored) x post, event study base 2021 (pre-registered design)
#   sector FE   field + sector x year FE
#   no Q1       continuous, the least-covered quartile of fields dropped (comparisons among heavily banned fields:
#               the "local" strong-parallel-trends case of Callaway, Goodman-Bacon and Sant'Anna)
#   quartiles   Q3 and Q4 vs Q2 (Q1 dropped), pooled
#   firm - nonfirm  stacked firms + non-firms: ban x post x firm, FE field x group + group x year (+ field x year)
# Years: all firms and non-firms 2015-2025; established/large/other firms 2017-2025 (groups defined on 2012-16).
# Inference: SEs clustered by field; Wald pre-test on the leads. No bootstrap or RI.
# Output: empirics/03_main_robustness/tables/firm_channel.csv, firm_channel_es.csv
source(here::here("empirics", "common", "00_setup.R"))
sector_of <- function(f) cut(f, c(0, 8, 13, 24, 32, 35), labels = c("El", "In", "Ch", "Me", "Ot"))
raw <- read_csv(here("data", "processed", "firm_panels", "field_year_groups.csv"), show_col_types = FALSE)
fcov <- read_csv(here("data", "processed", "ban_coverage", "field_ban_coverage.csv"), show_col_types = FALSE) %>%
  filter(sample == "manuf", event == "eu2022", year == 2023) %>% select(field, map, coverage)
G <- c(firms_all = 2015, nonfirm = 2015, firms_estab = 2017, firms_large = 2017, firms_other = 2017)

panel <- function(g, mp) {
  y0 <- G[[g]]
  cv <- fcov %>% filter(map == mp) %>% arrange(coverage) %>% mutate(q = c(rep(1:3, each = 9), rep(4, 8)))
  raw %>% filter(group == g, year >= y0, year <= 2025) %>% select(field, year, n) %>%
    complete(field = 1:35, year = y0:2025, fill = list(n = 0)) %>% inner_join(cv, by = "field") %>%
    mutate(post = as.integer(year >= 2022), sector = sector_of(field), group = g)
}
zs <- function(d) d %>% mutate(ban = as.numeric(scale(coverage[match(field, field)])))  # z-score within the fields used
zs <- function(d) { u <- distinct(d, field, coverage) %>% mutate(ban = as.numeric(scale(coverage))); d %>% inner_join(u %>% select(field, ban), by = "field") }
row <- function(m, term, info, d, me = NULL, v = "ban") {
  pre <- if (is.null(me)) NA_real_ else wald(me, keep = paste0("^year::20(1[5-9]|20):", v, "$"), print = FALSE)$p
  bind_cols(info, tibble(beta = coef(m)[[term]], se = se(m)[[term]], p = pvalue(m)[[term]], pre_wald_p = pre,
                         n_fields = n_distinct(d$field), years = paste(range(d$year), collapse = "-"), mean_n_2021 = mean(d$n[d$year == 2021])))
}

res <- list(); es <- list()
for (mp in c("industry", "text")) for (g in names(G)) {
  d <- zs(panel(g, mp)); I <- function(s) tibble(map = mp, group = g, spec = s)
  m <- fepois(n ~ ban:post | field + year, data = d, cluster = ~field)
  me <- fepois(n ~ i(year, ban, ref = 2021) | field + year, data = d, cluster = ~field)
  res[[length(res) + 1]] <- row(m, "ban:post", I("continuous"), d, me)
  es[[length(es) + 1]] <- broom::tidy(me) %>% transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(map = mp, group = g, spec = "continuous")
  ms <- fepois(n ~ ban:post | field + sector^year, data = d, cluster = ~field)
  res[[length(res) + 1]] <- row(ms, "ban:post", I("sector x year FE"), d)
  dq <- zs(panel(g, mp) %>% filter(q > 1))
  mq <- fepois(n ~ ban:post | field + year, data = dq, cluster = ~field)
  mqe <- fepois(n ~ i(year, ban, ref = 2021) | field + year, data = dq, cluster = ~field)
  res[[length(res) + 1]] <- row(mq, "ban:post", I("continuous, Q1 dropped"), dq, mqe)
  es[[length(es) + 1]] <- broom::tidy(mqe) %>% transmute(year = as.integer(str_extract(term, "20\\d\\d")), beta = estimate, se = std.error) %>%
    bind_rows(tibble(year = 2021L, beta = 0, se = 0)) %>% mutate(map = mp, group = g, spec = "continuous, Q1 dropped")
  mb <- fepois(n ~ i(q, post, ref = 2) | field + year, data = dq %>% mutate(q = factor(q)), cluster = ~field)
  for (k in 3:4) res[[length(res) + 1]] <- row(mb, paste0("q::", k, ":post"), I(paste0("Q", k, " vs Q2")), dq)
  cat(sprintf("%-8s %-12s cont %+.3f (%.3f) pre %.3f | noQ1 %+.3f (%.3f) pre %.3f | Q3,Q4 vs Q2 %+.3f %+.3f\n", mp, g,
              coef(m)[[1]], se(m)[[1]], tail(res, 4)[[1]]$pre_wald_p, coef(mq)[[1]], se(mq)[[1]], tail(res, 3)[[1]]$pre_wald_p,
              coef(mb)[["q::3:post"]], coef(mb)[["q::4:post"]]))
}
# firms vs non-firms (stacked), 2015-2025
for (mp in c("industry", "text")) for (dropq1 in c(FALSE, TRUE)) {
  d <- bind_rows(panel("firms_all", mp), panel("nonfirm", mp)) %>% filter(!dropq1 | q > 1) %>% zs() %>% mutate(firm = as.integer(group == "firms_all"))
  m1 <- fepois(n ~ ban:post + ban:post:firm | field^group + group^year, data = d, cluster = ~field)
  m2 <- fepois(n ~ ban:post:firm | field^group + group^year + field^year, data = d, cluster = ~field)
  s <- if (dropq1) "firm - nonfirm, Q1 dropped" else "firm - nonfirm"
  res[[length(res) + 1]] <- row(m1, "ban:post:firm", tibble(map = mp, group = "firms vs nonfirm", spec = s), d)
  res[[length(res) + 1]] <- row(m2, "ban:post:firm", tibble(map = mp, group = "firms vs nonfirm", spec = paste(s, "+ field x year FE")), d)
}
res <- bind_rows(res); es <- bind_rows(es)
write_csv(res, file.path(TAB_DIR, "firm_channel.csv"))
write_csv(es, file.path(TAB_DIR, "firm_channel_es.csv"))
print(res %>% filter(map == "industry") %>% select(group, spec, beta, se, p, pre_wald_p, mean_n_2021) %>% mutate(across(where(is.double), ~ round(., 3))), n = Inf)
