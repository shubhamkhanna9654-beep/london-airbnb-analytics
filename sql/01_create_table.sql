-- ============================================================
-- 01_create_table.sql
-- London Airbnb Analytics - table definition
--
-- This creates the `listings` table that holds the clean data
-- from data/listings_clean.csv.
--
-- Works in SQLite (used to verify this project) and, with tiny
-- type changes, in MySQL / PostgreSQL / SQL Server.
-- ============================================================

DROP TABLE IF EXISTS listings;

CREATE TABLE listings (
    id                          INTEGER PRIMARY KEY,
    name                        TEXT,
    host_id                     INTEGER,
    neighbourhood_cleansed      TEXT,     -- London borough
    latitude                    REAL,
    longitude                   REAL,
    room_type                   TEXT,     -- Entire home/apt, Private room...
    property_type               TEXT,
    accommodates                INTEGER,  -- guests the home can sleep
    bedrooms                    REAL,
    beds                        REAL,
    bathrooms                   REAL,
    price                       REAL,     -- GBP per night
    price_capped                REAL,     -- price capped at 99th percentile
    is_price_outlier            INTEGER,  -- 1 = top 1% most expensive
    minimum_nights              REAL,
    availability_365            INTEGER,  -- days available next year
    number_of_reviews           INTEGER,
    reviews_per_month           REAL,
    review_scores_rating        REAL,     -- 0 to 5 stars, NULL if no reviews
    host_is_superhost           INTEGER,  -- 1 = superhost, 0 = not
    host_listings_count         INTEGER,
    estimated_occupancy_l365d   INTEGER,  -- est. nights booked last year
    estimated_revenue_l365d     REAL      -- est. revenue last year (GBP)
);

-- Indexes make filtering/grouping by borough and room type faster.
CREATE INDEX idx_listings_borough   ON listings (neighbourhood_cleansed);
CREATE INDEX idx_listings_room_type ON listings (room_type);
CREATE INDEX idx_listings_host      ON listings (host_id);
