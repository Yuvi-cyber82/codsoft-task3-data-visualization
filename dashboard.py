"""
CODSOFT — Task 3 : Data Visualization Dashboard
Step 3 (bonus) : Interactive dashboard with Plotly.

Builds a single self-contained HTML page — no server, no Dash, no Power BI
licence. Open dashboard.html in any browser and you get:

  * live KPI tiles
  * a region filter that redraws every chart
  * hover tooltips, zoom, pan, legend toggles and a time range slider
  * export-to-PNG on every chart (Plotly's mode bar)

The Python side aggregates the data once per region and embeds the result as
JSON; the JavaScript side redraws the charts with Plotly.react() when the
filter changes.

Run:  python src/dashboard.py
Out:  dashboard.html
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "retail_sales.csv"
OUT_FILE = ROOT / "dashboard.html"

REGIONS = ["All India", "North", "South", "East", "West"]
MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------------------------------------------------------------------------
# Aggregation — one payload per region option
# ---------------------------------------------------------------------------
def summarise(df: pd.DataFrame) -> dict:
    monthly = (df.set_index("order_date")
                 .resample("MS")[["sales", "profit"]].sum().round(0))
    monthly_orders = df.set_index("order_date").resample("MS").size()

    cat = df.groupby("category")[["sales", "profit"]].sum()
    cat["margin"] = (cat["profit"] / cat["sales"] * 100).round(1)
    cat = cat.sort_values("sales", ascending=False)

    seg = df.groupby("segment")["sales"].sum().sort_values(ascending=False)
    cities = df.groupby("city")["sales"].sum().nlargest(8).sort_values()

    # month x category revenue, for the seasonality heatmap
    heat = (df.pivot_table(index="category", columns=df["order_date"].dt.strftime("%b"),
                           values="sales", aggfunc="sum")
              .reindex(columns=MONTH_ORDER).fillna(0).round(0))

    # log-spaced histogram of order value
    bins = np.logspace(np.log10(df["sales"].min()),
                       np.log10(df["sales"].max()), 34)
    counts, edges = np.histogram(df["sales"], bins=bins)
    centres = np.sqrt(edges[:-1] * edges[1:])

    sample = df.sample(min(1500, len(df)), random_state=7)

    return {
        "kpi": {
            "revenue": float(df["sales"].sum()),
            "profit": float(df["profit"].sum()),
            "margin": float(df["profit"].sum() / df["sales"].sum() * 100),
            "orders": int(len(df)),
            "aov": float(df["sales"].mean()),
            "loss_share": float((df["profit"] < 0).mean() * 100),
            "rating": float(df["customer_rating"].mean()),
        },
        "monthly": {
            "x": [d.strftime("%Y-%m-%d") for d in monthly.index],
            "sales": monthly["sales"].tolist(),
            "profit": monthly["profit"].tolist(),
            "orders": monthly_orders.tolist(),
        },
        "category": {
            "labels": cat.index.tolist(),
            "sales": cat["sales"].round(0).tolist(),
            "margin": cat["margin"].tolist(),
        },
        "segment": {
            "labels": seg.index.tolist(),
            "values": seg.round(0).tolist(),
        },
        "cities": {
            "labels": cities.index.tolist(),
            "values": cities.round(0).tolist(),
        },
        "heatmap": {
            "x": MONTH_ORDER,
            "y": heat.index.tolist(),
            "z": heat.values.tolist(),
        },
        "histogram": {
            "x": np.round(centres, 0).tolist(),
            "y": counts.tolist(),
        },
        "scatter": {
            "sales": sample["sales"].round(0).tolist(),
            "profit": sample["profit"].round(0).tolist(),
            "discount": (sample["discount"] * 100).round(0).tolist(),
            "category": sample["category"].tolist(),
        },
        "sparkline": monthly["sales"].tolist(),
    }


def build_payload() -> dict:
    df = pd.read_csv(DATA_FILE, parse_dates=["order_date", "ship_date"])
    payload = {"All India": summarise(df)}
    for region in REGIONS[1:]:
        payload[region] = summarise(df[df["region"] == region])
    return payload


# ---------------------------------------------------------------------------
# The page
# ---------------------------------------------------------------------------
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bhoomi Retail — Sales Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js" charset="utf-8"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap" rel="stylesheet">
<style>
  :root{
    --ink:#131A2E; --muted:#6B7590; --line:#E3E7EF; --paper:#F2F4F8;
    --card:#FFFFFF; --indigo:#3D5A99; --teal:#1B7F79; --marigold:#F0A500;
    --rose:#C2506B;
    --display:"Bricolage Grotesque","IBM Plex Sans",system-ui,sans-serif;
    --body:"IBM Plex Sans",system-ui,-apple-system,sans-serif;
    --mono:"IBM Plex Mono",ui-monospace,monospace;
  }
  *{box-sizing:border-box}
  body{
    margin:0; background:var(--paper); color:var(--ink);
    font-family:var(--body); font-size:15px; line-height:1.5;
    -webkit-font-smoothing:antialiased;
  }
  .wrap{max-width:1320px; margin:0 auto; padding:32px 24px 64px}

  /* ---------- header ---------- */
  header{
    background:var(--ink); color:#fff; border-radius:18px;
    padding:30px 32px 0; overflow:hidden; position:relative;
  }
  .eyebrow{
    font-family:var(--mono); font-size:11px; letter-spacing:.16em;
    text-transform:uppercase; color:var(--marigold); margin:0 0 10px;
  }
  header h1{
    font-family:var(--display); font-weight:800; font-size:clamp(28px,4.2vw,46px);
    line-height:1.04; margin:0 0 8px; letter-spacing:-.02em;
  }
  header p{margin:0 0 22px; color:#A9B3CC; max-width:60ch; font-size:14.5px}
  /* signature: 24 months of revenue as a ribbon along the header base */
  .ribbon{display:flex; align-items:flex-end; gap:3px; height:64px; margin:0 -32px;
          padding:0 32px; opacity:.95}
  .ribbon span{flex:1; background:var(--indigo); border-radius:2px 2px 0 0;
               transition:height .5s cubic-bezier(.2,.7,.3,1), background .3s}
  .ribbon span.peak{background:var(--marigold)}

  /* ---------- filter ---------- */
  .filterbar{
    display:flex; flex-wrap:wrap; align-items:center; gap:10px;
    margin:26px 0 22px;
  }
  .filterbar .label{
    font-family:var(--mono); font-size:11px; letter-spacing:.14em;
    text-transform:uppercase; color:var(--muted); margin-right:6px;
  }
  .chip{
    font:inherit; font-size:14px; cursor:pointer; padding:8px 16px;
    border:1px solid var(--line); border-radius:999px; background:var(--card);
    color:var(--ink); transition:.18s;
  }
  .chip:hover{border-color:var(--indigo); color:var(--indigo)}
  .chip[aria-pressed="true"]{
    background:var(--ink); border-color:var(--ink); color:#fff;
  }
  .chip:focus-visible{outline:3px solid var(--marigold); outline-offset:2px}

  /* ---------- kpi ---------- */
  .kpis{display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px}
  .kpi{
    background:var(--card); border:1px solid var(--line); border-radius:14px;
    padding:18px 20px; border-top:3px solid var(--accent,var(--indigo));
  }
  .kpi .k{
    font-family:var(--mono); font-size:10.5px; letter-spacing:.14em;
    text-transform:uppercase; color:var(--muted); margin-bottom:8px;
  }
  .kpi .v{font-family:var(--display); font-weight:700; font-size:30px; letter-spacing:-.02em}
  .kpi .s{font-size:12.5px; color:var(--muted); margin-top:4px}

  /* ---------- grid ---------- */
  .grid{display:grid; grid-template-columns:repeat(12,1fr); gap:16px; margin-top:16px}
  .card{
    background:var(--card); border:1px solid var(--line); border-radius:14px;
    padding:20px 20px 8px; min-width:0;
  }
  .card h2{
    font-family:var(--display); font-weight:600; font-size:17px;
    margin:0 0 2px; letter-spacing:-.01em;
  }
  .card .note{font-size:13px; color:var(--muted); margin:0 0 10px}
  .span8{grid-column:span 8} .span4{grid-column:span 4}
  .span6{grid-column:span 6} .span12{grid-column:span 12}
  @media(max-width:900px){
    .span8,.span4,.span6{grid-column:span 12}
  }

  /* ---------- takeaways ---------- */
  .takeaways{
    margin-top:16px; background:var(--card); border:1px solid var(--line);
    border-radius:14px; padding:24px 26px;
  }
  .takeaways h2{font-family:var(--display); font-size:19px; margin:0 0 14px}
  .takeaways ol{margin:0; padding-left:20px}
  .takeaways li{margin-bottom:10px}
  .takeaways b{color:var(--indigo)}
  footer{margin-top:28px; font-size:13px; color:var(--muted); text-align:center}
  @media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <p class="eyebrow">CODSOFT · Data Science Internship · Task 3</p>
    <h1>Bhoomi Retail<br>Sales Performance Dashboard</h1>
    <p>5,000 orders across 12 Indian cities, January 2023 to December 2024.
       Pick a region to redraw every chart; hover any point for detail, drag to
       zoom, click a legend entry to hide a series.</p>
    <div class="ribbon" id="ribbon" title="Monthly revenue, Jan 2023 – Dec 2024"></div>
  </header>

  <div class="filterbar">
    <span class="label">Region</span>
    <div id="chips"></div>
  </div>

  <div class="kpis" id="kpis"></div>

  <div class="grid">
    <div class="card span8">
      <h2>Revenue and profit over time</h2>
      <p class="note">Order count (right axis) is the cleaner demand signal —
         monthly revenue is lumpier because a few very large orders move a whole
         month. Drag the slider below the chart to focus on a period.</p>
      <div id="trend"></div>
    </div>
    <div class="card span4">
      <h2>Revenue by segment</h2>
      <p class="note">Share of total sales.</p>
      <div id="segment"></div>
    </div>

    <div class="card span6">
      <h2>Category revenue vs margin</h2>
      <p class="note">Bars are revenue; the line is profit margin.</p>
      <div id="category"></div>
    </div>
    <div class="card span6">
      <h2>Order value vs profit</h2>
      <p class="note">Colour shows the discount applied.</p>
      <div id="scatter"></div>
    </div>

    <div class="card span6">
      <h2>Order value distribution</h2>
      <p class="note">Log scale — most orders are small, a few are very large.</p>
      <div id="histogram"></div>
    </div>
    <div class="card span6">
      <h2>Top cities by revenue</h2>
      <p class="note">Eight highest-earning cities.</p>
      <div id="cities"></div>
    </div>

    <div class="card span12">
      <h2>Seasonality by category</h2>
      <p class="note">Revenue per month, summed across both years.</p>
      <div id="heatmap"></div>
    </div>
  </div>

  <div class="takeaways">
    <h2>What the data says</h2>
    <ol id="takeaways"></ol>
  </div>

  <footer>
    Built with Python, Pandas and Plotly · Yuvraj Naktode · CODSOFT Data Science Internship
  </footer>
</div>

<script>
const DATA = __PAYLOAD__;
const REGIONS = __REGIONS__;

const C = {ink:"#131A2E", muted:"#6B7590", line:"#E3E7EF",
           indigo:"#3D5A99", teal:"#1B7F79", marigold:"#F0A500", rose:"#C2506B"};
const CAT_COLOR = {"Electronics":C.indigo, "Furniture":C.teal,
                   "Home Decor":C.marigold, "Apparel":C.rose};
const FONT = {family:"IBM Plex Sans, system-ui, sans-serif", size:12.5, color:C.muted};

let current = REGIONS[0];

/* ---------- helpers ---------- */
function rupees(v){
  const s = v < 0 ? "-" : "", a = Math.abs(v);
  if (a >= 1e7) return s + "₹" + (a/1e7).toFixed(2) + " Cr";
  if (a >= 1e5) return s + "₹" + (a/1e5).toFixed(1) + " L";
  if (a >= 1e3) return s + "₹" + (a/1e3).toFixed(0) + "K";
  return s + "₹" + a.toFixed(0);
}

const LAYOUT = {
  margin:{l:56, r:18, t:12, b:44},
  height:320,
  font:FONT,
  paper_bgcolor:"rgba(0,0,0,0)",
  plot_bgcolor:"rgba(0,0,0,0)",
  hoverlabel:{bgcolor:C.ink, font:{family:FONT.family, color:"#fff", size:12.5},
              bordercolor:C.ink},
  xaxis:{gridcolor:C.line, zeroline:false, linecolor:C.line},
  yaxis:{gridcolor:C.line, zeroline:false, linecolor:C.line},
  legend:{orientation:"h", y:-0.22, x:0, font:{size:12}}
};
const CONFIG = {displaylogo:false, responsive:true,
  modeBarButtonsToRemove:["lasso2d","select2d","autoScale2d"],
  toImageButtonOptions:{format:"png", scale:2, filename:"bhoomi-chart"}};

function layout(extra){
  return Object.assign(JSON.parse(JSON.stringify(LAYOUT)), extra || {});
}

/* ---------- header ribbon ---------- */
function drawRibbon(d){
  const vals = d.sparkline, max = Math.max.apply(null, vals);
  const el = document.getElementById("ribbon");
  el.innerHTML = "";
  vals.forEach(function(v){
    const bar = document.createElement("span");
    bar.style.height = Math.max(4, (v / max) * 60) + "px";
    if (v / max > 0.92) bar.className = "peak";
    el.appendChild(bar);
  });
}

/* ---------- KPI tiles ---------- */
function drawKpis(d){
  const k = d.kpi;
  const tiles = [
    {k:"Total revenue", v:rupees(k.revenue), s:k.orders.toLocaleString("en-IN") + " orders", c:C.indigo},
    {k:"Total profit",  v:rupees(k.profit),  s:k.margin.toFixed(1) + "% margin", c:C.teal},
    {k:"Average order value", v:rupees(k.aov), s:"per order", c:C.marigold},
    {k:"Loss-making orders", v:k.loss_share.toFixed(1) + "%", s:"below break-even", c:C.rose},
    {k:"Avg customer rating", v:k.rating.toFixed(2) + " / 5", s:"all orders", c:C.indigo}
  ];
  document.getElementById("kpis").innerHTML = tiles.map(function(t){
    return '<div class="kpi" style="--accent:' + t.c + '">' +
           '<div class="k">' + t.k + '</div>' +
           '<div class="v">' + t.v + '</div>' +
           '<div class="s">' + t.s + '</div></div>';
  }).join("");
}

/* ---------- charts ---------- */
function drawTrend(d){
  const m = d.monthly;
  const traces = [
    {x:m.x, y:m.sales, name:"Revenue", type:"scatter", mode:"lines",
     line:{color:C.indigo, width:2.6, shape:"spline"}, fill:"tozeroy",
     fillcolor:"rgba(61,90,153,0.10)",
     hovertemplate:"%{x|%b %Y}<br>Revenue %{customdata}<extra></extra>",
     customdata:m.sales.map(rupees)},
    {x:m.x, y:m.profit, name:"Profit", type:"scatter", mode:"lines",
     line:{color:C.marigold, width:2.4, shape:"spline"},
     hovertemplate:"%{x|%b %Y}<br>Profit %{customdata}<extra></extra>",
     customdata:m.profit.map(rupees)},
    {x:m.x, y:m.orders, name:"Orders", type:"scatter", mode:"lines",
     yaxis:"y2", line:{color:C.teal, width:1.8, dash:"dot", shape:"spline"},
     hovertemplate:"%{x|%b %Y}<br>%{y} orders<extra></extra>"}
  ];
  Plotly.react("trend", traces, layout({
    height:340,
    xaxis:{gridcolor:C.line, linecolor:C.line, rangeslider:{thickness:0.10}, type:"date"},
    yaxis:{gridcolor:C.line, linecolor:C.line, tickprefix:"₹", tickformat:".2s"},
    yaxis2:{overlaying:"y", side:"right", showgrid:false, zeroline:false,
            rangemode:"tozero", linecolor:C.line,
            title:{text:"orders", font:{size:11}}},
    margin:{l:58, r:52, t:12, b:44}
  }), CONFIG);
}

function drawSegment(d){
  const s = d.segment;
  Plotly.react("segment", [{
    labels:s.labels, values:s.values, type:"pie", hole:0.58, sort:true,
    direction:"clockwise", rotation:110,
    marker:{colors:[C.indigo, C.teal, C.marigold], line:{color:"#fff", width:3}},
    textinfo:"percent", textfont:{size:13, color:"#fff", family:FONT.family},
    hovertemplate:"%{label}<br>%{customdata} · %{percent}<extra></extra>",
    customdata:s.values.map(rupees)
  }], layout({
    height:340, margin:{l:10, r:10, t:10, b:56},
    showlegend:true, legend:{orientation:"h", y:-0.06, x:0.5, xanchor:"center"}
  }), CONFIG);
}

function drawCategory(d){
  const c = d.category;
  const traces = [
    {x:c.labels, y:c.sales, type:"bar", name:"Revenue",
     marker:{color:c.labels.map(function(l){return CAT_COLOR[l] || C.indigo;})},
     hovertemplate:"%{x}<br>Revenue %{customdata}<extra></extra>",
     customdata:c.sales.map(rupees)},
    {x:c.labels, y:c.margin, type:"scatter", mode:"lines+markers+text",
     name:"Profit margin", yaxis:"y2",
     line:{color:C.ink, width:2, dash:"dot"},
     marker:{size:9, color:C.ink},
     text:c.margin.map(function(v){return v.toFixed(1) + "%";}),
     textposition:"top center",
     textfont:{size:11.5, color:C.ink, family:FONT.family},
     hovertemplate:"%{x}<br>Margin %{y:.1f}%<extra></extra>"}
  ];
  Plotly.react("category", traces, layout({
    yaxis:{gridcolor:C.line, linecolor:C.line, tickprefix:"₹", tickformat:".2s"},
    yaxis2:{overlaying:"y", side:"right", ticksuffix:"%", showgrid:false,
            zeroline:false, rangemode:"tozero", linecolor:C.line},
    margin:{l:56, r:54, t:14, b:44}
  }), CONFIG);
}

function drawScatter(d){
  const s = d.scatter;
  Plotly.react("scatter", [{
    x:s.sales, y:s.profit, mode:"markers", type:"scatter",
    marker:{size:6, opacity:0.72, color:s.discount, colorscale:"Viridis",
            reversescale:true,
            colorbar:{title:{text:"Discount %", font:{size:11}}, thickness:11,
                      len:0.85, outlinewidth:0, tickfont:{size:10.5}}},
    text:s.category,
    customdata:s.sales.map(function(v,i){return [rupees(v), rupees(s.profit[i])];}),
    hovertemplate:"%{text}<br>Order %{customdata[0]}<br>" +
                  "Profit %{customdata[1]}<br>Discount %{marker.color}%<extra></extra>"
  }], layout({
    xaxis:{type:"log", gridcolor:C.line, linecolor:C.line,
           title:{text:"Order value (log scale)", font:{size:12}},
           tickprefix:"₹", tickformat:".2s"},
    yaxis:{gridcolor:C.line, linecolor:C.line, zeroline:true,
           zerolinecolor:C.ink, zerolinewidth:1.4,
           title:{text:"Profit", font:{size:12}}, tickprefix:"₹", tickformat:".2s"},
    margin:{l:60, r:10, t:14, b:52}
  }), CONFIG);
}

function drawHistogram(d){
  const h = d.histogram;
  Plotly.react("histogram", [{
    x:h.x, y:h.y, type:"bar",
    marker:{color:C.teal, line:{color:"#fff", width:0.5}},
    hovertemplate:"around %{customdata}<br>%{y} orders<extra></extra>",
    customdata:h.x.map(rupees)
  }], layout({
    bargap:0.04,
    xaxis:{type:"log", gridcolor:C.line, linecolor:C.line,
           title:{text:"Order value (log scale)", font:{size:12}},
           tickprefix:"₹", tickformat:".2s"},
    yaxis:{gridcolor:C.line, linecolor:C.line,
           title:{text:"Orders", font:{size:12}}},
    margin:{l:56, r:10, t:14, b:52}
  }), CONFIG);
}

function drawCities(d){
  const c = d.cities;
  Plotly.react("cities", [{
    x:c.values, y:c.labels, type:"bar", orientation:"h",
    marker:{color:C.marigold},
    text:c.values.map(rupees), textposition:"auto",
    textfont:{size:11.5, family:FONT.family},
    hovertemplate:"%{y}<br>%{text}<extra></extra>"
  }], layout({
    xaxis:{gridcolor:C.line, linecolor:C.line, tickprefix:"₹", tickformat:".2s"},
    yaxis:{gridcolor:"rgba(0,0,0,0)", linecolor:C.line},
    margin:{l:96, r:14, t:14, b:44}
  }), CONFIG);
}

function drawHeatmap(d){
  const h = d.heatmap;
  Plotly.react("heatmap", [{
    x:h.x, y:h.y, z:h.z, type:"heatmap", colorscale:"YlGnBu",
    xgap:3, ygap:3,
    colorbar:{thickness:11, len:0.9, outlinewidth:0, tickfont:{size:10.5},
              tickprefix:"₹", tickformat:".2s"},
    hovertemplate:"%{y} · %{x}<br>%{customdata}<extra></extra>",
    customdata:h.z.map(function(row){return row.map(rupees);})
  }], layout({
    height:300,
    xaxis:{gridcolor:"rgba(0,0,0,0)", linecolor:C.line},
    yaxis:{gridcolor:"rgba(0,0,0,0)", linecolor:C.line},
    margin:{l:96, r:10, t:14, b:44}
  }), CONFIG);
}

/* ---------- takeaways, recomputed for the active region ---------- */
function drawTakeaways(d){
  const c = d.category, k = d.kpi;
  const topIdx = 0;
  let bestMargin = 0;
  c.margin.forEach(function(m, i){ if (m > c.margin[bestMargin]) bestMargin = i; });
  const total = c.sales.reduce(function(a, b){return a + b;}, 0);
  const m = d.monthly, peak = m.sales.indexOf(Math.max.apply(null, m.sales));
  const low = m.sales.indexOf(Math.min.apply(null, m.sales));
  const fmtMonth = function(iso){
    const dt = new Date(iso);
    return dt.toLocaleString("en-GB", {month:"long", year:"numeric"});
  };

  const items = [
    "<b>" + c.labels[topIdx] + "</b> brings in " +
      (c.sales[topIdx] / total * 100).toFixed(0) + "% of revenue at a " +
      c.margin[topIdx].toFixed(1) + "% margin, while <b>" + c.labels[bestMargin] +
      "</b> earns " + c.margin[bestMargin].toFixed(1) +
      "%. Ranking categories by revenue alone hides where the profit is.",
    "<b>" + k.loss_share.toFixed(0) + "% of orders finish below break-even.</b> " +
      "The scatter shows them clustered in the deep-discount colours — margin " +
      "cannot absorb a discount past roughly 30%.",
    "Revenue peaks in <b>" + fmtMonth(m.x[peak]) + "</b> (" + rupees(m.sales[peak]) +
      ") and bottoms out in <b>" + fmtMonth(m.x[low]) + "</b> (" + rupees(m.sales[low]) +
      ") — a " + (m.sales[peak] / m.sales[low]).toFixed(1) + "× swing driven by the festive season.",
    "The average order is " + rupees(k.aov) + ", but the distribution is heavily " +
      "right-skewed: planning around that average overstates what a typical customer spends."
  ];
  document.getElementById("takeaways").innerHTML =
    items.map(function(t){return "<li>" + t + "</li>";}).join("");
}

/* ---------- render + filter ---------- */
function render(region){
  current = region;
  const d = DATA[region];
  drawRibbon(d); drawKpis(d); drawTrend(d); drawSegment(d); drawCategory(d);
  drawScatter(d); drawHistogram(d); drawCities(d); drawHeatmap(d);
  drawTakeaways(d);
  document.querySelectorAll("#chips .chip").forEach(function(b){
    b.setAttribute("aria-pressed", String(b.dataset.region === region));
  });
}

document.getElementById("chips").innerHTML = REGIONS.map(function(r){
  return '<button class="chip" data-region="' + r + '" aria-pressed="false">' +
         r + '</button>';
}).join(" ");
document.querySelectorAll("#chips .chip").forEach(function(b){
  b.addEventListener("click", function(){ render(b.dataset.region); });
});

render(REGIONS[0]);
window.addEventListener("resize", function(){
  ["trend","segment","category","scatter","histogram","cities","heatmap"]
    .forEach(function(id){ Plotly.Plots.resize(document.getElementById(id)); });
});
</script>
</body>
</html>
"""


def main() -> None:
    payload = build_payload()
    html = (TEMPLATE
            .replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":")))
            .replace("__REGIONS__", json.dumps(REGIONS)))
    OUT_FILE.write_text(html, encoding="utf-8")
    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"Saved dashboard.html ({size_kb:.0f} KB) — open it in any browser.")
    print(f"Regions available: {', '.join(REGIONS)}")


if __name__ == "__main__":
    main()
