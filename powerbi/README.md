# Power BI Dashboard - Build Guide

> **Preview first:** an interactive HTML version of this dashboard
> already exists at [`../dashboard/index.html`](../dashboard/index.html)
> (Overview, Borough, Room Type & Hosts, Map, with slicer filters).
> Open it in any browser to see the finished report. This guide
> remains for building the same report yourself in Power BI Desktop
> as practice - the `.pbix` is yours to create.

The `.pbix` file must be built in **Power BI Desktop** (free, Windows).
This guide takes you from the clean CSV to a finished dashboard in
about 45-60 minutes. Follow it step by step - this is also your
Power BI practice session.

> Expected headline numbers when you finish (so you can check your work):
> **59,905 listings, median price GBP 175/night, Westminster most
> expensive borough, superhost premium about +15%.**

## Step 1 - Import the data

1. Open Power BI Desktop.
2. **Home > Get data > Text/CSV**.
3. Choose `data/listings_clean.csv` from this project folder.
4. Click **Load** (not Transform - the data is already clean).
5. In the Fields pane, check the table is named `listings_clean`.
   If Power BI named it differently, rename it to `listings_clean`
   so the DAX measures work as written.

## Step 2 - Check data types

In **Table view**, confirm:

| Column | Type |
|---|---|
| price, price_capped, latitude, longitude | Decimal number |
| id, host_id, accommodates, availability_365, number_of_reviews | Whole number |
| neighbourhood_cleansed, room_type, property_type | Text |
| host_is_superhost, is_price_outlier | Whole number |

Also set **latitude** and **longitude** data category:
select the column > **Column tools > Data category > Latitude / Longitude**.
This makes the map visual work correctly.

## Step 3 - Create the measures

Open `measures.dax` in this folder. For each measure:
**Modelling > New measure**, paste the measure, press Enter.

Create all 15 measures before building any visuals. Format:
`Median Price`, `Avg Capped Price`, `Median Est Revenue` as currency (GBP),
the `* Share` and `Superhost Premium %` measures as percentage.

## Step 4 - Page 1: Overview

Rename the first page to **Overview**. Add:

1. Four **Card** visuals across the top:
   `Total Listings`, `Median Price`, `Total Hosts`, `Superhost Share`.
2. **Bar chart**: Median Price by `room_type`.
3. **Donut chart**: Total Listings by `room_type`.
4. **Histogram** (or column chart): count of listings by price band.
   Create the band with **Modelling > New column**:
   ```dax
   Price Band =
   SWITCH (
       TRUE (),
       listings_clean[price] < 50, "Under £50",
       listings_clean[price] < 100, "£50-99",
       listings_clean[price] < 200, "£100-199",
       listings_clean[price] < 400, "£200-399",
       listings_clean[price] < 1000, "£400-999",
       "£1000+"
   )
   ```
5. Two **Slicers**: `room_type` and `neighbourhood_cleansed`.
   Test them: select "Private room" and watch the cards change.
   Median price should drop to about GBP 80.

## Step 5 - Page 2: Borough

1. **Bar chart** (horizontal): `Median Price` by
   `neighbourhood_cleansed`, sorted descending. Westminster should
   be on top at about GBP 282, Sutton at the bottom near GBP 83.
2. **Table**: Borough | Total Listings | Median Price |
   Median Occupancy | Median Est Revenue.
   Add conditional formatting (background colour scale) to Median Price:
   select the table > Format > Cell elements > Background color.
3. **Scatter chart**: x = Median Price, y = Median Occupancy,
   one dot per borough, size = Total Listings.
   Question it answers: do expensive boroughs also get booked more?

## Step 6 - Page 3: Room Type & Hosts

1. **Clustered column chart**: Median Price Superhost vs
   Median Price Regular (two measures, no category axis needed -
   or use `host_is_superhost` as the axis with Median Price).
2. **Card**: `Superhost Premium %` (expect about +15%).
3. **Bar chart**: Total Listings by host size. Create a column:
   ```dax
   Host Size =
   SWITCH (
       TRUE (),
       listings_clean[host_listings_count] = 1, "1 listing",
       listings_clean[host_listings_count] <= 5, "2-5 listings",
       listings_clean[host_listings_count] <= 20, "6-20 listings",
       "21+ listings"
   )
   ```
   Finding to verify: about 42% of listings belong to hosts with
   6+ listings - professional operators are a big part of "home sharing".
4. **Card**: `Full Time Share` (available 300+ days, expect about 37%).

## Step 7 - Page 4: Map

1. Add a **Map** visual (or Filled map).
2. Location: `neighbourhood_cleansed`. Bubble size: `Total Listings`.
   Colour saturation / tooltip: `Median Price`.
3. Central boroughs (Westminster, Kensington and Chelsea, Camden)
   should show the biggest, most expensive bubbles.
4. Optional: a second map using `latitude`/`longitude` directly
   with a sample filter, coloured by price - compare with
   `images/06_price_map.png` from the Python EDA.

## Step 8 - Finish and save

1. Apply a theme: **View > Themes** - pick a clean one, or set
   colours to navy `#1E3A5F` and teal `#0F766E` to match the charts.
2. Add a title textbox on each page, e.g.
   "London Airbnb Analytics - Inside Airbnb, Sep 2026 snapshot".
3. Save as `powerbi/london_airbnb_dashboard.pbix` in this folder.
4. Screenshot each page into `images/` for the GitHub README:
   `dashboard_overview.png`, `dashboard_borough.png`, etc.

## Check your numbers

| Check | Expected |
|---|---|
| Total Listings card | 59,905 |
| Median Price card | GBP 175 |
| Median Price, Private room slicer on | about GBP 80 |
| Top borough by Median Price | Westminster, about GBP 282 |
| Superhost Premium % | about +15% |
| Full Time Share | about 37% |

If a number differs, the usual cause is a slicer still being
selected, or a measure using `price` where it should use
`price_capped` (or the reverse). Clear all slicers first.
