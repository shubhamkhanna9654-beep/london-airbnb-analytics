# Price Model Results - London Airbnb Analytics

Training data: 59,305 listings (top 1% price outliers excluded).
Target: log(price per night). Metrics below are in GBP.

| Model | MAE (GBP) | RMSE (GBP) | R2 (log) | Median % error |
|---|---|---|---|---|
| HistGradientBoosting | 55 | 100 | 0.787 | 19.5% |
| Random Forest | 56 | 103 | 0.772 | 19.4% |
| Linear Regression | 68 | 121 | 0.679 | 24.5% |

**Best model: HistGradientBoosting.** 5-fold cross-validation on a 20,000-row sample: MAE GBP 56, R2 (log) 0.771.

## Most important features (Random Forest)

- `room_type_Entire home/apt`: 45.8%
- `bathrooms`: 12.4%
- `longitude`: 6.4%
- `latitude`: 6.0%
- `accommodates`: 5.7%

## How to explain this in an interview

- Prices are skewed, so the model learns log(price) and errors are judged in percentage terms.
- Location (borough, latitude/longitude), room type and size (accommodates, bedrooms) drive price far more than reviews.
- Tree models beat Linear Regression because price effects are not straight lines: e.g. Westminster adds more than the same extra bedroom in Sutton.
- The model cannot see photos, description quality or exact street, so a median error around the level above is expected.
