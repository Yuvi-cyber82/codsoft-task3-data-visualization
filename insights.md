# Insights — Bhoomi Retail sales, Jan 2023 to Dec 2024

Dataset: 5,000 orders · 12 cities · 14 sub-categories

## The headline numbers

| Metric | Value |
|---|---|
| Total revenue | ₹14.4Cr |
| Total profit | ₹51.2L |
| Overall margin | 3.6% |
| Average order value | ₹29K |
| Median order value | ₹10K |
| Year-on-year growth | +11.9% |
| Loss-making orders | 17.4% |

## 1. The biggest category is not the most valuable one

Electronics brings in 69% of revenue but
returns only a 0.3% margin. Home Decor sells far less
(8% of revenue) yet earns a
19.2% margin — ₹22.3L of actual profit.
Judging category performance on revenue alone points the business in the wrong direction.

**See:** `01_bar_revenue_by_category.png`

## 2. Discounting past 30% destroys the order

Orders discounted above 30% average -₹3K in profit — a loss —
against ₹4K for undiscounted orders.
17% of all orders finish below break-even, and nearly all of
them sit in the deep-discount bands.

**See:** `06_scatter_sales_vs_profit.png`, `08_box_profit_by_discount.png`

## 3. Demand is seasonal, and the swing is severe

Order volume peaks in the festive window and bottoms out in February — the busiest
month carries close to twice the orders of the quietest one, in both years.
Monthly *revenue* is lumpier than monthly *orders*, because a few very large
Laptop and Sofa orders can move a month's total on their own; order count is the
cleaner read on demand. Revenue still peaked in October 2024 at
₹88.8L against ₹32.5L in July 2023.
Because discounts are also deepest in the festive window, the busiest months are
not automatically the most profitable ones.

**See:** `03_line_monthly_orders.png`

## 4. Order values are heavily skewed

The mean order (₹29K) is about
2.9× the median (₹10K),
because a small number of Laptop and Sofa orders stretch the tail. Any planning that
uses "average order value" without checking the distribution will overestimate the
typical customer.

**See:** `05_histogram_order_value.png`

## 5. Growth is concentrated in two regions

West (₹5.3Cr) and South (₹4.1Cr)
together produce 66% of revenue,
while East contributes 10%.

**See:** `07_heatmap_region_category.png`

## 6. Delivery speed shows up directly in ratings

Orders delivered within 3 days average 4.75/5. Orders taking 8 days or more average
3.38/5 — a drop of 1.37 points, concentrated in Furniture, which is the
slowest category to ship.

## What the business should do next

1. Cap discounts at 30% except on genuine clearance stock.
2. Give Home Decor and Apparel more of the festive marketing budget — they convert
   discount spend into profit far better than Electronics does.
3. Fix Furniture delivery times before scaling that category further.
4. Build the February and July calendar around margin, not volume.
