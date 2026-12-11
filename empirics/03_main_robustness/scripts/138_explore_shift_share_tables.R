# 138_explore_shift_share_tables.R: LaTeX tables of the pooled shift-share results (SS1, 9 Dec 2026; user request:
# the pooled results as a LaTeX table), from the tables of 135_robust_shift_share_products.R and
# 136_robust_shift_share_recentered.R. Tabular fragments (booktabs), to be \input in a document.
# tab_shift_share_pooled.tex    patents on actual and recentered ban coverage, pooled 2022-25, three maps; panels:
#                               fields; subclasses; subclasses within fields
# tab_shift_share_products.tex  product-level first stage (imports by source) and shock balance
source(here::here("empirics", "common", "00_setup.R"))
res <- read_csv(file.path(TAB_DIR, "shift_share_recentered.csv"), show_col_types = FALSE)
es <- read_csv(file.path(TAB_DIR, "shift_share_recentered_es.csv"), show_col_types = FALSE) %>%
  distinct(level, map, fe, treatment, pre_wald_p)
vari <- read_csv(file.path(TAB_DIR, "shift_share_variation.csv"), show_col_types = FALSE)
fs <- read_csv(file.path(TAB_DIR, "shift_share_first_stage.csv"), show_col_types = FALSE)
fs_pre <- read_csv(file.path(TAB_DIR, "shift_share_first_stage_es.csv"), show_col_types = FALSE) %>% distinct(source, fe, pre_wald_p)
bal <- read_csv(file.path(TAB_DIR, "shift_share_balance.csv"), show_col_types = FALSE)
MAPS <- c("industry", "text", "alp")

num <- function(x, d = 3) ifelse(is.na(x), "", sprintf(paste0("$%.", d, "f$"), x))
# significance stars from the conventional (clustered) p-value: * 0.10, ** 0.05, *** 0.01
stars <- function(p) ifelse(is.na(p), "", ifelse(p < 0.01, "^{***}", ifelse(p < 0.05, "^{**}", ifelse(p < 0.1, "^{*}", ""))))
nst <- function(x, p, d = 3) ifelse(is.na(x), "", sprintf(paste0("$%.", d, "f%s$"), x, stars(p)))
se_ <- function(x, d = 3) ifelse(is.na(x), "", sprintf(paste0("(%.", d, "f)"), x))
br_ <- function(x, d = 3) ifelse(is.na(x), "", sprintf(paste0("[%.", d, "f]"), x))
pv <- function(x) ifelse(is.na(x), "", ifelse(x < 0.001, "$<0.001$", sprintf("$%.3f$", x)))
row <- function(label, cells) paste0(label, " & ", paste(cells, collapse = " & "), " \\\\")

# ---- table 1: pooled patent results -------------------------------------------------------------------------------
get <- function(level, fe, strata, cl, col) {
  map_dbl(MAPS, function(mp) {
    v <- res %>% filter(level == !!level, fe == !!fe, strata == !!strata, cluster == !!cl, map == mp) %>% pull(col)
    if (length(v) == 0) NA_real_ else v[1]
  })
}
pre <- function(level, fe, tr) map_dbl(MAPS, function(mp)
  es %>% filter(level == !!level, fe == !!fe, treatment == tr, map == mp) %>% pull(pre_wald_p) %>% first())

panel <- function(title, level, fe, cl1, cl2 = NULL) {
  two <- !is.null(cl2)
  sec <- function(strata, b, s) {
    out <- se_(get(level, fe, strata, cl1, s))
    if (two) out <- paste(out, br_(get(level, fe, strata, cl2, s)))
    c(row(paste0("\\quad ", b$label), nst(get(level, fe, strata, cl1, b$col), get(level, fe, strata, cl1, b$p))), row("", out))
  }
  units <- get(level, fe, "hs2", cl1, "units")
  lines <- c(paste0("\\multicolumn{4}{l}{\\textit{", title, "}} \\\\"),
             sec("hs2", list(label = "Actual coverage", col = "beta_raw", p = "p_raw"), "se_raw"),
             row("\\qquad pre-trend $p$", pv(pre(level, fe, "raw"))),
             sec("hs2", list(label = "Recentered, shuffled within HS chapters", col = "beta_rec", p = "p_rec"), "se_rec"),
             row("\\qquad randomisation $p$ (500 shuffles)", pv(get(level, fe, "hs2", cl1, "p_ri_rec"))),
             row("\\qquad pre-trend $p$", pv(pre(level, fe, "recentered"))),
             sec("hs4", list(label = "Recentered, shuffled within HS headings", col = "beta_rec", p = "p_rec"), "se_rec"),
             sec("hs2", list(label = "Actual, controlling for expected coverage", col = "beta_ctrl", p = "p_ctrl"), "se_ctrl"),
             row("\\quad Units", sprintf("%d", as.integer(units))))
  if (level == "field") {
    q <- function(s, tr) map_dbl(MAPS, function(mp) vari %>% filter(map == mp, strata == s, treatment == tr,
                                                                    weights == "PPML (pre-war counts)") %>% pull(q1_share))
    lines <- c(lines, row("\\quad Least-covered quartile's share of identifying variation", rep("", 3)),
               row("\\qquad actual / recentered (chapters) / recentered (headings)",
                   sprintf("%.0f / %.0f / %.0f\\%%", 100 * q("hs2", "raw"), 100 * q("hs2", "recentered"), 100 * q("hs4", "recentered"))))
  }
  lines
}

