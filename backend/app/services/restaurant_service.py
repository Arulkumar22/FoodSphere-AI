
import pandas as pd


def compare_restaurants(
    restaurants_df: pd.DataFrame,
    restaurant_names: list[str]
):
    selected = restaurants_df[
        restaurants_df["name"].str.lower().isin(
            [name.lower() for name in restaurant_names]
        )
    ]

    columns = [
        "name",
        "cuisine",
        "demo_avg_price_inr",
        "latitude",
        "longitude"
    ]

    return selected[columns].to_dict(orient="records")
