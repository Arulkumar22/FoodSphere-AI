
import pandas as pd


from math import radians, sin, cos, sqrt, atan2

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate approximate distance between two coordinates in kilometres."""

    earth_radius = 6371

    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return round(earth_radius * c, 2)


def compare_restaurants(
    restaurants_df: pd.DataFrame,
    restaurant_names: list[str]
):
    selected = restaurants_df[
        restaurants_df["name"].str.lower().isin(
            [name.lower().strip() for name in restaurant_names]
        )
    ].copy()

    columns = [
        "name",
        "cuisine",
        "latitude",
        "longitude"
    ]

    selected = selected[columns].astype(object).where(
        pd.notna(selected[columns]), None
    )

    results = selected.to_dict(orient="records")

    if len(results) >= 2:
        first = results[0]
        second = results[1]

        if all(
            value is not None
            for value in [
                first["latitude"],
                first["longitude"],
                second["latitude"],
                second["longitude"]
            ]
        ):
            distance = calculate_distance(
                first["latitude"],
                first["longitude"],
                second["latitude"],
                second["longitude"]
            )

            first["distance_from_next_km"] = distance
            second["distance_from_next_km"] = distance

    return results


def recommend_restaurants(
    restaurants_df: pd.DataFrame,
    cuisine: str = "",
    max_price: int | None = None
):
    results = restaurants_df.copy()

    # Filter by cuisine
    if cuisine:
        search_term = cuisine.lower().replace("_", " ").replace("-", " ")

        normalized_cuisine = (
            results["cuisine"]
            .fillna("")
            .str.lower()
            .str.replace(r"[_\-;/]", " ", regex=True)
        )

        results = results[
            normalized_cuisine.str.contains(search_term, na=False)
        ]

    # Filter by maximum average cost, if available
    if max_price is not None and "price" in results.columns:
        results = results[results["price"] <= max_price]

    return results.head(10).to_dict(orient="records")
