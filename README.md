# CODSOFT — Task 3: Data Visualization Dashboard

**Yuvraj Naktode** · B.Tech CSE · [GitHub](https://github.com/Yuvi-cyber82) · [LinkedIn](https://linkedin.com/in/yuvraj-naktode-47100b278)

A complete sales-analytics dashboard built on a two-year retail dataset — static
charts in **Matplotlib + Seaborn**, and an interactive HTML dashboard in **Plotly**.

---

## What the task asked for, and where it is

| Requirement | Delivered in |
|---|---|
| Visualizations using Matplotlib / Seaborn / Plotly | all three used across `src/visualizations.py` and `src/dashboard.py` |
| Bar chart | `charts/01_bar_revenue_by_category.png`, `charts/02_bar_top_subcategories.png` |
|  Line chart | `charts/03_line_monthly_orders.png` |
| Pie chart | `charts/04_pie_segment_share.png` |
| Histogram | `charts/05_histogram_order_value.png` |
| Scatter plot | `charts/06_scatter_sales_vs_profit.png` |
| Titles, labels, legends, colour scheme | one shared theme applied in `apply_theme()`, used by every chart |
| Insights presented clearly | `reports/insights.md` + a takeaway line printed on each chart |
| **Bonus: interactive dashboard** | `dashboard.html` — Plotly, with a working region filter |

Two extra charts are included beyond the brief: a Seaborn **heatmap**
(`07_heatmap_region_category.png`) and a **box plot**
(`08_box_profit_by_discount.png`), plus a single-sheet summary
(`00_dashboard_overview.png`).

---

## Quick start

```bash
pip install -r requirements.txt

python src/generate_dataset.py     # 1. build data/retail_sales.csv
python src/visualizations.py       # 2. write charts/*.png + reports/insights.md
python src/dashboard.py            # 3. write dashboard.html
```

Then open `dashboard.html` in any browser. No server needed.

> The dashboard loads plotly.js from a CDN, so keep an internet connection on
> first open. Everything else runs fully offline.

---

## Project structure

```
codsoft-task3/
├── data/
│   └── retail_sales.csv           5,000 orders, 16 columns
├── src/
│   ├── generate_dataset.py        builds the dataset
│   ├── visualizations.py          Matplotlib + Seaborn charts
│   └── dashboard.py               Plotly interactive dashboard
├── charts/                        9 PNG charts at 150 dpi
├── reports/
│   └── insights.md                the written analysis
├── dashboard.html                 the interactive dashboard
├── requirements.txt
└── README.md
```

---

## The dataset

Synthetic but realistic: 5,000 orders for a fictional Indian home & lifestyle
retailer, Jan 2023 – Dec 2024, across 12 cities and 14 sub-categories.

| Column | Description |
|---|---|
| `order_id`, `order_date`, `ship_date`, `ship_days` | order and fulfilment timing |
| `city`, `state`, `region` | delivery location |
| `segment` | Consumer / Corporate / Home Office |
| `category`, `sub_category` | product hierarchy |
| `payment_mode` | UPI, cards, net banking, COD |
| `quantity`, `sales`, `discount`, `profit` | transaction values |
| `customer_rating` | 1–5 post-delivery rating |

The generator deliberately encodes real retail behaviour — festive-season demand
spikes, year-on-year growth, margins collapsing under deep discounts, and ratings
falling as delivery slows. The charts then have genuine patterns to find rather
than random noise.

**Using your own data instead:** drop any CSV with comparable columns into
`data/retail_sales.csv` and re-run steps 2 and 3.

---

## What the analysis found

1. **The biggest category is not the most valuable one.** Electronics is 69% of
   revenue at a 0.3% margin; Home Decor is 8% of revenue at a 19.2% margin and
   earns more actual profit. Ranking categories by revenue points the business
   the wrong way.
2. **Discounting past 30% destroys the order.** 17.4% of all orders finish below
   break-even, almost all in the deep-discount bands.
3. **Revenue swings 2.7× across the year**, peaking in October and bottoming in
   July — and because discounts are deepest during the festive window, the
   busiest months are not the most profitable ones.
4. **Order values are heavily right-skewed** — the mean (₹29K) is roughly 3× the
   median (₹10K), so planning around the average overstates the typical customer.
5. **Delivery speed shows up directly in ratings**, with the gap concentrated in
   Furniture, the slowest category to ship.

Full write-up with the supporting numbers: `reports/insights.md`.

---

## Techniques used

- **Pandas** — `groupby`, `pivot_table`, `resample`, `cut` for banding, period conversion
- **Matplotlib** — custom `rcParams` theme, `GridSpec` dashboard layout, `FuncFormatter`
  for ₹ lakh/crore axis labels, annotations, twin axes, log scales
- **Seaborn** — `barplot`, `histplot`, `heatmap`, `boxplot` on a shared palette
- **Plotly.js** — `Plotly.react()` for filter-driven redraws, range slider, custom
  hover templates, dual-axis combo chart, colour-scaled scatter
- **NumPy** — log-spaced histogram bins, seeded random generation for reproducibility

---

## Submission checklist

- [ ] Push this folder to GitHub as `CODSOFT` (or `codsoft-task3`)
- [ ] Record a short demo video walking through `dashboard.html` and the charts
- [ ] Post the video on LinkedIn, tag **@CodSoft**, use **#codsoft**
- [ ] Submit the repo link in the CodSoft task-submission form