t1 <- c("\\begin{tabular}{lccc}", "\\toprule",
        " & Industry map & Product-name map & ALP map \\\\", "\\midrule",
        panel("A. Fields, field and year FE", "field", "field + year FE", "field"), "\\midrule",
        panel("B. IPC subclasses, subclass and year FE", "subclass", "subclass + year FE", "subclass", "field"), "\\midrule",
        panel("C. IPC subclasses within fields, subclass and field $\\times$ year FE", "subclass", "subclass + field x year FE", "subclass", "field"),
        "\\bottomrule",
        "\\multicolumn{4}{p{0.95\\linewidth}}{\\footnotesize Domestic invention patents with official IPC codes, fractional counts, 2015--2025; PPML, $E[P_{ut}]=\\exp(\\alpha_u+\\gamma_t+\\beta\\,T_u\\,\\mathrm{post}_t)$, post from 2022. $T_u$: EU ban coverage at end-2023 (share of the unit's 2019--21 Western imports under the bans), or coverage minus its expected value when the ban decisions are shuffled among products of the same HS chapter or heading (Borusyak and Hull 2023); the last row of each panel adds expected coverage $\\times$ post as a control. All treatments are divided by the SD of actual coverage across the units, so coefficients are per SD of actual coverage. Standard errors clustered by field (panel A), by subclass in parentheses and by field in brackets (panels B, C); $^{*}$ $p<0.10$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$ from the clustered standard errors (by subclass in panels B, C), not from randomisation. Randomisation $p$: share of the 500 shuffled ban lists giving a coefficient at least as large in absolute value. Pre-trend $p$: Wald test that the leads 2015--2020 of the event study are zero. Subclasses with at least 10 patents a year in 2015--21. Identifying variation: share of $\\sum_u \\mu_u \\tilde x_u^2$, $\\mu_u$ = mean patents 2019--21.} \\\\",
        "\\end{tabular}")
writeLines(t1, file.path(TAB_DIR, "tab_shift_share_pooled.tex"))

# ---- table 2: product-level first stage and balance ---------------------------------------------------------------
S <- c("west", "china", "other", "total")
fsv <- function(fe, col) map_dbl(S, function(s) fs %>% filter(source == s, fe == !!fe) %>% pull(col))
fpre <- function(fe) map_dbl(S, function(s) fs_pre %>% filter(source == s, fe == !!fe) %>% pull(pre_wald_p))
B <- c(g_imports = "Western imports", g_patents_industry = "Patents, linked fields (industry map)",
       g_patents_text = "Patents, linked fields (product-name map)", g_patents_alp = "Patents, linked fields (ALP map)")
bv <- function(fe, col) map_dbl(names(B), function(v) bal %>% filter(variable == v, fe == !!fe) %>% pull(col))
t2 <- c("\\begin{tabular}{lcccc}", "\\toprule",
        "\\multicolumn{5}{l}{\\textit{A. First stage: imports of banned vs unbanned products, pooled 2022--24}} \\\\",
        " & West & China & Other & Total \\\\", "\\midrule",
        row("Within HS chapters (chapter $\\times$ year FE)", nst(fsv("chapter x year FE", "pi"), fsv("chapter x year FE", "p"))),
        row("", se_(fsv("chapter x year FE", "se"))),
        row("\\quad change in \\%", sprintf("$%+.0f$", fsv("chapter x year FE", "pct"))),
        row("\\quad pre-trend $p$", pv(fpre("chapter x year FE"))),
        row("All products (year FE)", nst(fsv("year FE", "pi"), fsv("year FE", "p"))),
        row("", se_(fsv("year FE", "se"))),
        row("\\quad pre-trend $p$", pv(fpre("year FE"))),
        row("Products", sprintf("%d", as.integer(fsv("chapter x year FE", "n") / 10))),
        "\\midrule",
        "\\multicolumn{5}{l}{\\textit{B. Balance: ban share on pre-war growth 2015--17 to 2019--21 (per SD)}} \\\\",
        " & \\multicolumn{2}{c}{Within HS chapters} & \\multicolumn{2}{c}{No chapter FE} \\\\",
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}",
        " & $\\delta$ (SE) & $p$ & $\\delta$ (SE) & $p$ \\\\", "\\midrule",
        map_chr(seq_along(B), function(i) row(B[[i]], c(
          sprintf("$%.3f%s$ (%.3f)", bv("chapter FE", "delta")[i], stars(bv("chapter FE", "p")[i]), bv("chapter FE", "se")[i]), pv(bv("chapter FE", "p")[i]),
          sprintf("$%.3f%s$ (%.3f)", bv("none", "delta")[i], stars(bv("none", "p")[i]), bv("none", "se")[i]), pv(bv("none", "p")[i])))),
        "\\bottomrule",
        "\\multicolumn{5}{p{0.95\\linewidth}}{\\footnotesize Panel A: PPML on Russia's imports by HS07 product and source (BACI, exporters' reports), 2015--2024, $E[M_{pt}]=\\exp(\\alpha_p+\\lambda_{c(p)t}+\\pi\\,b_p\\,\\mathrm{post}_t)$, $b_p$ = share of the product under the EU bans at end-2023; products with 2019--21 Western imports in HS 28--97; SEs clustered by HS heading; $^{*}$ $p<0.10$, $^{**}$ $p<0.05$, $^{***}$ $p<0.01$. Pre-trend $p$: Wald test of the leads 2015--2020. Panel B: $b_p=\\delta g_p+\\lambda_{c(p)}+e_p$, weighted by 2019--21 Western imports, SEs clustered by HS heading; $g_p$ standardised; patent growth of the fields a product links to, weighted by the map.} \\\\",
        "\\end{tabular}")
writeLines(t2, file.path(TAB_DIR, "tab_shift_share_products.tex"))
cat(t1, sep = "\n"); cat(t2, sep = "\n")
