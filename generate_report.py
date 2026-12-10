import csv
import html
import random
from collections import defaultdict
from datetime import date
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORT_PATH = BASE_DIR / "dashboard.html"

MONTHS = [
    "2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
    "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12",
]
REGIONS = ["North", "South", "East", "West"]
CATEGORIES = ["Electronics", "Furniture", "Clothing", "Office"]


def money(value):
    return f"${value:,.0f}"


def generate_sales():
    random.seed(42)
    sales = []
    month_base = [1.0, 1.03, 1.08, 1.05, 1.12, 1.16, 1.14, 1.18, 1.21, 1.26, 1.42, 1.55]
    category_base = {
        "Electronics": 62000,
        "Furniture": 43000,
        "Clothing": 38000,
        "Office": 26000,
    }
    region_factor = {"North": 1.12, "South": 0.94, "East": 1.05, "West": 1.18}

    for month_index, month in enumerate(MONTHS):
        for region in REGIONS:
            for category in CATEGORIES:
                unit_revenue = category_base[category] * month_base[month_index]
                unit_revenue *= region_factor[region]
                unit_revenue *= random.uniform(0.92, 1.08)
                revenue = round(unit_revenue)
                cost_ratio = {"Electronics": 0.68, "Furniture": 0.61, "Clothing": 0.54, "Office": 0.58}[category]
                cost = round(revenue * cost_ratio * random.uniform(0.96, 1.04))
                sales.append({
                    "month": month,
                    "region": region,
                    "category": category,
                    "revenue": revenue,
                    "cost": cost,
                    "profit": revenue - cost,
                })
    return sales


def write_csv(sales):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / "retail_sales.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["month", "region", "category", "revenue", "cost", "profit"])
        writer.writeheader()
        writer.writerows(sales)
    return path


