"""
03_price_model.py
-----------------
London Airbnb Analytics - Step 3: Price Prediction Model

Goal:
    Predict the nightly price (GBP) of a London Airbnb listing
    from its features: room type, borough, size, reviews,
    rating, superhost status, availability and location.

    We compare three models:
      1. Linear Regression  (simple, easy to explain)
      2. Random Forest      (many decision trees, averaged)
      3. HistGradientBoosting (trees that learn from mistakes)

Input : data/listings_clean.csv
Output: docs/model_results.md, images/07_feature_importance.png

Run from the project root:
    python notebooks/03_price_model.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = PROJECT_ROOT / "data" / "listings_clean.csv"
IMAGES_DIR = PROJECT_ROOT / "images"
DOCS_DIR = PROJECT_ROOT / "docs"

TEAL = "#0F766E"
NAVY = "#1E3A5F"

df = pd.read_csv(CLEAN_FILE)
print(f"Loaded {len(df):,} listings")

# ------------------------------------------------------------------
# 1. Choose features (X) and target (y)
# ------------------------------------------------------------------
# We predict log(price), not price itself. Why?
# Prices are skewed: GBP 50 to GBP 75,000. On a log scale, the
# model cares about percentage error ("20% too high") instead of
# absolute error, so luxury homes do not dominate training.
# We convert predictions back to GBP with exp() when reporting.
#
# We also drop the top 1% price outliers from training: they are
# mostly luxury homes or host typing errors, and they would pull
# the model away from normal listings.
model_df = df[df["is_price_outlier"] == 0].copy()

numeric_features = [
    "accommodates", "bedrooms", "beds", "bathrooms",
    "minimum_nights", "availability_365",
    "number_of_reviews", "reviews_per_month", "review_scores_rating",
    "host_is_superhost", "host_listings_count",
    "latitude", "longitude",
]
categorical_features = ["room_type", "neighbourhood_cleansed"]

X = model_df[numeric_features + categorical_features]
y = np.log(model_df["price"])  # log price = what the model learns

# ------------------------------------------------------------------
# 2. Train / test split
# ------------------------------------------------------------------
# 80% of listings teach the model, 20% are held back as an exam
# the model has never seen. random_state=42 makes the split the
# same every run, so results are reproducible.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"Train: {len(X_train):,} rows | Test: {len(X_test):,} rows")

# ------------------------------------------------------------------
# 3. Preprocessing pipeline
# ------------------------------------------------------------------
# Numeric: fill missing with median, then scale to a common range
#          (scaling matters for Linear Regression).
# Category: one-hot encode - "Private room" becomes its own 0/1
#          column. handle_unknown="ignore" means a new borough in
#          test data will not crash the model.
preprocessor = ColumnTransformer([
    ("num", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]), numeric_features),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
])

# ------------------------------------------------------------------
# 4. Define the three models
# ------------------------------------------------------------------
models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(
        n_estimators=200,      # 200 trees
        max_depth=18,          # limit depth to avoid memorising
        n_jobs=-1,             # use all CPU cores
        random_state=42,
    ),
    "HistGradientBoosting": HistGradientBoostingRegressor(
        max_iter=400,
        learning_rate=0.06,
        max_depth=None,
        random_state=42,
    ),
}

# ------------------------------------------------------------------
# 5. Train, predict, and score each model
# ------------------------------------------------------------------
# Metrics (all computed in GBP, after converting back from log):
#   MAE  = average absolute error. "Typically off by GBP X."
#   RMSE = like MAE but punishes big mistakes more.
#   R2   = share of price variation explained (1.0 = perfect).
results = []
trained = {}

for name, model in models.items():
    pipeline = Pipeline([("prep", preprocessor), ("model", model)])
    pipeline.fit(X_train, y_train)

    pred_log = pipeline.predict(X_test)
    pred_gbp = np.exp(pred_log)          # back to pounds
    true_gbp = np.exp(y_test)

    mae = mean_absolute_error(true_gbp, pred_gbp)
    rmse = np.sqrt(mean_squared_error(true_gbp, pred_gbp))
    r2 = r2_score(y_test, pred_log)      # R2 on log scale
    # Median percentage error is easy to explain in interviews:
    median_pct_error = np.median(np.abs(pred_gbp - true_gbp) / true_gbp) * 100

    results.append({
        "model": name, "MAE_GBP": mae, "RMSE_GBP": rmse,
        "R2_log": r2, "median_pct_error": median_pct_error,
    })
    trained[name] = pipeline
    print(f"{name}: MAE=GBP {mae:,.0f}  RMSE=GBP {rmse:,.0f}  "
          f"R2(log)={r2:.3f}  median error={median_pct_error:.1f}%")

results_df = pd.DataFrame(results).sort_values("MAE_GBP")
best_name = results_df.iloc[0]["model"]
print(f"\nBest model by MAE: {best_name}")

# ------------------------------------------------------------------
# 6. Cross-validation check for the best model type
# ------------------------------------------------------------------
# One train/test split can be lucky or unlucky. 5-fold CV splits
# the data 5 ways and averages, giving a more honest score.
# We use a sample of 20k rows to keep this fast.
sample_idx = model_df.sample(n=20000, random_state=42).index
X_sample = X.loc[sample_idx]
y_sample = y.loc[sample_idx]
best_pipeline = Pipeline([
    ("prep", preprocessor),
    ("model", models[best_name].__class__(**models[best_name].get_params())),
])
cv_pred_log = cross_val_predict(best_pipeline, X_sample, y_sample, cv=5)
cv_mae = mean_absolute_error(np.exp(y_sample), np.exp(cv_pred_log))
cv_r2 = r2_score(y_sample, cv_pred_log)
print(f"5-fold CV ({best_name}, 20k sample): "
      f"MAE=GBP {cv_mae:,.0f}  R2(log)={cv_r2:.3f}")

# ------------------------------------------------------------------
# 7. Feature importance chart (from Random Forest)
# ------------------------------------------------------------------
# Random Forest can tell us which features it relied on most.
# This is the chart to show in an interview: "location and size
# drive price more than reviews."
rf_pipeline = trained["Random Forest"]
feature_names = rf_pipeline.named_steps["prep"].get_feature_names_out()
importances = rf_pipeline.named_steps["model"].feature_importances_

importance_df = (
    pd.DataFrame({"feature": feature_names, "importance": importances})
    .sort_values("importance", ascending=True)
    .tail(15)
)
# Clean names: "num__accommodates" -> "accommodates"
importance_df["feature"] = (
    importance_df["feature"].str.replace(r"^(num|cat)__", "", regex=True)
)

plt.figure(figsize=(10, 7))
plt.barh(importance_df["feature"], importance_df["importance"], color=TEAL)
plt.xlabel("Importance (share of model decisions)")
plt.title("What drives Airbnb price in London? (Random Forest)")
plt.tight_layout()
plt.savefig(IMAGES_DIR / "07_feature_importance.png", dpi=150)
plt.close()
print("Saved images/07_feature_importance.png")

top_features = importance_df.sort_values("importance", ascending=False).head(5)

# ------------------------------------------------------------------
# 8. Write docs/model_results.md
# ------------------------------------------------------------------
lines = [
    "# Price Model Results - London Airbnb Analytics",
    "",
    f"Training data: {len(model_df):,} listings "
    f"(top 1% price outliers excluded).",
    "Target: log(price per night). Metrics below are in GBP.",
    "",
    "| Model | MAE (GBP) | RMSE (GBP) | R2 (log) | Median % error |",
    "|---|---|---|---|---|",
]
for _, row in results_df.iterrows():
    lines.append(
        f"| {row['model']} | {row['MAE_GBP']:,.0f} | {row['RMSE_GBP']:,.0f} "
        f"| {row['R2_log']:.3f} | {row['median_pct_error']:.1f}% |"
    )
lines += [
    "",
    f"**Best model: {best_name}.** "
    f"5-fold cross-validation on a 20,000-row sample: "
    f"MAE GBP {cv_mae:,.0f}, R2 (log) {cv_r2:.3f}.",
    "",
    "## Most important features (Random Forest)",
    "",
]
for _, row in top_features.iterrows():
    lines.append(f"- `{row['feature']}`: {row['importance']:.1%}")
lines += [
    "",
    "## How to explain this in an interview",
    "",
    "- Prices are skewed, so the model learns log(price) and errors "
    "are judged in percentage terms.",
    "- Location (borough, latitude/longitude), room type and size "
    "(accommodates, bedrooms) drive price far more than reviews.",
    "- Tree models beat Linear Regression because price effects are "
    "not straight lines: e.g. Westminster adds more than the same "
    "extra bedroom in Sutton.",
    "- The model cannot see photos, description quality or exact "
    "street, so a median error around the level above is expected.",
    "",
]
(DOCS_DIR / "model_results.md").write_text("\n".join(lines), encoding="utf-8")
print("Saved docs/model_results.md")
