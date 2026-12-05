"""Independent recomputation of the dashboard KPIs and the README charts.

Usage: python analysis/fmcg_analysis.py
Reads data/FMCG_Sales_Analytics_Dataset.xlsx, prints the headline figures and
writes PNG charts to docs/images/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"
PLUM, ROSE, GREEN, AMBER, RED, GREY = "#6B4C7A", "#C77D9B", "#5A9279", "#D49A55", "#C65D6B", "#8A8290"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left",
    "figure.dpi": 150, "savefig.bbox": "tight",
})


def load():
    x = pd.read_excel(ROOT / "data" / "FMCG_Sales_Analytics_Dataset.xlsx", sheet_name=None)
    f = (x["Sales_Fact"]
         .merge(x["Dim_Product"], on="ProductID")
         .merge(x["Dim_Market"], on="MarketID")
         .merge(x["Dim_Channel"], on="ChannelID"))
    f["Date"] = pd.to_datetime(f["Date"])
    f["Month"] = f["Date"].dt.to_period("M").dt.to_timestamp()
    t = x["Sales_Target"]
    t["MonthStart"] = pd.to_datetime(t["MonthStart"])
    return f, t


def margin(df, by):
    g = df.groupby(by)[["NetRevenue", "ContributionMargin", "GrossSales", "DiscountAmount"]].sum()
    g["CM%"] = g.ContributionMargin / g.NetRevenue
    g["Disc%"] = g.DiscountAmount / g.GrossSales
    return g


def m(v):
    return v / 1e6


def main():
    f, t = load()
    OUT.mkdir(parents=True, exist_ok=True)

    rev, cm, gp, tgt = f.NetRevenue.sum(), f.ContributionMargin.sum(), f.GrossProfit.sum(), t.TargetRevenue.sum()
    # self-check: these totals are the reconciled figures shown on the dashboard cards
    assert round(rev, 2) == 246185138.09 and tgt == 249329262
    print(f"Net revenue  {rev:,.2f}\nGross profit {gp:,.2f} ({gp/rev:.1%})\n"
          f"Contribution {cm:,.2f} ({cm/rev:.1%})\nTarget       {tgt:,.0f} ({rev/tgt:.2%} achieved)")

    # 1. Monthly revenue vs target
    mon = f.groupby("Month").NetRevenue.sum()
    tm = t.groupby("MonthStart").TargetRevenue.sum()
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.bar(mon.index, m(mon), width=20, color=PLUM, label="Net revenue")
    ax.plot(tm.index, m(tm), color=ROSE, lw=2, label="Target")
    ax.set_title("Monthly net revenue vs target (BDT m)")
    ax.legend(frameon=False, loc="upper left")
    fig.savefig(OUT / "monthly_revenue_vs_target.png"); plt.close(fig)

    # 2. Category revenue and contribution margin %
    cat = margin(f, "Category").sort_values("NetRevenue")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    a1.barh(cat.index, m(cat.NetRevenue), color=PLUM)
    a1.set_title("Net revenue (BDT m)")
    cols = [RED if v < .10 else AMBER if v < .25 else GREEN for v in cat["CM%"]]
    a2.barh(cat.index, cat["CM%"] * 100, color=cols)
    a2.axvline(0, color=GREY, lw=.8)
    a2.set_title("Contribution margin %")
    for y, v in enumerate(cat["CM%"] * 100):
        a2.text(v + (1 if v >= 0 else -1), y, f"{v:.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=9)
    fig.savefig(OUT / "category_revenue_margin.png"); plt.close(fig)

    # 3. Channel: margin vs discount
    ch = margin(f, "Channel").sort_values("CM%")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.scatter(ch["Disc%"] * 100, ch["CM%"] * 100, s=m(ch.NetRevenue) * 12, color=PLUM, alpha=.75)
    for name, r in ch.iterrows():
        ax.annotate(name, (r["Disc%"] * 100, r["CM%"] * 100), xytext=(8, 4), textcoords="offset points", fontsize=9)
    ax.set_xlabel("Weighted discount rate %")
    ax.set_ylabel("Contribution margin %")
    ax.set_title("Channels: deeper discounts, thinner margins (bubble = revenue)")
    fig.savefig(OUT / "channel_discount_vs_margin.png"); plt.close(fig)

    # 4. Promo vs regular by category
    pr = f.pivot_table(index="Category", columns="PromoFlag", values=["NetRevenue", "ContributionMargin"], aggfunc="sum")
    cmp = (pr["ContributionMargin"] / pr["NetRevenue"] * 100).sort_values("Regular")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    y = range(len(cmp))
    ax.barh([i + .2 for i in y], cmp["Regular"], height=.4, color=GREEN, label="Regular")
    ax.barh([i - .2 for i in y], cmp["Promo"], height=.4, color=ROSE, label="Promo")
    ax.set_yticks(list(y), cmp.index)
    ax.axvline(0, color=GREY, lw=.8)
    ax.set_title("Contribution margin % on promotional vs regular sales")
    ax.legend(frameon=False, loc="lower right")
    fig.savefig(OUT / "promo_vs_regular_margin.png"); plt.close(fig)

    # 5. Target achievement by division
    fd = f.groupby([f.Month.rename("MonthStart"), "Division", "Category"]).NetRevenue.sum()
    td = t.set_index(["MonthStart", "Division", "Category"]).TargetRevenue
    div = pd.concat([fd, td], axis=1).fillna(0).groupby(level="Division").sum()
    div = (div.NetRevenue / div.TargetRevenue * 100).sort_values()
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.barh(div.index, div, color=[RED if v < 98.5 else AMBER if v < 99 else GREEN for v in div])
    ax.set_xlim(97.5, 99.5)
    for yy, v in enumerate(div):
        ax.text(v + .02, yy, f"{v:.2f}%", va="center", fontsize=9)
    ax.set_title("Target achievement % by division")
    fig.savefig(OUT / "division_target_achievement.png"); plt.close(fig)

    print(f"Charts written to {OUT}")


if __name__ == "__main__":
    main()
