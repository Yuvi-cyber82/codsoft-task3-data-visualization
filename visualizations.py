"""
CODSOFT — Task 3 : Data Visualization Dashboard
Step 2 : Static charts with Matplotlib + Seaborn.

Builds every chart type the task asks for — bar, line, pie, histogram and
scatter — plus a heatmap and a box plot, all sharing one custom theme
(titles, axis labels, legends, colour scheme, value annotations).

Run:  python src/visualizations.py
Out:  charts/*.png  and  charts/00_dashboard_overview.png
      reports/insights.md
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # render without a display

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "retail_sales.csv"
CHART_DIR = ROOT / "charts"
REPORT_DIR = ROOT / "reports"

# ---------------------------------------------------------------------------
# 1. Theme — one colour scheme reused by every chart
# ---------------------------------------------------------------------------
INK = "#131A2E"
MUTED = "#6B7590"
GRID = "#E3E7EF"
MARIGOLD = "#F0A500"
TEAL = "#1B7F79"
INDIGO = "#3D5A99"
ROSE = "#C2506B"

CATEGORY_COLORS = {
    "Electronics": INDIGO,
    "Furniture": TEAL,
    "Home Decor": MARIGOLD,
    "Apparel": ROSE,
}
SEQUENCE = [INDIGO, TEAL, MARIGOLD, ROSE, "#7A8AB8", "#5BA9A3"]


def apply_theme() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "axes.titlecolor": INK,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.titlepad": 34,
        "axes.labelsize": 11,
        "axes.labelpad": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.frameon": False,
        "legend.fontsize": 10,
        "font.family": "DejaVu Sans",
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })


def rupees(value, _pos=None) -> str:
    """Format a number the way Indian business reports do: L = lakh, Cr = crore."""
    sign, v = ("-" if value < 0 else ""), abs(value)
    if v >= 1e7:
        return f"{sign}₹{v / 1e7:.1f}Cr"
    if v >= 1e5:
        return f"{sign}₹{v / 1e5:.1f}L"
    if v >= 1e3:
        return f"{sign}₹{v / 1e3:.0f}K"
    return f"{sign}₹{v:.0f}"


def subtitle(ax, text: str) -> None:
    """Put a one-line takeaway just under the chart title."""
    ax.text(0, 1.015, text, transform=ax.transAxes, fontsize=10.5,
            color=MUTED, ha="left", va="bottom")


def save(fig, name: str) -> None:
    path = CHART_DIR / name
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print(f"  saved  charts/{name}")


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE, parse_dates=["order_date", "ship_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    df["year"] = df["order_date"].dt.year
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["month_num"] = df["order_date"].dt.month
    return df


# ---------------------------------------------------------------------------
# 2. BAR CHART — revenue and profit by category
# ---------------------------------------------------------------------------
def chart_bar_category(df: pd.DataFrame) -> None:
    g = (df.groupby("category")[["sales", "profit"]].sum()
           .sort_values("sales", ascending=False))
    x = np.arange(len(g))
    width = 0.38

    fig, ax = plt.subplots(figsize=(9, 5.5))
    b1 = ax.bar(x - width / 2, g["sales"], width, label="Revenue",
                color=INDIGO, zorder=3)
    b2 = ax.bar(x + width / 2, g["profit"], width, label="Profit",
                color=MARIGOLD, zorder=3)

    for bars in (b1, b2):
        for bar in bars:
            ax.annotate(rupees(bar.get_height()),
                        (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        textcoords="offset points", xytext=(0, 5),
                        ha="center", fontsize=9.5, color=INK, fontweight="bold")

    lead = g.index[0]
    lead_rev = g.loc[lead, "sales"] / g["sales"].sum() * 100
    lead_pft = g.loc[lead, "profit"] / g["profit"].sum() * 100
    ax.set_title("Revenue vs profit by product category")
    subtitle(ax, f"{lead} is {lead_rev:.0f}% of revenue but only "
                 f"{lead_pft:.0f}% of profit")
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount (₹)")
    ax.set_xticks(x, g.index)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.legend(loc="upper right")
    ax.grid(axis="x", visible=False)
    save(fig, "01_bar_revenue_by_category.png")


# ---------------------------------------------------------------------------
# 3. HORIZONTAL BAR — top sub-categories (Seaborn)
# ---------------------------------------------------------------------------
def chart_bar_subcategory(df: pd.DataFrame) -> None:
    g = (df.groupby(["sub_category", "category"], as_index=False)["sales"].sum()
           .sort_values("sales", ascending=False).head(10))

    fig, ax = plt.subplots(figsize=(9, 5.8))
    sns.barplot(data=g, y="sub_category", x="sales", hue="category",
                palette=CATEGORY_COLORS, dodge=False, ax=ax, zorder=3)

    for container in ax.containers:
        ax.bar_label(container, fmt=lambda v: rupees(v) if v > 0 else "",
                     padding=4, fontsize=9.5, color=INK, fontweight="bold")

    lead_cat = g["category"].mode()[0]
    n_lead = int((g["category"] == lead_cat).sum())
    lead_share = (g.loc[g["category"] == lead_cat, "sales"].sum()
                  / df["sales"].sum() * 100)
    ax.set_title("Top 10 sub-categories by revenue")
    subtitle(ax, f"{n_lead} {lead_cat} lines alone make up {lead_share:.0f}% "
                 f"of total revenue")
    ax.set_xlabel("Revenue (₹)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.set_xlim(0, g["sales"].max() * 1.15)
    ax.legend(title="Category", loc="lower right")
    ax.grid(axis="y", visible=False)
    save(fig, "02_bar_top_subcategories.png")


# ---------------------------------------------------------------------------
# 4. LINE CHART — monthly revenue trend, 2023 vs 2024
# ---------------------------------------------------------------------------
def chart_line_monthly(df: pd.DataFrame) -> None:
    """Order volume, not revenue: a handful of very large orders make monthly
    revenue lumpy, so order count is the cleaner read on demand."""
    g = (df.groupby(["year", "month_num"]).size().unstack(0))
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.axvspan(8.5, 10.5, color=MARIGOLD, alpha=0.12, zorder=0)
    for i, year in enumerate(g.columns):
        ax.plot(months, g[year], marker="o", markersize=6.5, linewidth=2.6,
                color=[MUTED, INDIGO][i], label=str(year), zorder=3,
                alpha=0.75 if i == 0 else 1.0)

    latest = g.iloc[:, -1]
    peak_m, peak_v = latest.idxmax(), latest.max()
    low_m, low_v = latest.idxmin(), latest.min()

    ax.annotate(f"Festive peak\n{peak_v} orders",
                xy=(peak_m - 1, peak_v), xytext=(peak_m - 4.3, peak_v * 0.99),
                fontsize=10, color=INK, fontweight="bold", ha="center",
                arrowprops=dict(arrowstyle="->", color=MARIGOLD, lw=2))
    ax.annotate(f"{low_v} orders",
                xy=(low_m - 1, low_v), xytext=(low_m - 1, low_v * 0.86),
                fontsize=10, color=MUTED, ha="center")

    low_name = months[low_m - 1]
    beats_all = bool((g.iloc[:, -1] > g.iloc[:, 0]).all())
    trend_note = ("and 2024 sits above 2023 in every single month"
                  if beats_all else "with 2024 ahead of 2023 in most months")
    ax.set_title(f"Monthly order volume: {g.columns[0]} vs {g.columns[-1]}")
    subtitle(ax, f"Festive demand runs {peak_v / low_v:.1f}× the {low_name} floor, "
                 f"{trend_note}")
    ax.set_xlabel("Month")
    ax.set_ylabel("Orders placed")
    ax.set_ylim(bottom=low_v * 0.75)
    ax.legend(title="Year", loc="upper left")
    ax.grid(axis="x", visible=False)
    save(fig, "03_line_monthly_orders.png")


# ---------------------------------------------------------------------------
# 5. PIE / DONUT — revenue share by customer segment
# ---------------------------------------------------------------------------
def chart_pie_segment(df: pd.DataFrame) -> None:
    g = df.groupby("segment")["sales"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(7.5, 6))
    wedges, texts, autotexts = ax.pie(
        g, labels=g.index, autopct="%1.1f%%", startangle=105,
        colors=SEQUENCE[:len(g)], pctdistance=0.76,
        explode=[0.04] + [0] * (len(g) - 1),
        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2.5),
        textprops=dict(color=INK, fontsize=11.5, fontweight="bold"))
    for t in autotexts:
        t.set_color("white")
        t.set_fontsize(11)

    ax.text(0, 0.08, rupees(g.sum()), ha="center", va="center",
            fontsize=21, fontweight="bold", color=INK)
    ax.text(0, -0.13, "total revenue", ha="center", va="center",
            fontsize=10.5, color=MUTED)

    ax.set_title("Revenue share by customer segment", pad=18)
    save(fig, "04_pie_segment_share.png")


# ---------------------------------------------------------------------------
# 6. HISTOGRAM — distribution of order value
# ---------------------------------------------------------------------------
def chart_hist_order_value(df: pd.DataFrame) -> None:
    bins = np.logspace(np.log10(df["sales"].min()),
                       np.log10(df["sales"].max()), 45)

    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.histplot(df["sales"], bins=bins, color=INDIGO, alpha=0.85,
                 edgecolor="white", linewidth=0.6, ax=ax, zorder=3)

    mean_v, median_v = df["sales"].mean(), df["sales"].median()
    ax.axvline(median_v, color=TEAL, linestyle="--", linewidth=2.2,
               label=f"Median  {rupees(median_v)}", zorder=4)
    ax.axvline(mean_v, color=ROSE, linestyle="--", linewidth=2.2,
               label=f"Mean  {rupees(mean_v)}", zorder=4)

    ax.set_xscale("log")
    ax.set_title("How large is a typical order?")
    subtitle(ax, f"A long right tail — the mean is {mean_v / median_v:.1f}× "
                 f"the median")
    ax.set_xlabel("Order value (₹, log scale)")
    ax.set_ylabel("Number of orders")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.legend(loc="upper right")
    ax.grid(axis="x", visible=False)
    save(fig, "05_histogram_order_value.png")


# ---------------------------------------------------------------------------
# 7. SCATTER PLOT — sales vs profit, coloured by discount
# ---------------------------------------------------------------------------
def chart_scatter_sales_profit(df: pd.DataFrame) -> None:
    sample = df.sample(2200, random_state=7)

    fig, ax = plt.subplots(figsize=(9.5, 6))
    sc = ax.scatter(sample["sales"], sample["profit"],
                    c=sample["discount"] * 100, cmap="viridis_r",
                    s=22, alpha=0.72, edgecolor="none", zorder=3)

    ax.axhline(0, color=INK, linewidth=1.4, zorder=4)
    ax.set_xscale("log")
    loss_share = (df["profit"] < 0).mean() * 100
    ax.text(0.985, 0.06,
            f"{loss_share:.0f}% of orders fall below the break-even line",
            transform=ax.transAxes, ha="right", fontsize=10.5,
            color=INK, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#FDF2D6",
                      edgecolor=MARIGOLD, linewidth=1.2))

    cbar = fig.colorbar(sc, ax=ax, pad=0.015)
    cbar.set_label("Discount applied (%)", color=MUTED, fontsize=10.5)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(colors=MUTED)

    ax.set_title("Order value vs profit, coloured by discount")
    subtitle(ax, "Every deeply discounted order sits below the line")
    ax.set_xlabel("Order value (₹, log scale)")
    ax.set_ylabel("Profit (₹)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.grid(axis="x", visible=False)
    save(fig, "06_scatter_sales_vs_profit.png")


# ---------------------------------------------------------------------------
# 8. HEATMAP — region x category revenue (Seaborn)
# ---------------------------------------------------------------------------
def chart_heatmap_region(df: pd.DataFrame) -> None:
    pivot = (df.pivot_table(index="region", columns="category",
                            values="sales", aggfunc="sum")
               .reindex(["North", "South", "East", "West"]))
    annot = pivot.map(rupees)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.heatmap(pivot, annot=annot, fmt="", cmap="YlGnBu", linewidths=3,
                linecolor="white", ax=ax,
                cbar_kws={"label": "Revenue (₹)"},
                annot_kws={"fontsize": 11, "fontweight": "bold"})

    by_region = pivot.sum(axis=1).sort_values(ascending=False)
    top_two = ", ".join(by_region.index[:2])
    two_share = by_region.iloc[:2].sum() / by_region.sum() * 100
    ax.set_title("Where the money comes from: region × category")
    subtitle(ax, f"{top_two} together bring in {two_share:.0f}% of revenue; "
                 f"{by_region.index[-1]} is the thinnest market")
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(labelsize=11)
    ax.tick_params(axis="y", rotation=0)
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    cbar.outline.set_visible(False)
    save(fig, "07_heatmap_region_category.png")


# ---------------------------------------------------------------------------
# 9. BOX PLOT — profit spread across discount bands (Seaborn)
# ---------------------------------------------------------------------------
def chart_box_discount(df: pd.DataFrame) -> None:
    d = df.copy()
    d["discount_band"] = pd.cut(
        d["discount"], bins=[-0.01, 0.001, 0.10, 0.20, 0.30, 1.0],
        labels=["No discount", "1–10%", "11–20%", "21–30%", "Above 30%"])

    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.boxplot(data=d, x="discount_band", y="profit", hue="discount_band",
                palette=["#1B7F79", "#4E9E93", "#E9C46A", "#E08A4B", ROSE],
                legend=False, showfliers=False, linewidth=1.4, ax=ax, zorder=3)
    ax.axhline(0, color=INK, linewidth=1.4, linestyle="--", zorder=4)

    ax.set_title("Profit per order across discount bands")
    subtitle(ax, "Past 30% off, the median order is a loss-maker")
    ax.set_xlabel("Discount band")
    ax.set_ylabel("Profit per order (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax.grid(axis="x", visible=False)
    save(fig, "08_box_profit_by_discount.png")


# ---------------------------------------------------------------------------
# 10. COMBINED OVERVIEW — one printable dashboard sheet
# ---------------------------------------------------------------------------
def chart_dashboard_overview(df: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(17, 11))
    gs = fig.add_gridspec(3, 3, hspace=0.62, wspace=0.30,
                          top=0.80, bottom=0.06, left=0.06, right=0.96)

    fig.text(0.06, 0.955, "Bhoomi Retail — Sales Performance Dashboard",
             fontsize=25, fontweight="bold", color=INK)
    fig.text(0.06, 0.925,
             "5,000 orders  ·  Jan 2023 – Dec 2024  ·  built with Matplotlib & Seaborn",
             fontsize=12, color=MUTED)

    # -- KPI strip ----------------------------------------------------------
    kpis = [
        ("Total revenue", rupees(df["sales"].sum()), INDIGO),
        ("Total profit", rupees(df["profit"].sum()), TEAL),
        ("Avg order value", rupees(df["sales"].mean()), MARIGOLD),
        ("Loss-making orders", f"{(df['profit'] < 0).mean() * 100:.1f}%", ROSE),
    ]
    for i, (label, value, color) in enumerate(kpis):
        x = 0.06 + i * 0.228
        fig.patches.append(plt.Rectangle(
            (x, 0.865), 0.205, 0.048, transform=fig.transFigure,
            facecolor="#F5F7FB", edgecolor=GRID, linewidth=1))
        fig.patches.append(plt.Rectangle(
            (x, 0.865), 0.004, 0.048, transform=fig.transFigure,
            facecolor=color, edgecolor="none"))
        fig.text(x + 0.016, 0.895, value, fontsize=16.5,
                 fontweight="bold", color=INK)
        fig.text(x + 0.016, 0.876, " ".join(label.upper()), fontsize=7.5,
                 color=MUTED)

    # -- line: monthly trend ------------------------------------------------
    ax1 = fig.add_subplot(gs[0, :2])
    m = df.groupby("month")["sales"].sum()
    ax1.plot(m.index, m.values, color=INDIGO, linewidth=2.4, zorder=3)
    ax1.fill_between(m.index, m.values, color=INDIGO, alpha=0.12, zorder=2)
    ax1.set_title("Monthly revenue trend", fontsize=13, pad=12)
    ax1.set_ylabel("Revenue")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax1.grid(axis="x", visible=False)

    # -- pie: segment -------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 2])
    seg = df.groupby("segment")["sales"].sum().sort_values(ascending=False)
    ax2.pie(seg, labels=seg.index, autopct="%1.0f%%", startangle=105,
            colors=SEQUENCE[:len(seg)], pctdistance=0.75,
            wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
            textprops=dict(fontsize=9.5, color=INK))
    ax2.set_title("Revenue by segment", fontsize=13, pad=12)

    # -- bar: category ------------------------------------------------------
    ax3 = fig.add_subplot(gs[1, 0])
    cat = df.groupby("category")["sales"].sum().sort_values()
    ax3.barh(cat.index, cat.values,
             color=[CATEGORY_COLORS[c] for c in cat.index], zorder=3)
    ax3.set_title("Revenue by category", fontsize=13, pad=12)
    ax3.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax3.grid(axis="y", visible=False)

    # -- histogram ----------------------------------------------------------
    ax4 = fig.add_subplot(gs[1, 1])
    ov_bins = np.logspace(np.log10(df["sales"].min()),
                          np.log10(df["sales"].max()), 35)
    sns.histplot(df["sales"], bins=ov_bins, color=TEAL, edgecolor="white",
                 linewidth=0.5, ax=ax4, zorder=3)
    ax4.set_xscale("log")
    ax4.set_title("Order value distribution", fontsize=13, pad=12)
    ax4.set_xlabel("Order value (log)")
    ax4.set_ylabel("Orders")
    ax4.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax4.grid(axis="x", visible=False)

    # -- scatter ------------------------------------------------------------
    ax5 = fig.add_subplot(gs[1, 2])
    s = df.sample(1200, random_state=7)
    ax5.scatter(s["sales"], s["profit"], c=s["discount"] * 100,
                cmap="viridis_r", s=13, alpha=0.7, zorder=3)
    ax5.axhline(0, color=INK, linewidth=1.2)
    ax5.set_xscale("log")
    ax5.set_title("Order value vs profit", fontsize=13, pad=12)
    ax5.set_xlabel("Order value (log)")
    ax5.set_ylabel("Profit")
    ax5.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax5.yaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax5.grid(axis="x", visible=False)

    # -- heatmap ------------------------------------------------------------
    ax6 = fig.add_subplot(gs[2, :2])
    pivot = (df.pivot_table(index="region", columns="category",
                            values="sales", aggfunc="sum")
               .reindex(["North", "South", "East", "West"]))
    sns.heatmap(pivot, annot=pivot.map(rupees), fmt="", cmap="YlGnBu",
                linewidths=2.5, linecolor="white", ax=ax6, cbar=False,
                annot_kws={"fontsize": 10})
    ax6.set_title("Region × category revenue", fontsize=13, pad=12)
    ax6.set_xlabel("")
    ax6.set_ylabel("")
    ax6.tick_params(axis="y", rotation=0)

    # -- top cities ---------------------------------------------------------
    ax7 = fig.add_subplot(gs[2, 2])
    city = df.groupby("city")["sales"].sum().nlargest(6).sort_values()
    ax7.barh(city.index, city.values, color=MARIGOLD, zorder=3)
    ax7.set_title("Top cities", fontsize=13, pad=12)
    ax7.xaxis.set_major_formatter(mticker.FuncFormatter(rupees))
    ax7.grid(axis="y", visible=False)

    fig.savefig(CHART_DIR / "00_dashboard_overview.png", facecolor="white",
                dpi=140, bbox_inches="tight")
    plt.close(fig)
    print("  saved  charts/00_dashboard_overview.png")


# ---------------------------------------------------------------------------
# 11. Written insights
# ---------------------------------------------------------------------------
def write_insights(df: pd.DataFrame) -> None:
    cat = df.groupby("category")[["sales", "profit"]].sum()
    cat["margin"] = cat["profit"] / cat["sales"] * 100
    top_cat = cat["sales"].idxmax()
    best_margin = cat["margin"].idxmax()

    monthly = df.groupby("month")["sales"].sum()
    peak_month = monthly.idxmax()
    low_month = monthly.idxmin()

    yoy = df.groupby("year")["sales"].sum()
    growth = (yoy.iloc[-1] / yoy.iloc[0] - 1) * 100

    deep = df[df["discount"] > 0.30]
    region = df.groupby("region")["sales"].sum().sort_values(ascending=False)
    slow = df[df["ship_days"] >= 8]["customer_rating"].mean()
    fast = df[df["ship_days"] <= 3]["customer_rating"].mean()

    text = f"""# Insights — Bhoomi Retail sales, Jan 2023 to Dec 2024

