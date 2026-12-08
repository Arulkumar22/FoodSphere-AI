
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from math import radians, sin, cos, sqrt, atan2

def train_recommendation_model(restaurants_df: pd.DataFrame):
    # Work with a copy of the restaurant data
    df = restaurants_df.copy()
    df = df.reset_index(drop=True)

    # Replace missing values
    df["cuisine"] = df["cuisine"].fillna("")
    df["amenity"] = df["amenity"].fillna("")

    # Normalize cuisine separators
    df["cuisine"] = (
        df["cuisine"]
        .astype(str)
        .str.lower()
        .str.replace(r"[_\-;/]", " ", regex=True)
    )

    # Normalize amenity values
    df["amenity"] = (
        df["amenity"]
        .astype(str)
        .str.lower()
    )

    # Combine restaurant features
    df["features"] = df["cuisine"]

    # Convert text features into numerical vectors
    vectorizer = TfidfVectorizer()
    feature_vectors = vectorizer.fit_transform(df["features"])

    # Calculate similarity between restaurants
    similarity_matrix = cosine_similarity(feature_vectors)

    return df, similarity_matrix




def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance between two coordinates."""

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
    top_n: int = 5
):
    # Find the selected restaurant
    matches = restaurants_df[
        restaurants_df["name"].str.lower() == restaurant_name.lower()
    ]

    if matches.empty:
        return []

    # Get the selected restaurant's index and coordinates
    restaurant_index = matches.index[0]
    selected_restaurant = restaurants_df.iloc[restaurant_index]

    selected_lat = selected_restaurant["latitude"]
    selected_lon = selected_restaurant["longitude"]

    recommendations = []

    # Check every other restaurant
    for index, similarity in enumerate(similarity_matrix[restaurant_index]):

        # Skip the selected restaurant itself
        if index == restaurant_index:
            continue

        restaurant = restaurants_df.iloc[index]

        # Calculate distance when coordinates are available
        distance = None

        if pd.notna(selected_lat) and pd.notna(selected_lon):
            if pd.notna(restaurant["latitude"]) and pd.notna(restaurant["longitude"]):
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
            "distance_km": distance
        })

    # Sort by similarity first, then distance
    recommendations.sort(
        key=lambda item: (
            -item["similarity_score"],
            item["distance_km"]
            if item["distance_km"] is not None
            else float("inf")
        )
    )

    return recommendations[:top_n]