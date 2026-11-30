"""96_explore_ukraine_figures_mpl.py: Russia-Ukraine total domestic patents by filing month, in the shared matplotlib
style (UA7, 30 Nov 2026; user request: a nicer, monthly version of fig99, which is kept).
Event-study grids stay in ggplot (fig98, fig100; user: those read better in ggplot than the matplotlib redraws).

Input : data/processed/ip_types/ru_ua_monthly.csv (process_ru_ua_monthly.py)
Output: figures/fig107_ru_ua_total_monthly: domestic inventions + utility models per filing month, Russia and Ukraine,
        to Dec 2024: centred 12-month average (thick) over the monthly counts (thin); labels: change Apr 2022-Dec 2024
        vs Jul 2020-Dec 2021 (the UA6 windows in months)
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "empirics" / "common"))
from figure_style import BLUE, INK, INK2, MUTED, ORANGE, facets, save, title  # noqa: E402

TAB = Path(__file__).resolve().parents[1] / "tables"
FIG = Path(__file__).resolve().parents[1] / "figures"


def fig_totals():
    t = pd.read_csv(ROOT / "data" / "processed" / "ip_types" / "ru_ua_monthly.csv")
    t = t[t.month <= "2024-12"].groupby(["country", "month"]).n.sum().reset_index()
    t["t"] = t.month.str[:4].astype(int) + (t.month.str[5:7].astype(int) - 0.5) / 12
    fig, (ax,) = facets(1, width=8.5, height=3.9)
    for c, col in (("Russia", BLUE), ("Ukraine", ORANGE)):
        s = t[t.country == c].sort_values("t")
        assert len(s) == 120, (c, len(s))
        ma = s.n.rolling(12, center=True).mean()
        ax.plot(s.t, s.n, color=col, lw=0.8, alpha=0.35)
        ax.plot(s.t, ma, color=col, lw=2.4)
        pre = s.n[s.month.between("2020-07", "2021-12")].mean()
        post = s.n[s.month >= "2022-04"].mean()
        y = ma.dropna().iloc[-1]
        ax.text(2025.05, y, f"{c}\n{100 * (post / pre - 1):+.0f}%", color=INK, va="center", fontsize=8.5)
    for x, lab in ((2019 + 6.6 / 12, "Ukrainian fee\nincrease"), (2022 + 1.8 / 12, "Invasion")):
        ax.axvline(x, color=INK2, lw=1, ls="--")
        ax.text(x + 0.08, ax.get_ylim()[1] * 0.97, lab, fontsize=7.5, color=INK2, va="top")
    ax.set_ylim(0, None)
    ax.set_xlim(2015, 2025.7)
    ax.set_xticks(range(2015, 2026))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_ylabel("Domestic patents per month")
    fig.tight_layout(rect=(0, 0.03, 1, 0.86))
    title(fig, "Domestic patents in Russia and Ukraine", "Inventions + utility models by filing month; thick: centred "
          "12-month average. Labels: change Apr 2022-Dec 2024 vs Jul 2020-Dec 2021")
    fig.text(0.01, 0.0, "Russia: invention grants by filing date and utility models, mass filers dropped. Ukraine: "
             "published applications.", fontsize=7.5, color=MUTED)
    save(fig, FIG, "fig107_ru_ua_total_monthly")


def main():
    fig_totals()


if __name__ == "__main__":
    main()