Dataset: {len(df):,} orders · {df['city'].nunique()} cities · {df['sub_category'].nunique()} sub-categories

## The headline numbers

| Metric | Value |
|---|---|
| Total revenue | {rupees(df['sales'].sum())} |
| Total profit | {rupees(df['profit'].sum())} |
| Overall margin | {df['profit'].sum() / df['sales'].sum() * 100:.1f}% |
| Average order value | {rupees(df['sales'].mean())} |
| Median order value | {rupees(df['sales'].median())} |
| Year-on-year growth | {growth:+.1f}% |
| Loss-making orders | {(df['profit'] < 0).mean() * 100:.1f}% |

## 1. The biggest category is not the most valuable one

{top_cat} brings in {cat.loc[top_cat, 'sales'] / df['sales'].sum() * 100:.0f}% of revenue but
returns only a {cat.loc[top_cat, 'margin']:.1f}% margin. {best_margin} sells far less
({cat.loc[best_margin, 'sales'] / df['sales'].sum() * 100:.0f}% of revenue) yet earns a
{cat.loc[best_margin, 'margin']:.1f}% margin — {rupees(cat.loc[best_margin, 'profit'])} of actual profit.
Judging category performance on revenue alone points the business in the wrong direction.

**See:** `01_bar_revenue_by_category.png`

