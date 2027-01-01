"""
02_eda.py
---------
London Airbnb Analytics - Step 2: Exploratory Data Analysis (EDA)

Goal:
    Understand the clean data with summary tables and charts.
    Charts are saved in images/, key numbers in docs/findings.md.

Input : data/listings_clean.csv
Output: images/*.png, docs/findings.md

Run from the project root:
    python notebooks/02_eda.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to files, do not open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = PROJECT_ROOT / "data" / "listings_clean.csv"
IMAGES_DIR = PROJECT_ROOT / "images"
DOCS_DIR = PROJECT_ROOT / "docs"
IMAGES_DIR.mkdir(exist_ok=True)
DOCS_DIR.mkdir(exist_ok=True)

# A calm, professional colour palette used in every chart
TEAL = "#0F766E"
NAVY = "#1E3A5F"
CORAL = "#E76F51"
GREY = "#6B7280"

plt.rcParams.update({
    "figure.figsize": (10, 6),
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "axes.edgecolor": GREY,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

df = pd.read_csv(CLEAN_FILE)
print(f"Loaded {len(df):,} listings")

# For most charts we exclude the top 1% price outliers, otherwise
# a few GBP 10,000+ listings squash the whole chart.
core = df[df["is_price_outlier"] == 0].copy()

findings = []  # lines we will write to docs/findings.md


def save_chart(filename):
    """Save the current chart and close it."""
    path = IMAGES_DIR / filename
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Saved {path.name}")


# ------------------------------------------------------------------
# 1. Price distribution (log scale)
# ------------------------------------------------------------------
# Prices are right-skewed: most homes are GBP 50-300, a few are
# GBP 5,000+. A log scale spreads the cheap end so we can see it.
plt.figure()
plt.hist(np.log10(core["price"]), bins=50, color=TEAL, edgecolor="white")
median_price = df["price"].median()
plt.axvline(np.log10(median_price), color=CORAL, linestyle="--",
            label=f"Median = GBP {median_price:,.0f}")
plt.xlabel("Price per night (log10 scale: 2 = GBP 100, 3 = GBP 1,000)")
plt.ylabel("Number of listings")
plt.title("London Airbnb price distribution")
plt.legend()
save_chart("01_price_distribution.png")

# ------------------------------------------------------------------
# 2. Median price by borough (neighbourhood)
# ------------------------------------------------------------------
borough = (
    df.groupby("neighbourhood_cleansed")
    .agg(listings=("id", "count"), median_price=("price", "median"))
    .query("listings >= 100")          # ignore tiny boroughs
    .sort_values("median_price", ascending=True)
)
plt.figure(figsize=(10, 9))
plt.barh(borough.index, borough["median_price"], color=NAVY)
plt.xlabel("Median price per night (GBP)")
plt.title("Median Airbnb price by London borough")
save_chart("02_median_price_by_borough.png")

top_borough = borough.index[-1]
bottom_borough = borough.index[0]
findings.append(
    f"- Most expensive borough (median): **{top_borough}** "
    f"at GBP {borough['median_price'].iloc[-1]:,.0f}/night. "
    f"Cheapest: **{bottom_borough}** "
    f"at GBP {borough['median_price'].iloc[0]:,.0f}/night."
)
biggest_borough = borough["listings"].idxmax()
findings.append(
    f"- Borough with most listings: **{biggest_borough}** "
    f"({borough['listings'].max():,} listings)."
)

# ------------------------------------------------------------------
# 3. Median price and count by room type
# ------------------------------------------------------------------
room = (
    df.groupby("room_type")
    .agg(listings=("id", "count"), median_price=("price", "median"))
    .sort_values("median_price", ascending=False)
)
fig, ax1 = plt.subplots()
bars = ax1.bar(room.index, room["median_price"], color=TEAL)
ax1.set_ylabel("Median price (GBP)")
ax1.set_title("Median price by room type (bars) and listings (labels)")
for bar, count in zip(bars, room["listings"]):
    ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
             f"{count:,} listings", ha="center", fontsize=10)
plt.xticks(rotation=15, ha="right")
save_chart("03_price_by_room_type.png")

for room_type, row in room.iterrows():
    findings.append(
        f"- {room_type}: {row['listings']:,} listings "
        f"({row['listings'] / len(df):.1%}), "
        f"median GBP {row['median_price']:,.0f}/night."
    )

# ------------------------------------------------------------------
# 4. Price vs reviews and rating
# ------------------------------------------------------------------
# Do better-rated homes charge more? We group ratings into bands
# and compare median prices. Only listings with reviews have ratings.
rated = core.dropna(subset=["review_scores_rating"]).copy()
rated["rating_band"] = pd.cut(
    rated["review_scores_rating"],
    bins=[0, 4.0, 4.5, 4.8, 5.01],
    labels=["<=4.0", "4.0-4.5", "4.5-4.8", "4.8-5.0"],
)
rating_price = rated.groupby("rating_band", observed=True)["price"].median()
plt.figure()
plt.bar(rating_price.index.astype(str), rating_price.values, color=CORAL)
plt.xlabel("Review rating band (stars)")
plt.ylabel("Median price (GBP)")
plt.title("Median price by review rating")
save_chart("04_price_by_rating.png")
findings.append(
    f"- Median price by rating band: "
    + ", ".join(f"{k} stars = GBP {v:,.0f}" for k, v in rating_price.items())
    + "."
)
findings.append(
    f"- Listings with no reviews yet: {(df['number_of_reviews'] == 0).mean():.1%} "
    f"of all listings."
)

# ------------------------------------------------------------------
# 5. Availability
# ------------------------------------------------------------------
plt.figure()
plt.hist(df["availability_365"], bins=36, color=NAVY, edgecolor="white")
plt.xlabel("Days available in the next 365 days")
plt.ylabel("Number of listings")
plt.title("How available are London listings?")
save_chart("05_availability.png")
findings.append(
    f"- Median availability: {df['availability_365'].median():.0f} days/year. "
    f"{(df['availability_365'] >= 300).mean():.1%} of listings are available "
    f"300+ days (likely full-time rentals), while "
    f"{(df['availability_365'] <= 30).mean():.1%} are available 30 days or less."
)

# ------------------------------------------------------------------
# 6. Map: latitude/longitude coloured by price
# ------------------------------------------------------------------
# No map library needed: longitude is x, latitude is y.
# Colour shows log price, so central London should glow expensive.
sample = core.sample(n=min(20000, len(core)), random_state=42)
plt.figure(figsize=(11, 8))
scatter = plt.scatter(
    sample["longitude"], sample["latitude"],
    c=np.log10(sample["price"]), cmap="viridis",
    s=4, alpha=0.5,
)
plt.colorbar(scatter, label="log10(price): 2 = GBP 100, 3 = GBP 1,000")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("London Airbnb listings coloured by price")
save_chart("06_price_map.png")

# ------------------------------------------------------------------
# 7. Superhost premium and occupancy (numbers for findings)
# ------------------------------------------------------------------
superhost = df.groupby("host_is_superhost")["price"].median()
if len(superhost) == 2 and superhost[0] > 0:
    premium = (superhost[1] / superhost[0] - 1) * 100
    findings.append(
        f"- Superhosts: {df['host_is_superhost'].mean():.1%} of listings. "
        f"Median price GBP {superhost[1]:,.0f} vs GBP {superhost[0]:,.0f} "
        f"for non-superhosts ({premium:+.1f}% premium)."
    )

findings.append(
    f"- Median estimated occupancy: "
    f"{df['estimated_occupancy_l365d'].median():.0f} nights/year; "
    f"median estimated revenue: "
    f"GBP {df['estimated_revenue_l365d'].median():,.0f}/year."
)
findings.append(
    f"- Median minimum stay: {df['minimum_nights'].median():.0f} nights. "
    f"{(df['minimum_nights'] >= 30).mean():.1%} of listings require 30+ nights "
    f"(long-term rentals, not holiday stays)."
)

# ------------------------------------------------------------------
# 8. Write findings.md
# ------------------------------------------------------------------
header = f"""# Key Findings - London Airbnb Analytics

Data: Inside Airbnb London snapshot, 17 September 2026.
Clean dataset: **{len(df):,} listings** with a valid price
(from 91,954 raw listings; 32,049 had no price in the snapshot).

## Headline numbers
- Median price: **GBP {median_price:,.0f} per night**; mean GBP {df['price'].mean():,.0f}
  (mean is higher because luxury listings pull it up).
- Price range (middle 50%): GBP {df['price'].quantile(0.25):,.0f} to
  GBP {df['price'].quantile(0.75):,.0f}.
- Top 1% of listings cost more than GBP {df['price'].quantile(0.99):,.0f}/night.

## Findings
"""
(DOCS_DIR / "findings.md").write_text(
    header + "\n".join(findings) + "\n", encoding="utf-8"
)
print("\nWrote docs/findings.md")
print("\n".join(findings))
