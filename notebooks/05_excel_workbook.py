"""
05_excel_workbook.py
--------------------
London Airbnb Analytics - Step 5: Excel workbook

Goal:
    Build excel/london_airbnb_analysis.xlsx with:
      - Summary   : headline KPIs
      - Borough   : pivot-style table by borough + conditional
                    formatting (colour scales) + bar chart
      - RoomType  : pivot-style table by room type + bar chart
      - SampleData: first 1,000 clean rows with filters

    Everything is computed from data/listings_clean.csv, so the
    numbers match the Python, SQL and Power BI parts exactly.

Run from the project root:
    python notebooks/05_excel_workbook.py
"""

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = PROJECT_ROOT / "data" / "listings_clean.csv"
EXCEL_FILE = PROJECT_ROOT / "excel" / "london_airbnb_analysis.xlsx"
EXCEL_FILE.parent.mkdir(exist_ok=True)

df = pd.read_csv(CLEAN_FILE)

# --- Shared styles -------------------------------------------------
NAVY_FILL = PatternFill("solid", fgColor="1E3A5F")
TEAL_FILL = PatternFill("solid", fgColor="0F766E")
WHITE_BOLD = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(color="1E3A5F", bold=True, size=16)
SUBTITLE_FONT = Font(color="6B7280", size=11)
BOLD = Font(bold=True)
GBP_FORMAT = '£#,##0'
PCT_FORMAT = '0.0%'


def style_header_row(sheet, row, max_col):
    """Paint a header row navy with white bold text."""
    for col in range(1, max_col + 1):
        cell = sheet.cell(row=row, column=col)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.alignment = Alignment(horizontal="center", vertical="center")


def auto_width(sheet, widths):
    for i, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width


wb = Workbook()

# ------------------------------------------------------------------
# Sheet 1: Summary (KPIs)
# ------------------------------------------------------------------
ws = wb.active
ws.title = "Summary"
ws["A1"] = "London Airbnb Analytics - Summary"
ws["A1"].font = TITLE_FONT
ws["A2"] = "Inside Airbnb London snapshot, 17 September 2026 | Author: Shubham Khanna"
ws["A2"].font = SUBTITLE_FONT

kpis = [
    ("Total listings (with valid price)", len(df), '#,##0'),
    ("Total hosts", df["host_id"].nunique(), '#,##0'),
    ("Boroughs covered", df["neighbourhood_cleansed"].nunique(), '#,##0'),
    ("Median price per night", df["price"].median(), GBP_FORMAT),
    ("Mean price per night", df["price"].mean(), GBP_FORMAT),
    ("25th percentile price", df["price"].quantile(0.25), GBP_FORMAT),
    ("75th percentile price", df["price"].quantile(0.75), GBP_FORMAT),
    ("99th percentile price", df["price"].quantile(0.99), GBP_FORMAT),
    ("Entire home/apt share", (df["room_type"] == "Entire home/apt").mean(), PCT_FORMAT),
    ("Private room share", (df["room_type"] == "Private room").mean(), PCT_FORMAT),
    ("Superhost share", df["host_is_superhost"].mean(), PCT_FORMAT),
    ("Median availability (days/year)", df["availability_365"].median(), '#,##0'),
    ("Median estimated occupancy (nights/year)",
     df["estimated_occupancy_l365d"].median(), '#,##0'),
    ("Median estimated revenue (GBP/year)",
     df["estimated_revenue_l365d"].median(), GBP_FORMAT),
    ("Listings with no reviews", (df["number_of_reviews"] == 0).mean(), PCT_FORMAT),
]

ws["A4"] = "KPI"
ws["B4"] = "Value"
style_header_row(ws, 4, 2)
row = 5
for label, value, fmt in kpis:
    ws.cell(row=row, column=1, value=label)
    cell = ws.cell(row=row, column=2, value=float(value))
    cell.number_format = fmt
    cell.font = BOLD
    row += 1

ws.cell(row=row + 1, column=1,
        value="Note: 32,049 of 91,954 raw listings had no price in the "
              "snapshot and were excluded. See README for details.")
auto_width(ws, [48, 22])

# ------------------------------------------------------------------
# Sheet 2: Borough (pivot-style table + colour scale + chart)
# ------------------------------------------------------------------
borough = (
    df.groupby("neighbourhood_cleansed")
    .agg(
        listings=("id", "count"),
        median_price=("price", "median"),
        avg_price_capped=("price_capped", "mean"),
        superhost_share=("host_is_superhost", "mean"),
        median_occupancy=("estimated_occupancy_l365d", "median"),
        median_revenue=("estimated_revenue_l365d", "median"),
    )
    .reset_index()
    .sort_values("median_price", ascending=False)
)

ws2 = wb.create_sheet("Borough")
ws2["A1"] = "Listings and prices by borough (sorted by median price)"
ws2["A1"].font = TITLE_FONT
headers = ["Borough", "Listings", "Median price (£)", "Avg capped price (£)",
           "Superhost share", "Median occupancy (nights)",
           "Median est. revenue (£/yr)"]
for col, header in enumerate(headers, start=1):
    ws2.cell(row=3, column=col, value=header)
style_header_row(ws2, 3, len(headers))

