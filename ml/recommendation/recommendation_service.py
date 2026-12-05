
import pandas as pd


def recommend_restaurants(
    restaurants_df: pd.DataFrame,
    preferred_cuisine: str,
    max_budget: int,
    top_n: int = 5
):
    results = restaurants_df.copy()

    # Filter by preferred cuisine
    if preferred_cuisine:
        results = results[
            results["cuisine"].str.contains(
                preferred_cuisine,
                case=False,
                na=False
            )
        ]

    # Filter by budget
    results = results[
        results["demo_avg_price_inr"] <= max_budget
    ]

    # Return top recommendations
    return results.head(top_n)[
        ["name", "cuisine", "demo_avg_price_inr"]
    ].to_dict(orient="records")
