
import pandas as pd
from math import radians, sin, cos, sqrt, atan2
import pandas as pd


def calculate_distance(lat1, lon1, lat2, lon2):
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



def recommend_restaurants(
    restaurant_name: str,
    restaurants_df,
    similarity_matrix,
    top_n: int = 5,
    min_similarity: float = 0.5
):
    # Find the selected restaurant
    matches = restaurants_df[
        restaurants_df["name"].str.lower() == restaurant_name.lower()
    ]

    if matches.empty:
        return []

    restaurant_index = matches.index[0]
    selected_restaurant = restaurants_df.iloc[restaurant_index]

    selected_lat = selected_restaurant["latitude"]
    selected_lon = selected_restaurant["longitude"]

    # Get selected restaurant's cuisine terms
    selected_cuisines = set(
        str(selected_restaurant["cuisine"]).lower().split()
    )

    recommendations = []

    for index, similarity in enumerate(similarity_matrix[restaurant_index]):

        # Skip the selected restaurant
        if index == restaurant_index:
            continue

        # Skip weak similarity matches
        if similarity < min_similarity:
            continue

        restaurant = restaurants_df.iloc[index]

        # Find common cuisine terms
        candidate_cuisines = set(
            str(restaurant["cuisine"]).lower().split()
        )

        common_cuisines = selected_cuisines.intersection(
            candidate_cuisines
        )

        if common_cuisines:
            reason = (
                "Both restaurants have similar cuisine: "
                + ", ".join(sorted(common_cuisines))
            )
        else:
            reason = "Recommended based on overall cuisine similarity"

        # Calculate distance
        distance = None

        if pd.notna(selected_lat) and pd.notna(selected_lon):
            if (
                pd.notna(restaurant["latitude"])
                and pd.notna(restaurant["longitude"])
            ):
                distance = calculate_distance(
                    selected_lat,
                    selected_lon,
                    restaurant["latitude"],
                    restaurant["longitude"]
                )

        recommendations.append({
            "name": restaurant["name"],
            "cuisine": restaurant["cuisine"],
            "amenity": restaurant["amenity"],
            "similarity_score": round(float(similarity), 3),
            "distance_km": distance,
            "recommendation_reason": reason
        })

    # Sort by similarity, then distance
    recommendations.sort(
        key=lambda item: (
            -item["similarity_score"],
            item["distance_km"]
            if item["distance_km"] is not None
            else float("inf")
        )
    )

    return recommendations[:top_n]