for r, (_, rec) in enumerate(borough.iterrows(), start=4):
    ws2.cell(row=r, column=1, value=rec["neighbourhood_cleansed"])
    ws2.cell(row=r, column=2, value=int(rec["listings"])).number_format = '#,##0'
    ws2.cell(row=r, column=3, value=float(rec["median_price"])).number_format = GBP_FORMAT
    ws2.cell(row=r, column=4, value=float(rec["avg_price_capped"])).number_format = GBP_FORMAT
    ws2.cell(row=r, column=5, value=float(rec["superhost_share"])).number_format = PCT_FORMAT
    ws2.cell(row=r, column=6, value=float(rec["median_occupancy"])).number_format = '#,##0'
    ws2.cell(row=r, column=7, value=float(rec["median_revenue"])).number_format = GBP_FORMAT

last_row = 3 + len(borough)
# Colour scale on median price: green = cheap, red = expensive.
ws2.conditional_formatting.add(
    f"C4:C{last_row}",
    ColorScaleRule(start_type="min", start_color="63BE7B",
                   mid_type="percentile", mid_value=50, mid_color="FFEB84",
                   end_type="max", end_color="F8696B"),
)
ws2.freeze_panes = "A4"
ws2.auto_filter.ref = f"A3:G{last_row}"
auto_width(ws2, [28, 12, 17, 20, 16, 24, 26])

# Bar chart: median price, top 15 boroughs
chart = BarChart()
chart.type = "col"
chart.title = "Median price by borough (top 15)"
chart.y_axis.title = "GBP per night"
data = Reference(ws2, min_col=3, min_row=3, max_row=18)   # incl. header
cats = Reference(ws2, min_col=1, min_row=4, max_row=18)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.height = 9
chart.width = 20
chart.legend = None
ws2.add_chart(chart, f"A{last_row + 2}")

# ------------------------------------------------------------------
# Sheet 3: RoomType
# ------------------------------------------------------------------
room = (
    df.groupby("room_type")
    .agg(
        listings=("id", "count"),
        median_price=("price", "median"),
        avg_price_capped=("price_capped", "mean"),
        avg_accommodates=("accommodates", "mean"),
        median_occupancy=("estimated_occupancy_l365d", "median"),
    )
    .reset_index()
    .sort_values("listings", ascending=False)
)
room["share"] = room["listings"] / len(df)

ws3 = wb.create_sheet("RoomType")
ws3["A1"] = "Listings and prices by room type"
ws3["A1"].font = TITLE_FONT
headers3 = ["Room type", "Listings", "Share", "Median price (£)",
            "Avg capped price (£)", "Avg guests", "Median occupancy (nights)"]
for col, header in enumerate(headers3, start=1):
    ws3.cell(row=3, column=col, value=header)
style_header_row(ws3, 3, len(headers3))

for r, (_, rec) in enumerate(room.iterrows(), start=4):
    ws3.cell(row=r, column=1, value=rec["room_type"])
    ws3.cell(row=r, column=2, value=int(rec["listings"])).number_format = '#,##0'
    ws3.cell(row=r, column=3, value=float(rec["share"])).number_format = PCT_FORMAT
    ws3.cell(row=r, column=4, value=float(rec["median_price"])).number_format = GBP_FORMAT
    ws3.cell(row=r, column=5, value=float(rec["avg_price_capped"])).number_format = GBP_FORMAT
    ws3.cell(row=r, column=6, value=float(rec["avg_accommodates"])).number_format = '0.0'
    ws3.cell(row=r, column=7, value=float(rec["median_occupancy"])).number_format = '#,##0'

auto_width(ws3, [22, 12, 10, 17, 20, 12, 24])

chart3 = BarChart()
chart3.type = "col"
chart3.title = "Median price by room type"
chart3.y_axis.title = "GBP per night"
data3 = Reference(ws3, min_col=4, min_row=3, max_row=3 + len(room))
cats3 = Reference(ws3, min_col=1, min_row=4, max_row=3 + len(room))
chart3.add_data(data3, titles_from_data=True)
chart3.set_categories(cats3)
chart3.height = 8
chart3.width = 16
chart3.legend = None
ws3.add_chart(chart3, "A10")

# ------------------------------------------------------------------
# Sheet 4: SampleData (first 1,000 rows, with filters)
# ------------------------------------------------------------------
ws4 = wb.create_sheet("SampleData")
sample = df.head(1000)
for col, header in enumerate(sample.columns, start=1):
    ws4.cell(row=1, column=col, value=header)
style_header_row(ws4, 1, len(sample.columns))
for r, record in enumerate(sample.itertuples(index=False), start=2):
    for c, value in enumerate(record, start=1):
        # pandas NaN -> empty cell in Excel
        ws4.cell(row=r, column=c,
                 value=None if pd.isna(value) else value)
ws4.freeze_panes = "A2"
ws4.auto_filter.ref = (
    f"A1:{get_column_letter(len(sample.columns))}{len(sample) + 1}"
)
auto_width(ws4, [14] * len(sample.columns))
ws4.column_dimensions["B"].width = 40  # listing name

wb.save(EXCEL_FILE)
print(f"Saved {EXCEL_FILE}")
print(f"Sheets: {wb.sheetnames}")
