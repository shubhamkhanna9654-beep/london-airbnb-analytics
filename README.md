# London Airbnb Analytics

**What drives the price of a London Airbnb, which boroughs earn hosts
the most, and how professional has "home sharing" become?**

An end-to-end data analytics project using **Python (VS Code), SQL,
Microsoft Excel and Power BI** on 59,905 London listings.

![Price map](images/06_price_map.png)

## Key findings

- **Median price is GBP 175/night** (mean GBP 248 - luxury listings
  pull the average up, which is why this project reports medians).
  The middle 50% of listings cost GBP 100-280.
- **Location is the biggest price driver.** Westminster is the most
  expensive borough (median GBP 282/night, also the most listings
  at 7,960); Sutton is cheapest (median GBP 83). Central London
  costs roughly 3.4x outer London.
- **Entire homes dominate supply**: 67.6% of listings (median
  GBP 227), vs private rooms at 31.9% (median GBP 80).
- **Superhosts charge a ~15% premium** (median GBP 195 vs GBP 169)
  and are booked far more: about 114 occupied nights/year vs 51
  for regular hosts (estimated).
- **This is no longer just spare rooms.** 37% of listings are
  available 300+ days a year, and about 42% belong to hosts running
  6 or more listings.
- **Better ratings, higher prices** - but gently: listings rated
  4.8-5.0 stars have a median of GBP 178 vs GBP 156 for <=4.0 stars.
  20.5% of listings have no reviews yet.
- **Price model**: HistGradientBoosting predicts nightly price with
  MAE GBP 55 and R2 (log) 0.79 - a typical prediction is within
  about 20% of the real price. Borough, room type and size matter
  far more than reviews.

![Median price by borough](images/02_median_price_by_borough.png)

## Data

- Source: [Inside Airbnb](https://insideairbnb.com/) London snapshot,
  **17 September 2026**, licensed CC BY 4.0.
- Raw file: 91,954 listings x 90 columns.
- **Important data quality note:** 32,049 raw listings (35%) had no
  price in this snapshot and were excluded from price analysis,
  leaving **59,905 listings**. This is reported, not hidden -
  see `notebooks/01_data_cleaning.py`.
- Prices are nightly rates in GBP as listed. Occupancy and revenue
  are Inside Airbnb *estimates*, not Airbnb's actual booking data.

## Tools and project structure

| Tool | What it does here | Where |
|---|---|---|
| Python (pandas, matplotlib, scikit-learn) | Cleaning, EDA charts, price model | `notebooks/` |
| SQL (standard SQL, verified in SQLite) | 14 business questions | `sql/`, results in `docs/sql_results.md` |
| Microsoft Excel | KPI summary, borough & room-type tables with conditional formatting and charts | `excel/london_airbnb_analysis.xlsx` |
| Power BI | Interactive dashboard (Overview, Borough, Hosts, Map) | Build guide + DAX in `powerbi/` |
| BI dashboard (HTML) | **[Open the interactive dashboard](dashboard/index.html)** - KPI cards, borough/room-type/host pages, price map, slicer filters | `dashboard/index.html` |

```
london-airbnb-analytics/
|-- data/            raw snapshot (not in git) + listings_clean.csv
|-- notebooks/       01 cleaning, 02 EDA, 03 model, 04 SQL runner, 05 Excel
|-- sql/             table definition + 14 business questions
|-- excel/           formatted workbook
|-- dashboard/       interactive HTML BI dashboard (open index.html)
|-- powerbi/         Power BI build guide + DAX measures
|-- images/          charts used in this README
|-- docs/            findings, SQL results, model results, learning guide
`-- README.md
```

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows; on Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

python notebooks/01_data_cleaning.py   # raw -> data/listings_clean.csv
python notebooks/02_eda.py             # charts + docs/findings.md
python notebooks/03_price_model.py     # model + docs/model_results.md
python notebooks/04_run_sql.py         # SQL answers -> docs/sql_results.md
python notebooks/05_excel_workbook.py  # Excel workbook
```

The raw snapshot (`data/listings.csv.gz`) is not stored in git
because of its size; download the London listings file from
Inside Airbnb and place it in `data/`. The Power BI dashboard is
built in Power BI Desktop by following `powerbi/README.md`.

## Charts

| Price distribution | Price by room type |
|---|---|
| ![Price distribution](images/01_price_distribution.png) | ![Room type](images/03_price_by_room_type.png) |

| Price by rating | Availability |
|---|---|
| ![Rating](images/04_price_by_rating.png) | ![Availability](images/05_availability.png) |

![Feature importance](images/07_feature_importance.png)

## Limitations

- One snapshot in time (September 2026): prices and availability
  change by season, so do not treat this as a full-year picture.
- 35% of raw listings had no price and were excluded; if those
  listings differ systematically, results could shift.
- Occupancy/revenue are model estimates by Inside Airbnb, based on
  reviews and availability - useful for comparison, not exact income.
- The price model cannot see photos, description quality or the
  exact street, which is why a ~20% typical error remains.

## Author

**Shubham Khanna** - Data Analyst | Python, SQL, Power BI, Excel
[LinkedIn](https://www.linkedin.com/in/shubham-khanna-3809a32ba)

Data: Inside Airbnb (CC BY 4.0). This project is for learning and
portfolio purposes and is not affiliated with Airbnb.