def build_report(sales):
    total_revenue = sum(row["revenue"] for row in sales)
    total_cost = sum(row["cost"] for row in sales)
    total_profit = sum(row["profit"] for row in sales)
    margin = total_profit / total_revenue * 100

    monthly = defaultdict(int)
    for row in sales:
        monthly[row["month"]] += row["revenue"]
    monthly_values = [monthly[month] for month in MONTHS]
    monthly_max = max(monthly_values)

    category = defaultdict(int)
    for row in sales:
        category[row["category"]] += row["revenue"]
    category_values = sorted(category.items(), key=lambda item: item[1], reverse=True)

    region_profit = defaultdict(int)
    region_revenue = defaultdict(int)
    for row in sales:
        region_profit[row["region"]] += row["profit"]
        region_revenue[row["region"]] += row["revenue"]

    top_region = max(region_profit, key=region_profit.get)
    top_category = category_values[0][0]
    highest_month = MONTHS[monthly_values.index(monthly_max)]

    months_html = ""
    for month, value in zip(MONTHS, monthly_values):
        label = date.fromisoformat(month + "-01").strftime("%b")
        height = max(18, round(value / monthly_max * 170))
        months_html += (
            f'<div class="bar-column"><div class="bar-value">{money(value)}</div>'
            f'<div class="bar" style="height:{height}px"></div>'
            f'<div class="bar-label">{label}</div></div>'
        )

    categories_html = ""
    category_max = category_values[0][1]
    for name, value in category_values:
        width = round(value / category_max * 100)
        categories_html += (
            f'<div class="category-row"><div class="category-name">{html.escape(name)}</div>'
            f'<div class="category-track"><div class="category-fill" style="width:{width}%"></div></div>'
            f'<div class="category-value">{money(value)}</div></div>'
        )

    regions_html = ""
    for region in ["North", "South", "East", "West"]:
        profit_margin = region_profit[region] / region_revenue[region] * 100
        regions_html += (
            "<tr>"
            f"<td>{html.escape(region)}</td>"
            f"<td>{money(region_revenue[region])}</td>"
            f"<td>{money(region_profit[region])}</td>"
            f"<td>{profit_margin:.1f}%</td>"
            "</tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Retail Analytics 2025</title>
  <style>
    :root {{
      --ink: #172033; --muted: #697386; --line: #e7ebf2;
      --panel: #ffffff; --blue: #315efb; --cyan: #65d5ea; --navy: #18264a;
      --green: #17a673; --cream: #f5f7fb;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Inter, "Segoe UI", sans-serif; background: var(--cream); color: var(--ink); }}
    .shell {{ max-width: 1180px; margin: 0 auto; padding: 28px; }}
    .header {{ display: flex; justify-content: space-between; align-items: end; margin-bottom: 22px; }}
    h1 {{ margin: 0; font-size: 30px; letter-spacing: -0.7px; }}
    .subtitle {{ margin-top: 6px; color: var(--muted); }}
    .badge {{ background: #eaf0ff; color: #315efb; border-radius: 999px; padding: 8px 12px; font-weight: 700; font-size: 13px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 14px; }}
    .card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; box-shadow: 0 8px 24px rgba(40, 52, 82, 0.05); }}
    .kpi {{ padding: 18px 20px; }}
    .kpi-label {{ color: var(--muted); font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }}
    .kpi-value {{ margin-top: 8px; font-size: 27px; font-weight: 800; }}
    .kpi-note {{ margin-top: 5px; color: var(--green); font-size: 12px; }}
    .grid {{ display: grid; grid-template-columns: 1.55fr 1fr; gap: 14px; }}
    .panel {{ padding: 20px; }}
    .panel-title {{ margin: 0 0 18px; font-size: 16px; }}
    .bars {{ height: 220px; display: flex; align-items: end; gap: 12px; border-bottom: 1px solid var(--line); }}
    .bar-column {{ flex: 1; height: 220px; display: flex; flex-direction: column; justify-content: end; align-items: center; }}
    .bar {{ width: 100%; max-width: 48px; background: linear-gradient(180deg, var(--cyan), var(--blue)); border-radius: 7px 7px 2px 2px; }}
    .bar-value {{ display: none; }}
    .bar-label {{ height: 24px; padding-top: 7px; color: var(--muted); font-size: 12px; }}
    .category-row {{ display: grid; grid-template-columns: 86px 1fr 86px; align-items: center; gap: 10px; margin: 16px 0; }}
    .category-name {{ font-size: 13px; }}
    .category-track {{ height: 10px; background: #edf1f7; border-radius: 999px; overflow: hidden; }}
    .category-fill {{ height: 100%; background: var(--blue); border-radius: 999px; }}
    .category-value {{ text-align: right; font-size: 13px; font-weight: 700; }}
    .insights {{ margin-top: 14px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
    .insight {{ padding: 16px 18px; }}
    .insight strong {{ display: block; color: var(--blue); margin-bottom: 5px; }}
    .insight span {{ color: var(--muted); font-size: 13px; line-height: 1.45; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th {{ text-align: left; color: var(--muted); font-size: 12px; padding: 10px 8px; border-bottom: 1px solid var(--line); }}
    td {{ padding: 12px 8px; border-bottom: 1px solid var(--line); font-size: 13px; }}
    tr:last-child td {{ border-bottom: 0; }}
  </style>
</head>
<body>
  <main class="shell">
    <header class="header">
      <div>
        <h1>Retail Analytics 2025</h1>
        <div class="subtitle">Monthly sales performance by region and category</div>
      </div>
      <div class="badge">Portfolio Preview</div>
    </header>

    <section class="kpis">
      <article class="card kpi"><div class="kpi-label">Revenue</div><div class="kpi-value">{money(total_revenue)}</div><div class="kpi-note">12-month total</div></article>
      <article class="card kpi"><div class="kpi-label">Gross Profit</div><div class="kpi-value">{money(total_profit)}</div><div class="kpi-note">After estimated cost</div></article>
      <article class="card kpi"><div class="kpi-label">Profit Margin</div><div class="kpi-value">{margin:.1f}%</div><div class="kpi-note">Above 30% target</div></article>
      <article class="card kpi"><div class="kpi-label">Top Region</div><div class="kpi-value">{html.escape(top_region)}</div><div class="kpi-note">{money(region_profit[top_region])} profit</div></article>
    </section>

    <section class="grid">
      <article class="card panel">
        <h2 class="panel-title">Revenue trend</h2>
        <div class="bars">{months_html}</div>
      </article>
      <article class="card panel">
        <h2 class="panel-title">Revenue by category</h2>
        {categories_html}
      </article>
    </section>

    <section class="insights">
      <article class="card insight"><strong>Growth signal</strong><span>{highest_month} delivered the highest monthly revenue.</span></article>
      <article class="card insight"><strong>Category leader</strong><span>{html.escape(top_category)} generated the largest revenue contribution.</span></article>
      <article class="card insight"><strong>Regional opportunity</strong><span>{html.escape(top_region)} leads on profit; lower-margin regions need review.</span></article>
    </section>

    <section class="card panel" style="margin-top:14px">
      <h2 class="panel-title">Regional performance</h2>
      <table>
        <thead><tr><th>Region</th><th>Revenue</th><th>Profit</th><th>Margin</th></tr></thead>
        <tbody>{regions_html}</tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def main():
    sales = generate_sales()
    csv_path = write_csv(sales)
    REPORT_PATH.write_text(build_report(sales), encoding="utf-8")
    print(f"Created {csv_path}")
    print(f"Created {REPORT_PATH}")


if __name__ == "__main__":
    main()
