# FMCG Sales Analytics · Power BI Dashboard

An end-to-end sales analytics project for a Bangladeshi FMCG business: data profiling and quality checks, a star-schema model in Power BI, 33 DAX measures, a three-page interactive dashboard, and a management summary with recommendations. A small Python script recomputes every headline figure from the raw workbook so the dashboard can be checked independently.

![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-33%20measures-6B4C7A)
![Python](https://img.shields.io/badge/Python-pandas%20%7C%20matplotlib-3776AB?logo=python&logoColor=white)
![Data](https://img.shields.io/badge/data-62%2C952%20order%20lines-5A9279)

![Executive Overview](docs/images/dashboard_executive_overview.png)

## Contents

- [Headline numbers](#headline-numbers)
- [Key findings](#key-findings)
- [Dashboard](#dashboard)
- [Data model](#data-model)
- [DAX measures](#dax-measures)
- [Data quality](#data-quality)
- [Recommendations](#recommendations)
- [Repository layout](#repository-layout)
- [Getting started](#getting-started)
- [Tech stack](#tech-stack)

## Headline numbers

January 2023 to December 2025, all values in Bangladeshi Taka (BDT).

| Net revenue | Gross profit | Contribution margin | Units | Target | Achievement |
|---|---|---|---|---|---|
| 246.19m | 56.62m (23.0%) | 43.18m (17.5%) | 3.09m | 249.33m | 98.74% |

## Key findings

### 1. Revenue grows, margin does not keep up

Net revenue rose from 73.53m in 2023 to 82.65m in 2024 (+12.4%) and 90.01m in 2025 (+8.9%). Contribution margin fell from 18.3% to 16.7% in 2024 and recovered only to 17.6% in 2025. Every year closed about 1.3% short of target.

![Monthly revenue vs target](docs/images/monthly_revenue_vs_target.png)

### 2. Staples is the largest category and the only one that loses money

Staples brings in 62.44m (25.4% of revenue) at a contribution margin of −9.6%. Four SKUs carry the loss: Soybean Oil 5L (−3.10m), Soybean Oil 1L (−2.19m), Chinigura Rice 5kg (−0.59m) and Red Lentil 1kg (−0.13m). Personal Care earns 41.0% on less revenue.

![Category revenue and margin](docs/images/category_revenue_margin.png)

### 3. Channel mix matters as much as volume

General Trade and Modern Trade are almost the same size (53.8m and 54.4m), yet General Trade earns 21.3% at a 4.7% discount rate while Modern Trade earns 15.9% after a 10.7% discount rate. E-commerce is small and the most heavily discounted.

![Channel discount vs margin](docs/images/channel_discount_vs_margin.png)

### 4. Promotions buy revenue at a lower margin

Promotional lines make up 44.4% of revenue. Their weighted discount rate is 10.4% against 3.7% on regular lines, and their contribution margin is 14.9% against 19.7%. In Staples, promotional sales push the loss from bad to worse.

![Promo vs regular margin](docs/images/promo_vs_regular_margin.png)

### 5. Dhaka carries the business; Rangpur and Chattogram miss target most

Dhaka contributes 42.9% of revenue at 99.0% of target. Rangpur (98.27%) and Chattogram (98.38%) are furthest behind, and Cox's Bazar has the weakest margin of all 19 markets at 15.7%.

![Target achievement by division](docs/images/division_target_achievement.png)

## Dashboard

Three pages at 1920 × 1080, each with drop-down slicers, a KPI band, page navigation and a Reset Filters button. Conditional colours flag weak margin and missed targets, and every threshold is written in the visual title.

| Page | Slicers | What it answers |
|---|---|---|
| Executive Overview | Year, Quarter, Division, Category, Channel | What is happening: revenue vs target, trend, margin by category, achievement by division |
| Product & Promotion Analysis | Product, Brand, Category, Pack Size, Promo/Regular | What drives it: top and bottom SKUs, category treemap, discount vs revenue, promo vs regular |
| Market & Channel Performance | Year, Month, Division, Market Type, Channel | Where it happens: division vs target, channel margin and share, market ranking, division × category target matrix |

<details>
<summary><b>Product & Promotion Analysis</b></summary>

![Product & Promotion Analysis](docs/images/dashboard_product_promotion.png)
</details>

<details>
<summary><b>Market & Channel Performance</b></summary>

![Market & Channel Performance](docs/images/dashboard_market_channel.png)
</details>

## Data model

A star schema with `Sales_Fact` (one row per order line) filtered by four dimensions through one-to-many, single-direction relationships. `Sales_Target` sits at a coarser grain (month × division × category). It is related to `Dim_Date` only, and division and category are applied inside the `Target Revenue` measure with `TREATAS`, which keeps a single filter path and counts each target row once.

![Model diagram](docs/images/model_diagram.png)

| Table | Rows | Grain |
|---|---|---|
| Sales_Fact | 62,952 | Order line |
| Dim_Product | 30 | Product (SKU) |
| Dim_Market | 19 | Market, with division, type and region |
| Dim_Channel | 6 | Sales channel |
| Dim_Date | 1,096 | Day, marked as date table |
| Sales_Target | 2,012 | Month × Division × Category |

## DAX measures

33 measures in seven display folders. The full list with formulas is in [reports/DAX_Measure_List.pdf](reports/DAX_Measure_List.pdf).

| Folder | Measures |
|---|---|
| C1 Core | Net Revenue, Gross Sales, Discount Amount, COGS, Gross Profit, Distribution Cost, Contribution Margin, Total Units, Order Lines |
| C2 Profitability | Gross Profit Margin %, Contribution Margin %, Average Selling Price, Average Discount %, Discount Rate |
| C3 Time | Net Revenue YTD, Previous Year Revenue, YoY Revenue Change, YoY Growth % |
| C4 Advanced time | MoM Revenue Growth %, Rolling 3 Month Revenue, Rolling 12 Month Revenue |
| C5 Ranking | Revenue Rank by Product, Revenue Rank by Market |
| C6 Target | Target Revenue, Revenue vs Target, Target Achievement %, Target Gap |
| C7 Promotion | Promo / Regular Revenue, Promo Revenue Share, Promo / Regular Contribution Margin, Promo vs Regular Contribution Margin |

```dax
Target Revenue =
CALCULATE (
    SUM ( Sales_Target[TargetRevenue] ),
    TREATAS ( VALUES ( Dim_Market[Division] ), Sales_Target[Division] ),
    TREATAS ( VALUES ( Dim_Product[Category] ), Sales_Target[Category] )
)

Contribution Margin % = DIVIDE ( [Contribution Margin], [Net Revenue] )
Discount Rate         = DIVIDE ( [Discount Amount], [Gross Sales] )   -- weighted, 6.8%
```

Margins and discount rates are weighted (total over total), not averages of row percentages. The simple average discount is 7.4% against a weighted 6.8%; the weighted figure is used for all commentary.

## Data quality

- No missing values, duplicate keys or orphan foreign keys in any sheet. Fact dates match the calendar exactly.
- 3,987 lines have negative gross profit and 6,765 have negative contribution margin, almost all in Staples. They are real trading losses and are kept.
- Four month × division × category combinations have no target; none of them has sales, so no revenue goes untargeted.
- Every financial identity (GrossSales = Units × ListPrice, NetRevenue = GrossSales − Discount, and so on) holds on every line. The only difference is DiscountAmount rounding, at most BDT 0.005.

Details: [reports/Data_Quality_And_Power_Query_Notes.pdf](reports/Data_Quality_And_Power_Query_Notes.pdf).

## Recommendations

| Priority | Evidence | Action | KPI to watch |
|---|---|---|---|
| 1 | Soybean Oil 1L/5L and Chinigura Rice lose 5.88m in contribution margin | Reset prices or renegotiate supply cost; stop promoting these SKUs until each covers its distribution cost | Contribution Margin % (Staples, by SKU) |
| 2 | Promo lines earn 14.9% vs 19.7%; Modern Trade and E-commerce discount at 10.7% and 14.7% | Approve promotions only if forecast margin stays above 15%; review every campaign after it ends | Discount Rate, Promo Revenue Share |
| 3 | Rangpur and Chattogram are furthest from target | Monthly target review focused on Personal Care and Home Care distribution rather than deeper discounts | Target Achievement %, Target Gap |

Full write-up: [reports/Management_Summary.pdf](reports/Management_Summary.pdf).

## Repository layout

```
.
├── analysis/
│   └── fmcg_analysis.py        # recomputes KPIs, writes the README charts
├── data/
│   └── FMCG_Sales_Analytics_Dataset.xlsx
├── docs/images/                # dashboard screenshots and charts
├── powerbi/
│   ├── FMCG_Sales_Analytics.pbix
│   └── FMCG_Elegant_Lavender_Theme.json
└── reports/
    ├── Dashboard_Export.pdf
    ├── Management_Summary.pdf
    ├── DAX_Measure_List.pdf
    ├── Model_And_Dashboard_Notes.pdf
    └── Data_Quality_And_Power_Query_Notes.pdf
```

## Getting started

**Dashboard.** Open `powerbi/FMCG_Sales_Analytics.pbix` in Power BI Desktop (Windows). If the data source path is not found, go to *Transform data → Data source settings → Change Source* and point it at `data/FMCG_Sales_Analytics_Dataset.xlsx`, then refresh.

**Independent check.**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python analysis/fmcg_analysis.py
```

The script asserts that net revenue and target totals match the dashboard cards, prints the headline figures and regenerates the charts in `docs/images/`.

## Tech stack

- **Power BI Desktop**: Power Query (M) for loading and typing, star-schema model, DAX measures, PBIR report format, custom JSON theme
- **Python**: pandas and openpyxl for profiling and reconciliation, matplotlib for charts
- **Design**: plum and lavender palette, red/amber/green exception colours with values always printed so colour is never the only cue

## License

Code is released under the MIT License (see [LICENSE](LICENSE)). The dataset was supplied for coursework and is included for reproducibility only.
