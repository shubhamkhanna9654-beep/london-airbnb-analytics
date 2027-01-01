# Learning Guide - Understand This Project Line by Line

Shubham, this project was built for you. Your job now is to make it
yours: 1-2 hours a day, file by file, until you can explain every
part in an interview without looking.

**How to study each session:**
1. Open the file in VS Code. Read it top to bottom first.
2. Run it. Check the output matches what the comments say.
3. Change one small thing (a number, a filter) and run again.
   Predict the result *before* you run it.
4. Close the file and explain it out loud in your own words,
   as if an interviewer asked. If you get stuck, that is the
   part to re-read tomorrow.

---

## Day-by-day plan (1-2 hours per day)

### Day 1 - Data cleaning: `notebooks/01_data_cleaning.py`
Concepts: reading CSV with `usecols`, duplicates, regex text
cleaning (price "$1,250.00" -> 1250), `map` for t/f -> 1/0,
median imputation, percentiles, outlier flag vs delete, capping.
Key numbers to know: 91,954 raw -> 59,905 clean; 32,049 missing
prices; 99th percentile = GBP 1,272.
Try it: change the outlier cap to the 95th percentile. How many
listings get flagged now?

### Day 2 - EDA part 1: `notebooks/02_eda.py` (charts 1-3)
Concepts: skewed distributions, log scale, median vs mean,
`groupby` + `agg`, sorting, bar charts.
Key numbers: median GBP 175 vs mean GBP 248; Westminster GBP 282,
Sutton GBP 83; entire home GBP 227 vs private room GBP 80.
Try it: make a chart of median price by `property_type`.

### Day 3 - EDA part 2: `notebooks/02_eda.py` (charts 4-6)
Concepts: `pd.cut` for bands, histograms, scatter plots with
latitude/longitude as a simple map, writing findings in Markdown.
Key numbers: rating 4.8+ -> GBP 178 vs <=4.0 -> GBP 156;
37% available 300+ days; superhost premium +15%.
Try it: filter the map to private rooms only. Does the centre
still glow?

### Day 4 - SQL part 1: `sql/01_create_table.sql` + Q1-Q7
Concepts: CREATE TABLE, data types, indexes, COUNT / AVG /
COUNT(DISTINCT), GROUP BY, HAVING vs WHERE, CASE WHEN bands,
subquery for percentages, ORDER BY + LIMIT.
Key answers: 59,905 listings, 28,981 hosts, 33 boroughs;
Westminster 13.3% of supply.
Try it: write a query for average price by bedrooms.

### Day 5 - SQL part 2: Q8-Q14 + `notebooks/04_run_sql.py`
Concepts: revenue/occupancy aggregation, host concentration,
price per guest, joining SQL results back into a report with
Python + SQLite.
Key answers: Westminster avg est. revenue GBP 23,762/yr;
hosts with 21+ listings hold 21.9% of supply.
Try it: add Q15 - which borough has the highest superhost share?

### Day 6 - Excel: `excel/london_airbnb_analysis.xlsx`
Concepts: KPI summary, pivot-style tables, conditional formatting
(colour scales), filters, freeze panes, native Excel charts,
number formats (GBP, %).
Do it by hand: rebuild the Borough sheet yourself using a real
PivotTable from the SampleData sheet (or full clean CSV).
Compare your numbers with the sheet. They must match.

### Day 7 - Model part 1: `notebooks/03_price_model.py` (setup)
Concepts: features vs target, why log(price), outlier exclusion,
train/test split, pipelines, imputation, scaling, one-hot encoding.
Key idea to say out loud: "We predict log price so errors are
percentage errors, and luxury homes don't dominate training."

### Day 8 - Model part 2: results and feature importance
Concepts: Linear Regression vs Random Forest vs Gradient Boosting,
MAE / RMSE / R2, cross-validation, feature importance.
Key numbers: HistGradientBoosting MAE GBP 55, R2 (log) 0.79,
median error about 20%; Linear Regression MAE GBP 68.
Try it: remove latitude/longitude and re-run. How much worse?

### Day 9 - Power BI: `powerbi/README.md` + `measures.dax`
Build the dashboard following the guide. Concepts: importing CSV,
data types, DAX measures (MEDIAN, CALCULATE, DIVIDE,
DISTINCTCOUNT), cards, slicers, bar/donut/scatter/map visuals,
conditional formatting.
Check your cards against the table at the end of the guide.

### Day 10 - README + interview rehearsal
Read `README.md`, `docs/findings.md`, `docs/model_results.md`.
Then answer the interview questions below out loud, timed,
2 minutes each. Record yourself on your phone if you can.

---

## Interview questions (with answers from this project)

**1. Tell me about your project.**
"I analysed 59,905 London Airbnb listings from Inside Airbnb's
September 2026 snapshot using Python, SQL, Excel and Power BI.
I cleaned the data, answered 14 business questions in SQL, built
an Excel workbook and a Power BI dashboard, and trained a price
model. Headline finding: median price is GBP 175 a night, and
location is the biggest driver - Westminster's median is 3.4x
Sutton's."

**2. What data problems did you face?**
"Three. First, 35% of raw listings had no price - I excluded them
and reported it openly instead of hiding it. Second, price was
text like '$1,250.00', so I parsed it with regex. Third, the
bathrooms column was empty but a text column said '1.5 baths',
so I extracted the number from text. Also neighbourhood group
and instant-bookable were completely empty, so I dropped them."

**3. Why median, not mean, for price?**
"Prices are right-skewed - a few GBP 10,000+ listings pull the
mean to GBP 248 while the typical listing is GBP 175. The median
describes the typical home. Where I needed an average in SQL, I
used the capped price, capped at the 99th percentile."

**4. How did you handle outliers?**
"I flagged the top 1% above GBP 1,272 instead of deleting them,
created a capped price for averages, and excluded outliers only
from model training. Deleting real luxury supply would bias the
market picture."

**5. What was your most interesting finding?**
"How professional the market is: 37% of listings are available
300+ days a year and 42% belong to hosts with 6+ listings. Also
superhosts charge 15% more but get booked about twice as many
nights - quality pays."

**6. Explain your model simply.**
"I predicted log price from room type, borough, size, reviews,
rating, superhost status, availability and coordinates. I compared
Linear Regression, Random Forest and HistGradientBoosting with a
train/test split and 5-fold cross-validation. Gradient boosting
won: MAE GBP 55, R2 0.79 on log scale, typical error about 20%.
Location and size mattered most; reviews mattered little."

**7. Why do tree models beat linear regression here?**
"Price effects aren't straight lines or independent: an extra
bedroom in Westminster adds far more than in Sutton. Trees capture
those interactions automatically."

**8. What would you do next with more time?**
"Add calendar data for seasonality, text features from listing
names, distance-to-centre features, and check whether the 35%
missing-price listings differ from the rest. Then publish the
Power BI dashboard and automate a monthly refresh."

**9. How do you know your numbers are correct?**
"Every tool reads the same clean CSV, and the SQL queries are
executed and saved to a results file, so Python, SQL, Excel and
Power BI numbers cross-check each other. The Power BI guide even
lists expected values to verify against."

**10. What are the limitations?**
"One September snapshot, so no seasonality. Occupancy and revenue
are estimates, not actual bookings. And excluding missing-price
listings could bias results if they differ systematically - I
flag that in the README rather than pretending it away."