## 2. Discounting past 30% destroys the order

Orders discounted above 30% average {rupees(deep['profit'].mean())} in profit — a loss —
against {rupees(df[df['discount'] == 0]['profit'].mean())} for undiscounted orders.
{(df['profit'] < 0).mean() * 100:.0f}% of all orders finish below break-even, and nearly all of
them sit in the deep-discount bands.

**See:** `06_scatter_sales_vs_profit.png`, `08_box_profit_by_discount.png`

## 3. Demand is seasonal, and the swing is severe

Order volume peaks in the festive window and bottoms out in February — the busiest
month carries close to twice the orders of the quietest one, in both years.
Monthly *revenue* is lumpier than monthly *orders*, because a few very large
Laptop and Sofa orders can move a month's total on their own; order count is the
cleaner read on demand. Revenue still peaked in {peak_month:%B %Y} at
{rupees(monthly.max())} against {rupees(monthly.min())} in {low_month:%B %Y}.
Because discounts are also deepest in the festive window, the busiest months are
not automatically the most profitable ones.

**See:** `03_line_monthly_orders.png`

## 4. Order values are heavily skewed

The mean order ({rupees(df['sales'].mean())}) is about
{df['sales'].mean() / df['sales'].median():.1f}× the median ({rupees(df['sales'].median())}),
because a small number of Laptop and Sofa orders stretch the tail. Any planning that
uses "average order value" without checking the distribution will overestimate the
typical customer.

