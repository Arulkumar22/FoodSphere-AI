
import pandas as pd

def compare_restaurants(
    restaurants_df: pd.DataFrame,
    restaurant_names: list[str]
):
    selected = restaurants_df[
        restaurants_df["name"].str.lower().isin(
            [name.lower().strip() for name in restaurant_names]
        )
    ]

    columns = [
        "name",
        "cuisine",
        "demo_avg_price_inr",
        "latitude",
        "longitude"
    ]

    # Convert missing values (NaN) to None
    selected = selected[columns].astype(object).where(
        pd.notna(selected[columns]), None
    )

    return selected.to_dict(orient="records")
