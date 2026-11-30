# 79_explore_ua_fee_break_figure.R: fig93, monthly Ukrainian filings 2015-2025 by type and origin, with the official
# fee increase of 19 July 2019, the full-scale invasion (24 Feb 2022) and the fee discounts for individual inventors and
# non-profit applicants (Cabinet resolution 859 of 15 Aug 2023). From the tables of 78_explore_ua_fee_break.py.
# Output: empirics/11_ukraine/figures/fig93_ua_fee_break
source(here::here("empirics", "common", "00_setup.R"))
m <- read_csv(file.path(TAB_DIR, "ua_filings_monthly.csv"), show_col_types = FALSE) %>%
  mutate(date = as.Date(paste0(month, "-01")),
         obj_type = factor(ifelse(obj_type == "invention", "Inventions", "Utility models"), c("Utility models", "Inventions")),
         origin = factor(ifelse(domestic, "Domestic (a Ukrainian applicant)", "Foreign"), c("Domestic (a Ukrainian applicant)", "Foreign")))
stopifnot(nrow(m) > 0)
EV <- tibble(date = as.Date(c("2019-07-19", "2022-02-24", "2023-08-15")),
             lab = c("Fee increase\n19 Jul 2019", "Invasion\n24 Feb 2022", "Fee discounts\nAug 2023"))
p <- ggplot(m %>% filter(date <= as.Date("2024-12-01")), aes(date, n, colour = origin)) +
  geom_vline(data = EV, aes(xintercept = date), linetype = "dotted") +
  geom_text(data = EV, aes(x = date, y = Inf, label = lab), inherit.aes = FALSE, hjust = -0.05, vjust = 1.2, size = 2.6) +
  geom_line(linewidth = 0.4) + facet_wrap(~ obj_type, ncol = 1, scales = "free_y") +
  scale_colour_manual(values = c("Domestic (a Ukrainian applicant)" = "#0072B2", "Foreign" = "#D55E00")) +
  scale_x_date(date_breaks = "1 year", date_labels = "%Y") + scale_y_continuous(expand = expansion(mult = c(0.02, 0.25))) +
  labs(x = "Filing month", y = "Applications per month", colour = NULL,
       caption = paste0("Ukrainian invention and utility-model applications with published bibliographic data (UKRNOI open data), by filing date (I_22).",
                        "\nDomestic: any applicant with country UA. 2025 omitted (mostly unpublished); late 2024 incomplete for inventions (18-month publication).",
                        "\nFee increase: Cabinet of Ministers resolution of 12 Jun 2019, in force 19 Jul 2019 (utility-model filing fee 800 -> 2,400 UAH).")) +
  theme_paper()
save_figure(p, "fig93_ua_fee_break", width = 10, height = 6.5)
