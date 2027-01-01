"""
01_data_cleaning.py
-------------------
London Airbnb Analytics - Step 1: Data Cleaning

Goal:
    Read the raw Inside Airbnb London listings file, keep only the
    columns we need for analysis, fix data types, handle missing
    values and outliers, and save a clean CSV.

Input : data/listings.csv.gz   (raw, ~92k rows, 90 columns)
Output: data/listings_clean.csv

Run from the project root:
    python notebooks/01_data_cleaning.py
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd

# ------------------------------------------------------------------
# 1. Paths
# ------------------------------------------------------------------
# Path(__file__) is this script. .parents[1] goes one level up,
# i.e. from notebooks/ to the project root folder.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_ROOT / "data" / "listings.csv.gz"
CLEAN_FILE = PROJECT_ROOT / "data" / "listings_clean.csv"

# ------------------------------------------------------------------
# 2. Load the raw data
# ------------------------------------------------------------------
# We only load the columns we need. This makes the file load faster
# and the code easier to read. `usecols` does this filtering for us.
COLUMNS_TO_KEEP = [
    "id",
    "name",
    "host_id",
    "host_is_superhost",
    "host_listings_count",
    "neighbourhood_cleansed",       # the borough, e.g. Westminster
    # Note: neighbourhood_group_cleansed and instant_bookable are
    # completely empty in this snapshot, so we do not keep them.
    "latitude",
    "longitude",
    "property_type",
    "room_type",                    # Entire home/apt, Private room...
    "accommodates",                 # how many guests can stay
    "bedrooms",
    "beds",
    "bathrooms_text",               # e.g. "1.5 baths" (bathrooms is empty)
    "price",                        # text like "$120.00" in raw data
    "minimum_nights",
    "availability_365",             # days available in next 365 days
    "number_of_reviews",
    "reviews_per_month",
    "review_scores_rating",         # 0 to 5 stars
    "estimated_occupancy_l365d",    # estimated nights booked last year
    "estimated_revenue_l365d",      # estimated revenue last year (GBP)
]

print(f"Loading raw file: {RAW_FILE.name} ...")
df = pd.read_csv(RAW_FILE, usecols=COLUMNS_TO_KEEP, low_memory=False)
print(f"Raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns")

# ------------------------------------------------------------------
# 3. Remove duplicate listings
# ------------------------------------------------------------------
# The same listing id should appear only once. If it appears twice,
# keep the first copy.
duplicates = df.duplicated(subset="id").sum()
print(f"Duplicate listing ids found: {duplicates}")
df = df.drop_duplicates(subset="id", keep="first")

# ------------------------------------------------------------------
# 4. Clean the price column
# ------------------------------------------------------------------
# Raw price looks like "$120.00" or "$1,250.00" (text, not a number).
# We remove "$" and "," and then convert the text to a float.
def parse_price(value):
    """Convert a price string like '$1,250.00' to the number 1250.0."""
    if pd.isna(value):
        return np.nan
    cleaned = re.sub(r"[^0-9.]", "", str(value))  # keep digits and dot
    return float(cleaned) if cleaned else np.nan

df["price"] = df["price"].apply(parse_price)

# Some listings have no price or a price of 0. They cannot be used
# for price analysis, so we drop them and report how many.
missing_price = df["price"].isna().sum()
zero_price = (df["price"] == 0).sum()
print(f"Listings with missing price: {missing_price:,}")
print(f"Listings with price = 0    : {zero_price:,}")
df = df[df["price"] > 0].copy()

# ------------------------------------------------------------------
# 5. Convert true/false text columns to 1/0 numbers
# ------------------------------------------------------------------
# In the raw data these columns contain the letters 't' and 'f'.
# Numbers (1 = yes, 0 = no) are easier for SQL, Excel and models.
df["host_is_superhost"] = df["host_is_superhost"].map({"t": 1, "f": 0})

# Bathrooms: the numeric column is empty in this snapshot, but the
# text column says things like "1 bath", "1.5 shared baths" or
# "Shared half-bath". We extract the number from the text.
def parse_bathrooms(value):
    """Convert '1.5 baths' -> 1.5, 'Shared half-bath' -> 0.5."""
    if pd.isna(value):
        return np.nan
    text = str(value).lower()
    if "half" in text:
        return 0.5
    match = re.search(r"([0-9.]+)", text)
    return float(match.group(1)) if match else np.nan

df["bathrooms"] = df["bathrooms_text"].apply(parse_bathrooms)
df = df.drop(columns=["bathrooms_text"])

# ------------------------------------------------------------------
# 6. Fix numeric columns and handle missing values
# ------------------------------------------------------------------
numeric_cols = [
    "accommodates", "bedrooms", "beds", "bathrooms",
    "minimum_nights", "availability_365", "number_of_reviews",
    "reviews_per_month", "review_scores_rating",
    "host_listings_count",
    "estimated_occupancy_l365d", "estimated_revenue_l365d",
]
for col in numeric_cols:
    # errors="coerce" turns anything that is not a number into NaN
    df[col] = pd.to_numeric(df[col], errors="coerce")

# For bedrooms / beds / bathrooms, a missing value usually means
# "not filled in by the host". We fill with the median (middle value)
# because the median is not pulled by very large homes.
for col in ["bedrooms", "beds", "bathrooms"]:
    median_value = df[col].median()
    df[col] = df[col].fillna(median_value)
    print(f"Filled missing {col} with median = {median_value}")

# reviews_per_month is missing when a listing has no reviews yet.
# The correct value there is 0, not the median.
df["reviews_per_month"] = df["reviews_per_month"].fillna(0)

# review_scores_rating is missing when there are no reviews.
# We keep it missing (NaN) here, because inventing a rating would
# be wrong. The model script will handle it later.

# ------------------------------------------------------------------
# 7. Outliers: flag very expensive listings, do not delete them
# ------------------------------------------------------------------
# A few listings cost thousands of pounds per night (luxury homes,
# or typing mistakes by hosts). Deleting them would hide real
# luxury supply, so we keep them but add a flag column.
# "99th percentile" means: 99% of listings are cheaper than this.
price_p99 = df["price"].quantile(0.99)
df["is_price_outlier"] = (df["price"] > price_p99).astype(int)
print(f"99th percentile price: GBP {price_p99:,.0f}")
print(f"Listings flagged as price outliers: {df['is_price_outlier'].sum():,}")

# For charts and averages we also create a capped price.
# Capping (winsorising) replaces extreme values with the cap value,
# so one GBP 10,000 listing cannot distort the average.
df["price_capped"] = df["price"].clip(upper=price_p99)

# ------------------------------------------------------------------
# 8. Final column order and save
# ------------------------------------------------------------------
final_columns = [
    "id", "name", "host_id",
    "neighbourhood_cleansed",
    "latitude", "longitude",
    "room_type", "property_type",
    "accommodates", "bedrooms", "beds", "bathrooms",
    "price", "price_capped", "is_price_outlier",
    "minimum_nights", "availability_365",
    "number_of_reviews", "reviews_per_month", "review_scores_rating",
    "host_is_superhost", "host_listings_count",
    "estimated_occupancy_l365d", "estimated_revenue_l365d",
]
df = df[final_columns].reset_index(drop=True)

df.to_csv(CLEAN_FILE, index=False)
print(f"\nSaved clean file: {CLEAN_FILE}")
print(f"Clean shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
print("\nPrice summary (GBP per night):")
print(df["price"].describe().round(2))
print("\nMissing values per column (only columns with missing):")
missing = df.isna().sum()
print(missing[missing > 0])