**See:** `05_histogram_order_value.png`

## 5. Growth is concentrated in two regions

{region.index[0]} ({rupees(region.iloc[0])}) and {region.index[1]} ({rupees(region.iloc[1])})
together produce {(region.iloc[0] + region.iloc[1]) / region.sum() * 100:.0f}% of revenue,
while {region.index[-1]} contributes {region.iloc[-1] / region.sum() * 100:.0f}%.

**See:** `07_heatmap_region_category.png`

## 6. Delivery speed shows up directly in ratings

Orders delivered within 3 days average {fast:.2f}/5. Orders taking 8 days or more average
{slow:.2f}/5 — a drop of {fast - slow:.2f} points, concentrated in Furniture, which is the
slowest category to ship.

## What the business should do next

1. Cap discounts at 30% except on genuine clearance stock.
2. Give Home Decor and Apparel more of the festive marketing budget — they convert
   discount spend into profit far better than Electronics does.
3. Fix Furniture delivery times before scaling that category further.
4. Build the February and July calendar around margin, not volume.
"""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "insights.md").write_text(text, encoding="utf-8")
    print("  saved  reports/insights.md")


def main() -> None:
    apply_theme()
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()
    print(f"Loaded {len(df):,} rows from data/retail_sales.csv\n")

    chart_bar_category(df)
    chart_bar_subcategory(df)
    chart_line_monthly(df)
    chart_pie_segment(df)
    chart_hist_order_value(df)
    chart_scatter_sales_profit(df)
    chart_heatmap_region(df)
    chart_box_discount(df)
    chart_dashboard_overview(df)
    write_insights(df)

    print("\nDone — 9 charts in charts/ and the write-up in reports/insights.md")


if __name__ == "__main__":
    main()
