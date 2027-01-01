-- ============================================================
-- 02_business_questions.sql
-- London Airbnb Analytics - 14 business questions answered in SQL
--
-- Each query is separated by a line starting with "-- Q".
-- A Python runner (notebooks/04_run_sql.py) executes them in
-- SQLite and saves the results to docs/sql_results.md.
--
-- Note on MEDIAN: standard SQL has no MEDIAN function, and SQLite
-- does not either. Where a median matters most (borough prices),
-- the EDA/Excel work reports it. In SQL below we use AVG of the
-- capped price, which is close to a typical price and is not
-- distorted by a few luxury listings.
-- ============================================================

-- Q1. How big is the London market in this snapshot?
SELECT
    COUNT(*)                         AS total_listings,
    COUNT(DISTINCT host_id)          AS total_hosts,
    COUNT(DISTINCT neighbourhood_cleansed) AS boroughs,
    ROUND(AVG(price_capped), 0)      AS avg_price_gbp,
    MIN(price)                       AS cheapest_gbp,
    MAX(price)                       AS most_expensive_gbp
FROM listings;

-- Q2. Which boroughs have the most listings? (supply)
SELECT
    neighbourhood_cleansed AS borough,
    COUNT(*)               AS listings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM listings), 1) AS pct_of_london
FROM listings
GROUP BY neighbourhood_cleansed
ORDER BY listings DESC
LIMIT 10;

-- Q3. Which boroughs are most expensive? (avg capped price)
SELECT
    neighbourhood_cleansed AS borough,
    COUNT(*)               AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp
FROM listings
GROUP BY neighbourhood_cleansed
HAVING COUNT(*) >= 100
ORDER BY avg_price_gbp DESC
LIMIT 10;

-- Q4. Which boroughs are cheapest?
SELECT
    neighbourhood_cleansed AS borough,
    COUNT(*)               AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp
FROM listings
GROUP BY neighbourhood_cleansed
HAVING COUNT(*) >= 100
ORDER BY avg_price_gbp ASC
LIMIT 10;

-- Q5. How do room types compare on supply and price?
SELECT
    room_type,
    COUNT(*)                    AS listings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM listings), 1) AS pct_of_london,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp,
    ROUND(AVG(accommodates), 1) AS avg_guests
FROM listings
GROUP BY room_type
ORDER BY listings DESC;

-- Q6. Do superhosts charge more? (superhost premium)
SELECT
    CASE WHEN host_is_superhost = 1 THEN 'Superhost' ELSE 'Regular host' END AS host_type,
    COUNT(*)                    AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp,
    ROUND(AVG(review_scores_rating), 2) AS avg_rating,
    ROUND(AVG(estimated_occupancy_l365d), 0) AS avg_occupied_nights
FROM listings
GROUP BY host_is_superhost;

-- Q7. Price bands: how is supply spread across price levels?
SELECT
    CASE
        WHEN price < 50   THEN 'Under GBP 50'
        WHEN price < 100  THEN 'GBP 50-99'
        WHEN price < 200  THEN 'GBP 100-199'
        WHEN price < 400  THEN 'GBP 200-399'
        WHEN price < 1000 THEN 'GBP 400-999'
        ELSE 'GBP 1000+'
    END AS price_band,
    COUNT(*) AS listings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM listings), 1) AS pct_of_london
FROM listings
GROUP BY price_band
ORDER BY MIN(price);

-- Q8. Which boroughs earn hosts the most? (estimated revenue)
SELECT
    neighbourhood_cleansed AS borough,
    COUNT(*)               AS listings,
    ROUND(AVG(estimated_revenue_l365d), 0) AS avg_est_revenue_gbp,
    ROUND(AVG(estimated_occupancy_l365d), 0) AS avg_occupied_nights
FROM listings
GROUP BY neighbourhood_cleansed
HAVING COUNT(*) >= 100
ORDER BY avg_est_revenue_gbp DESC
LIMIT 10;

-- Q9. Host concentration: how many hosts run many listings?
-- (A sign of professional / commercial operators.)
SELECT
    CASE
        WHEN host_listings_count = 1 THEN '1 listing'
        WHEN host_listings_count <= 5 THEN '2-5 listings'
        WHEN host_listings_count <= 20 THEN '6-20 listings'
        ELSE '21+ listings'
    END AS host_size,
    COUNT(*) AS listings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM listings), 1) AS pct_of_london
FROM listings
GROUP BY host_size
ORDER BY MIN(host_listings_count);

-- Q10. Do bigger homes charge more per guest, or less?
SELECT
    accommodates AS guests,
    COUNT(*)     AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp,
    ROUND(AVG(price_capped) / accommodates, 0) AS avg_price_per_guest_gbp
FROM listings
WHERE accommodates BETWEEN 1 AND 10
GROUP BY accommodates
ORDER BY accommodates;

-- Q11. Availability: full-time rentals vs occasional hosts
SELECT
    CASE
        WHEN availability_365 >= 300 THEN '300+ days (full-time)'
        WHEN availability_365 >= 90  THEN '90-299 days'
        WHEN availability_365 >= 1   THEN '1-89 days (occasional)'
        ELSE '0 days'
    END AS availability_band,
    COUNT(*) AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp
FROM listings
GROUP BY availability_band
ORDER BY MIN(availability_365) DESC;

-- Q12. Do better ratings come with higher prices?
SELECT
    CASE
        WHEN review_scores_rating IS NULL THEN 'No reviews yet'
        WHEN review_scores_rating < 4.5 THEN 'Under 4.5 stars'
        WHEN review_scores_rating < 4.8 THEN '4.5-4.79 stars'
        ELSE '4.8-5.0 stars'
    END AS rating_band,
    COUNT(*) AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp,
    ROUND(AVG(number_of_reviews), 0) AS avg_reviews
FROM listings
GROUP BY rating_band
ORDER BY MIN(COALESCE(review_scores_rating, 0));

-- Q13. Minimum stay: holiday lets vs long-term rentals
SELECT
    CASE
        WHEN minimum_nights <= 2  THEN '1-2 nights'
        WHEN minimum_nights <= 7  THEN '3-7 nights'
        WHEN minimum_nights <= 29 THEN '8-29 nights'
        ELSE '30+ nights (long-term)'
    END AS minimum_stay,
    COUNT(*) AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp
FROM listings
WHERE minimum_nights IS NOT NULL
GROUP BY minimum_stay
ORDER BY MIN(minimum_nights);

-- Q14. Top property types by supply
SELECT
    property_type,
    COUNT(*) AS listings,
    ROUND(AVG(price_capped), 0) AS avg_price_gbp
FROM listings
GROUP BY property_type
ORDER BY listings DESC
LIMIT 10;
