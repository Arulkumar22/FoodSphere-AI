
import pandas as pd

from ml.recommendation.recommendation_service import (
    recommend_restaurants,
    calculate_distance
)


def test_recommend_restaurants():
    restaurants_df = pd.DataFrame([
        {
            "name": "Restaurant A",
            "cuisine": "indian south",
            "amenity": "restaurant",
            "latitude": 11.00,
            "longitude": 76.95
        },
        {
            "name": "Restaurant B",
            "cuisine": "indian south",
            "amenity": "restaurant",
            "latitude": 11.01,
            "longitude": 76.96
        },
        {
            "name": "Restaurant C",
            "cuisine": "chinese",
            "amenity": "restaurant",
            "latitude": 11.02,
            "longitude": 76.97
        }
    ])

    similarity_matrix = [
        [1.0, 0.85, 0.30],
        [0.85, 1.0, 0.20],
        [0.30, 0.20, 1.0]
    ]

    results = recommend_restaurants(
        restaurant_name="Restaurant A",
        restaurants_df=restaurants_df,
        similarity_matrix=similarity_matrix
    )

    assert len(results) == 1
    assert results[0]["name"] == "Restaurant B"
    assert results[0]["similarity_score"] == 0.85
    assert results[0]["distance_km"] is not None


def test_unknown_restaurant():
    restaurants_df = pd.DataFrame([
        {
            "name": "Restaurant A",
            "cuisine": "indian",
            "amenity": "restaurant",
            "latitude": 11.00,
            "longitude": 76.95
        }
    ])

    similarity_matrix = [[1.0]]

    results = recommend_restaurants(
        restaurant_name="Unknown Restaurant",
        restaurants_df=restaurants_df,
        similarity_matrix=similarity_matrix
    )

    assert results == []


def test_calculate_distance():
    distance = calculate_distance(
        11.00, 76.95,
        11.00, 76.95
    )

    assert distance == 0.0
